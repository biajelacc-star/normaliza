"""Deploy gratuito de convidados: senha por ambiente, sessão curta,
recusa sem senha, degradação honesta do PDF e arquivos de deploy sem segredo.
"""
import importlib
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from security.guest_auth import GuestConfig, GuestConfigError

ROOT = Path(__file__).resolve().parents[2]
PASSWORD = "senha-de-teste-dos-convidados"


def test_guest_mode_refuses_to_start_without_password():
    with pytest.raises(GuestConfigError):
        GuestConfig.from_env({"NORMALIZA_GUEST_MODE": "1"})
    with pytest.raises(GuestConfigError):
        GuestConfig.from_env({"NORMALIZA_GUEST_MODE": "1", "NORMALIZA_GUEST_PASSWORD": "curta"})
    with pytest.raises(GuestConfigError):
        GuestConfig.from_env({"NORMALIZA_GUEST_MODE": "1", "NORMALIZA_GUEST_PASSWORD": PASSWORD,
                              "NORMALIZA_SESSION_HOURS": "48"})
    assert GuestConfig.from_env({}).enabled is False


def test_guest_password_and_session_token():
    cfg = GuestConfig.from_env({"NORMALIZA_GUEST_MODE": "1", "NORMALIZA_GUEST_PASSWORD": PASSWORD,
                                "NORMALIZA_SESSION_HOURS": "2"})
    assert cfg.check_password(PASSWORD)
    assert not cfg.check_password(PASSWORD + "x")
    assert not cfg.check_password("")
    token = cfg.issue_token(now=1_000_000)
    assert cfg.valid_token(token, now=1_000_000 + 3600)
    assert not cfg.valid_token(token, now=1_000_000 + 3 * 3600)  # sessão curta expira
    assert not cfg.valid_token(token[:-2] + "00", now=1_000_000)
    other = GuestConfig.from_env({"NORMALIZA_GUEST_MODE": "1", "NORMALIZA_GUEST_PASSWORD": "outra-senha-longa"})
    assert not other.valid_token(token, now=1_000_000)  # trocar a senha invalida sessões


@pytest.fixture()
def guest_client(tmp_path, monkeypatch):
    monkeypatch.setenv("NORMALIZA_STORAGE", str(tmp_path))
    monkeypatch.setenv("NORMALIZA_RATE_LIMIT", "0")
    monkeypatch.setenv("NORMALIZA_GUEST_MODE", "1")
    monkeypatch.setenv("NORMALIZA_GUEST_PASSWORD", PASSWORD)
    monkeypatch.setenv("NORMALIZA_COOKIE_SECURE", "0")  # teste local em http
    monkeypatch.setenv("NORMALIZA_EPHEMERAL_STORAGE", "1")
    monkeypatch.setenv("NORMALIZA_RETENTION_HOURS", "6")
    import api.main as main

    importlib.reload(main)
    yield TestClient(main.app)
    monkeypatch.delenv("NORMALIZA_GUEST_MODE", raising=False)
    monkeypatch.delenv("NORMALIZA_GUEST_PASSWORD", raising=False)
    importlib.reload(main)  # devolve o módulo ao estado sem convidados


def test_guest_api_requires_session(guest_client):
    c = guest_client
    assert c.get("/api/health").json()["guest_mode"] is True
    assert c.get("/api/health").json()["ephemeral_storage"] is True
    assert c.get("/api/profiles").status_code == 401
    assert c.get("/docs").status_code == 401
    status = c.get("/api/auth/status").json()
    assert status == {"guest_mode": True, "authenticated": False, "ephemeral_storage": True,
                      "retention_hours": 6.0, "session_hours": 2.0, "feedback_url": None}
    wrong = c.post("/api/auth/login", json={"password": "errada-123456"})
    assert wrong.status_code == 401
    assert "Senha incorreta" in wrong.json()["detail"]["message"]
    ok = c.post("/api/auth/login", json={"password": PASSWORD})
    assert ok.status_code == 200
    cookie = ok.headers["set-cookie"]
    assert "HttpOnly" in cookie and "Max-Age=7200" in cookie and "SameSite=lax" in cookie
    assert c.get("/api/profiles").status_code == 200
    c.post("/api/auth/logout")
    assert c.get("/api/profiles").status_code == 401


def test_pdf_degradation_delivers_docx_with_honest_note(problem_bytes, monkeypatch):
    """PDF que não coube no ambiente: entrega DOCX e declara pendência.
    Comparação que falhou com os dois PDFs gerados: continua bloqueando."""
    import pipeline
    from conftest import analyze_simulated
    from correction_engine.apply import CorrectionRejected

    result = analyze_simulated("tcc.docx", problem_bytes)
    safe = [f["id"] for f in result["diagnosis"]["findings"] if f["automation"] == "safe" and f["fix"]][:1]
    assert safe

    monkeypatch.setattr(pipeline, "render_pdf",
                        lambda data: {"ok": False, "error_code": "timeout",
                                      "error": "Tempo limite de geração do PDF esgotado (120 s)."})
    degraded = pipeline.correct_bytes(problem_bytes, result["diagnosis"], safe,
                                      render=True, pdf_degradation=True)
    assert degraded["revised_bytes"][:2] == b"PK"
    assert degraded["render"]["degraded"] is True and degraded["render"]["ok"] is None
    assert "conferência visual continua pendente" in degraded["render"]["note"]
    assert "pdf_bytes" not in degraded["render"]

    # Sem a degradação ligada, a mesma falha bloqueia como antes.
    with pytest.raises(CorrectionRejected):
        pipeline.correct_bytes(problem_bytes, result["diagnosis"], safe, render=True)

    # Os dois PDFs gerados mas diferentes: integridade, degradação não salva.
    renders = iter([
        {"ok": True, "pdf_bytes": b"%PDF-a", "pages": 3, "text": "texto completo do trabalho aqui", "images": 1},
        {"ok": True, "pdf_bytes": b"%PDF-b", "pages": 3, "text": "outra coisa", "images": 0},
    ])
    monkeypatch.setattr(pipeline, "render_pdf", lambda data: next(renders))
    with pytest.raises(CorrectionRejected):
        pipeline.correct_bytes(problem_bytes, result["diagnosis"], safe,
                               render=True, pdf_degradation=True)


def test_render_blueprint_and_dockerfile_hold_no_secret():
    blueprint = (ROOT / "render.yaml").read_text(encoding="utf-8")
    assert "plan: free" in blueprint and "runtime: docker" in blueprint
    assert "healthCheckPath: /api/health" in blueprint
    assert "NORMALIZA_GUEST_PASSWORD" in blueprint and "sync: false" in blueprint
    assert PASSWORD not in blueprint
    # Senha nunca com valor no blueprint: a linha seguinte é sync: false.
    lines = [ln.strip() for ln in blueprint.splitlines()]
    idx = lines.index("- key: NORMALIZA_GUEST_PASSWORD")
    assert lines[idx + 1] == "sync: false"
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert "NORMALIZA_GUEST_PASSWORD" not in dockerfile
    assert "libreoffice-writer" in dockerfile and "poppler-utils" in dockerfile
    assert 'NEXT_PUBLIC_API_URL=""' in dockerfile  # mesma origem, serviço único
