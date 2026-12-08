"""API FastAPI do NORMALIZA (primeiro fluxo vertical).

Armazenamento em disco nesta etapa (pasta storage/). O original é gravado
somente leitura e nunca é sobrescrito; cada revisão é uma pasta nova.
Nenhum dado é enviado a serviços externos.
"""
from __future__ import annotations

import json
import os
import shutil
import stat
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse
from pydantic import BaseModel

from correction_engine.apply import CorrectionRejected
from export_engine.report import build_markdown
from pipeline import analyze_bytes, correct_bytes
from rules_engine.loader import RuleConfigError, list_profiles, load_profile
from security.upload_validation import MAX_UPLOAD_BYTES, UploadRejected

STORAGE = Path(os.environ.get("NORMALIZA_STORAGE", Path(__file__).resolve().parents[2] / "storage" / "documents"))
STORAGE.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="NORMALIZA API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get("NORMALIZA_CORS", "http://localhost:3000").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


def _doc_dir(doc_id: str) -> Path:
    try:
        uuid.UUID(doc_id)
    except ValueError:
        raise HTTPException(404, "Documento não encontrado.")
    d = STORAGE / doc_id
    if not d.exists():
        raise HTTPException(404, "Documento não encontrado.")
    return d


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


@app.get("/api/health")
def health():
    return {"status": "ok", "external_processing": False}


@app.get("/api/profiles")
def profiles():
    return list_profiles()


@app.get("/api/profiles/{profile_id}/rules")
def profile_rules(profile_id: str):
    try:
        p = load_profile(profile_id)
    except RuleConfigError as exc:
        raise HTTPException(404, str(exc))
    return {k: v for k, v in p.items() if k != "rule_files"}


@app.post("/api/documents")
async def upload(file: UploadFile = File(...), profile_id: str = Form("UFMG_TCC_GRADUACAO")):
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    try:
        result = analyze_bytes(file.filename or "", data, profile_id, file.content_type, locate_pages=True)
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
    original_pdf = result.pop("_original_pdf", None)
    if original_pdf:
        (d / "original.pdf").write_bytes(original_pdf)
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


@app.get("/api/documents/{doc_id}/original.pdf")
def original_pdf(doc_id: str):
    d = _doc_dir(doc_id)
    if not (d / "original.pdf").exists():
        raise HTTPException(404, "PDF do original não disponível.")
    return FileResponse(d / "original.pdf", media_type="application/pdf")


@app.get("/api/documents/{doc_id}/report", response_class=PlainTextResponse)
def report(doc_id: str):
    d = _doc_dir(doc_id)
    return build_markdown(_read_json(d / "meta.json"), _read_json(d / "structure.json"), _read_json(d / "diagnosis.json"))


class CorrectionRequest(BaseModel):
    finding_ids: list[str]
    render_pdf: bool = True


@app.post("/api/documents/{doc_id}/revisions")
def create_revision(doc_id: str, req: CorrectionRequest):
    d = _doc_dir(doc_id)
    original = (d / "original.docx").read_bytes()
    diagnosis = _read_json(d / "diagnosis.json")
    try:
        result = correct_bytes(original, diagnosis, req.finding_ids, render=req.render_pdf)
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
    stem = Path(_read_json(d / "meta.json")["filename"]).stem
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
    original = d / "original.docx"
    if original.exists():
        original.chmod(stat.S_IRUSR | stat.S_IWUSR)
    shutil.rmtree(d)
    return {"deleted": doc_id}
