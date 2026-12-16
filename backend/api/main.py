"""API FastAPI do NORMALIZA (primeiro fluxo vertical).

Armazenamento em disco nesta etapa (pasta storage/). O original é gravado
somente leitura e nunca é sobrescrito; cada revisão é uma pasta nova.
Nenhum dado é enviado a serviços externos.
"""
from __future__ import annotations

import json
import os
import stat
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

from correction_engine.apply import CorrectionRejected
from export_engine.report import build_markdown
from pipeline import analyze_bytes, correct_bytes
from rules_engine.loader import RuleConfigError, list_profiles, load_profile
from security.guest_auth import COOKIE_NAME, GuestConfig
from security.limits import ProcessingLimitExceeded
from security.privacy import PRIVACY_HEADERS, install_log_redaction, purge_expired, remove_document_tree
from security.rate_limit import RateLimiter, client_key
from security.upload_validation import MAX_UPLOAD_BYTES, UploadRejected

STORAGE = Path(os.environ.get("NORMALIZA_STORAGE", Path(__file__).resolve().parents[2] / "storage" / "documents"))
STORAGE.mkdir(parents=True, exist_ok=True)

# Segurança de produção (ver security/limits.py, security/rate_limit.py, export_engine/render.py)
SANDBOX = os.environ.get("NORMALIZA_SANDBOX", "1") != "0"
RATE_LIMITER = RateLimiter.from_env()
_PROCESSING_SLOTS = threading.BoundedSemaphore(int(os.environ.get("NORMALIZA_PROCESSING_CONCURRENCY", 4)))
PROCESSING_QUEUE_WAIT_S = float(os.environ.get("NORMALIZA_PROCESSING_QUEUE_WAIT_S", 30))
# Acesso de convidados (deploy gratuito): sem senha no ambiente, recusa subir.
GUEST = GuestConfig.from_env()
LOGIN_LIMITER = RateLimiter(10, 600)
# Degradação honesta do PDF só quando o ambiente liga (plano gratuito).
PDF_DEGRADATION = os.environ.get("NORMALIZA_PDF_DEGRADATION", "0") == "1"

app = FastAPI(title="NORMALIZA API", version="0.2.0-rc1")
install_log_redaction()
purge_expired(STORAGE)  # retenção: documentos vencidos saem ao iniciar

# Limpeza periódica de retenção: de hora em hora, mesmo sem envio novo.
# NORMALIZA_PURGE_INTERVAL_S=0 desliga (testes). Thread daemon, sem travar shutdown.
_PURGE_STOP = threading.Event()

def _purge_loop() -> None:
    interval = float(os.environ.get("NORMALIZA_PURGE_INTERVAL_S", 3600))
    if interval <= 0:
        return
    while not _PURGE_STOP.wait(interval):
        try:
            purge_expired(STORAGE)
        except Exception:  # noqa: BLE001 - limpeza nunca derruba a API
            pass

threading.Thread(target=_purge_loop, name="normaliza-purge", daemon=True).start()


_PUBLIC_API = {"/api/health", "/api/auth/status", "/api/auth/login", "/api/auth/logout"}


@app.middleware("http")
async def guest_guard(request: Request, call_next):
    """Em modo convidado, a API inteira exige sessão, menos saúde e login.

    A interface estática é pública (é a tela de senha); documento, diagnóstico
    e downloads só com o cookie de sessão válido."""
    if (
        GUEST.enabled
        and (request.url.path.startswith("/api/") or request.url.path in {"/docs", "/redoc", "/openapi.json"})
        and request.url.path not in _PUBLIC_API
        and not GUEST.valid_token(request.cookies.get(COOKIE_NAME))
    ):
        return JSONResponse(
            status_code=401,
            content={"detail": {"code": "guest_auth_required",
                                "message": "Acesso de convidados: informe a senha para continuar."}},
        )
    return await call_next(request)


@app.middleware("http")
async def privacy_headers(request: Request, call_next):
    response = await call_next(request)
    for k, v in PRIVACY_HEADERS.items():
        response.headers.setdefault(k, v)
    return response
# Padrão local: localhost e 127.0.0.1 são origens diferentes para o navegador.
# Em produção, NORMALIZA_CORS define as origens e continua mandando; nada de
# CORS aberto por padrão.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.environ.get(
        "NORMALIZA_CORS", "http://localhost:3000,http://127.0.0.1:3000").split(",") if o.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,  # cookie de sessão; origens continuam explícitas, nunca *
)


def _doc_dir(doc_id: str) -> Path:
    try:
        uuid.UUID(doc_id)
    except ValueError:
        raise HTTPException(404, "Este documento não está mais no servidor. Ele pode ter sido excluído ou o prazo de retenção acabou. Envie o arquivo de novo para analisar.")
    d = STORAGE / doc_id
    if not d.exists():
        raise HTTPException(404, "Este documento não está mais no servidor. Ele pode ter sido excluído ou o prazo de retenção acabou. Envie o arquivo de novo para analisar.")
    return d


def rate_limited(request: Request) -> None:
    wait = RATE_LIMITER.check(client_key(request))
    if wait:
        raise HTTPException(
            429,
            {"code": "rate_limited", "message": f"Muitas solicitações em pouco tempo. Tente de novo em {int(wait)} s."},
            headers={"Retry-After": str(int(wait))},
        )


def _limited(fn, *args, **kwargs):
    """Executa processamento pesado com vaga limitada; servidor cheio = 503."""
    if not _PROCESSING_SLOTS.acquire(timeout=PROCESSING_QUEUE_WAIT_S):
        raise HTTPException(503, {"code": "busy", "message": "Servidor ocupado processando outros documentos. Tente de novo em alguns minutos."}, headers={"Retry-After": "60"})
    try:
        return fn(*args, **kwargs)
    except ProcessingLimitExceeded as exc:
        raise HTTPException(422, {"code": f"limit_{exc.code}", "message": exc.message})
    finally:
        _PROCESSING_SLOTS.release()


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


@app.get("/api/health")
def health():
    from security.privacy import retention_hours
    return {"status": "ok", "external_processing": False, "retention_hours": retention_hours(),
            "guest_mode": GUEST.enabled, "ephemeral_storage": GUEST.ephemeral_storage}


class LoginRequest(BaseModel):
    password: str


def feedback_url() -> str | None:
    """Destino do botão Dar feedback, configurável por ambiente.

    Sem NORMALIZA_FEEDBACK_URL, ou com valor que não seja um link https
    sem credenciais embutidas, devolve None e o botão fica oculto na
    interface. Nenhum formulário é inventado pelo app.
    """
    raw = os.environ.get("NORMALIZA_FEEDBACK_URL", "").strip()
    if not raw:
        return None
    parsed = urlparse(raw)
    if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
        return None
    return raw


@app.get("/api/auth/status")
def auth_status(request: Request):
    from security.privacy import retention_hours
    return {
        "guest_mode": GUEST.enabled,
        "authenticated": (not GUEST.enabled) or GUEST.valid_token(request.cookies.get(COOKIE_NAME)),
        "ephemeral_storage": GUEST.ephemeral_storage,
        "retention_hours": retention_hours(),
        "session_hours": GUEST.session_hours if GUEST.enabled else None,
        "feedback_url": feedback_url(),
    }


@app.post("/api/auth/login")
def auth_login(req: LoginRequest, request: Request):
    if not GUEST.enabled:
        return {"guest_mode": False, "authenticated": True}
    wait = LOGIN_LIMITER.check(client_key(request))
    if wait:
        raise HTTPException(429, {"code": "rate_limited",
                                  "message": f"Muitas tentativas. Tente de novo em {int(wait)} s."},
                            headers={"Retry-After": str(int(wait))})
    if not GUEST.check_password(req.password):
        raise HTTPException(401, {"code": "wrong_password", "message": "Senha incorreta. Confira e tente de novo."})
    response = JSONResponse({"guest_mode": True, "authenticated": True})
    response.set_cookie(
        COOKIE_NAME, GUEST.issue_token(),
        max_age=int(GUEST.session_hours * 3600), path="/",
        httponly=True, secure=GUEST.cookie_secure, samesite="lax",
    )
    return response


@app.post("/api/auth/logout")
def auth_logout():
    response = JSONResponse({"guest_mode": GUEST.enabled, "authenticated": not GUEST.enabled})
    response.delete_cookie(COOKIE_NAME, path="/", httponly=True, secure=GUEST.cookie_secure, samesite="lax")
    return response


@app.get("/api/profiles")
def profiles():
    return list_profiles()


@app.get("/api/profiles/{profile_id}/rules")
def profile_rules(profile_id: str):
    try:
        p = load_profile(profile_id)
    except RuleConfigError as exc:
        raise HTTPException(404, str(exc))
    # Sem trecho literal das Diretrizes na API: a evidência interna fica nos
    # arquivos de regra e na documentação de conferência. Para o usuário vão
    # descrição parafraseada, seção e página.
    rules = []
    for r in p["rules"]:
        rule = {k: v for k, v in r.items() if k not in ("rule_file", "category")}
        rule["source"] = {k: v for k, v in r["source"].items() if k not in ("excerpt", "excerpt_verified")}
        basis = dict(r.get("abnt_basis") or {})
        basis.pop("excerpt", None)
        basis.pop("excerpt_verified", None)
        rule["abnt_basis"] = basis
        rules.append(rule)
    return {**{k: v for k, v in p.items() if k not in ("rule_files", "rules")}, "rules": rules}


@app.post("/api/documents", dependencies=[Depends(rate_limited)])
async def upload(file: UploadFile = File(...), profile_id: str = Form("UFMG_TCC_GRADUACAO")):
    await run_in_threadpool(purge_expired, STORAGE)
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    try:
        result = await run_in_threadpool(
            _limited, analyze_bytes, file.filename or "", data, profile_id, file.content_type, sandbox=SANDBOX
        )
    except HTTPException:
        raise
    except UploadRejected as exc:
        raise HTTPException(422, {"code": exc.code, "message": exc.message})
    except RuleConfigError as exc:
        raise HTTPException(400, {"code": "profile", "message": str(exc)})
    except Exception:  # noqa: BLE001 - não registrar conteúdo do documento
        raise HTTPException(422, {"code": "processing_failed", "message": "Não foi possível ler a estrutura do documento. Ele pode estar corrompido ou usar recursos ainda não suportados."})

    doc_id = str(uuid.uuid4())
    d = STORAGE / doc_id
    (d / "revisions").mkdir(parents=True)
    original = d / "original.docx"
    original.write_bytes(data)
    original.chmod(stat.S_IRUSR | stat.S_IRGRP)  # somente leitura
    result["meta"]["id"] = doc_id
    result["meta"]["uploaded_at"] = datetime.now(timezone.utc).isoformat()
    _write_json(d / "meta.json", result["meta"])
    _write_json(d / "structure.json", result["structure"])
    _write_json(d / "diagnosis.json", result["diagnosis"])
    return result


@app.get("/api/documents/{doc_id}")
def get_document(doc_id: str):
    d = _doc_dir(doc_id)
    revisions = []
    for r in sorted((d / "revisions").iterdir()):
        if (r / "revision.json").exists():
            revisions.append(_read_json(r / "revision.json"))
    return {
        "meta": _read_json(d / "meta.json"),
        "structure": _read_json(d / "structure.json"),
        "diagnosis": _read_json(d / "diagnosis.json"),
        "revisions": revisions,
    }


@app.get("/api/documents/{doc_id}/report", response_class=PlainTextResponse)
def report(doc_id: str, download: bool = False):
    """Relatório do diagnóstico (sem correções). Com ?download=1, vem como arquivo."""
    d = _doc_dir(doc_id)
    meta = _read_json(d / "meta.json")
    md = build_markdown(meta, _read_json(d / "structure.json"), _read_json(d / "diagnosis.json"))
    headers = {}
    if download:
        stem = Path(meta["filename"]).stem
        headers["Content-Disposition"] = f'attachment; filename="{_ascii_name(stem)}_diagnostico_NORMALIZA.md"'
    return PlainTextResponse(md, media_type="text/markdown; charset=utf-8", headers=headers)


def _ascii_name(stem: str) -> str:
    import re
    import unicodedata
    plain = unicodedata.normalize("NFKD", stem).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9._-]+", "_", plain).strip("_") or "documento"


class CorrectionRequest(BaseModel):
    finding_ids: list[str]
    choices: dict[str, str] = {}  # ocorrência -> opção escolhida, quando há mais de uma forma correta


@app.post("/api/documents/{doc_id}/revisions", dependencies=[Depends(rate_limited)])
def create_revision(doc_id: str, req: CorrectionRequest):
    d = _doc_dir(doc_id)
    original = (d / "original.docx").read_bytes()
    diagnosis = _read_json(d / "diagnosis.json")
    try:
        # conferência do PDF é obrigatória
        result = _limited(correct_bytes, original, diagnosis, req.finding_ids, render=True, choices=req.choices, sandbox=SANDBOX, pdf_degradation=PDF_DEGRADATION)
    except CorrectionRejected as exc:
        raise HTTPException(422, {"code": "correction_rejected", "message": exc.message, "details": exc.details})

    rev_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex[:6]
    rd = d / "revisions" / rev_id
    rd.mkdir()
    (rd / "revisado.docx").write_bytes(result["revised_bytes"])
    render = result.get("render") or {}
    if render.get("ok"):
        (rd / "revisado.pdf").write_bytes(render.pop("pdf_bytes"))
    revision = {
        "id": rev_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "finding_ids": sorted(req.finding_ids),
        "choices": req.choices,
        "revised_sha256": result["revised_sha256"],
        "changelog": result["changelog"],
        "integrity": result["integrity"],
        "render": {k: v for k, v in render.items() if k != "pdf_bytes"} or None,
        "files": {"docx": "revisado.docx", "pdf": "revisado.pdf" if (rd / "revisado.pdf").exists() else None, "report": "relatorio.md"},
    }
    _write_json(rd / "revision.json", revision)
    md = build_markdown(_read_json(d / "meta.json"), _read_json(d / "structure.json"), diagnosis, revision)
    (rd / "relatorio.md").write_text(md, encoding="utf-8")
    return revision


@app.get("/api/documents/{doc_id}/revisions/{rev_id}/{kind}")
def download(doc_id: str, rev_id: str, kind: str):
    d = _doc_dir(doc_id)
    rd = (d / "revisions" / rev_id).resolve()
    if rd.parent != (d / "revisions").resolve() or not rd.exists():
        raise HTTPException(404, "Revisão não encontrada.")
    stem = _ascii_name(Path(_read_json(d / "meta.json")["filename"]).stem)
    files = {
        "docx": ("revisado.docx", f"{stem}_NORMALIZA.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
        "pdf": ("revisado.pdf", f"{stem}_NORMALIZA.pdf", "application/pdf"),
        "report": ("relatorio.md", f"{stem}_relatorio_NORMALIZA.md", "text/markdown"),
        "changelog": ("revision.json", f"{stem}_historico_NORMALIZA.json", "application/json"),
    }
    if kind not in files or not (rd / files[kind][0]).exists():
        raise HTTPException(404, "Arquivo não disponível.")
    name, download_name, media = files[kind]
    return FileResponse(rd / name, filename=download_name, media_type=media)


@app.delete("/api/documents/{doc_id}")
def delete(doc_id: str):
    d = _doc_dir(doc_id)
    remove_document_tree(d)
    return {"deleted": doc_id}


# Serviço único (deploy gratuito): a interface exportada estática é servida
# pela própria API, na mesma origem do cookie de sessão. Sem a variável, o
# desenvolvimento continua com Next.js separado na porta 3000.
_FRONTEND_DIR = os.environ.get("NORMALIZA_FRONTEND_DIR", "")
if _FRONTEND_DIR:
    _frontend_path = Path(_FRONTEND_DIR)
    if not (_frontend_path / "index.html").exists():
        raise RuntimeError(
            f"NORMALIZA_FRONTEND_DIR={_FRONTEND_DIR} não contém index.html; "
            "gere a exportação estática do frontend ou remova a variável."
        )
    app.mount("/", StaticFiles(directory=_frontend_path, html=True), name="frontend")
