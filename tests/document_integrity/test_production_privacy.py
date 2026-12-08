"""Requisitos mínimos de privacidade e segurança para disponibilização:
retenção automática, exclusão efetiva, sem listagem nem adivinhação de
documentos, cabeçalhos sem cache/Referer, CORS restrito e logs sem IDs."""
import importlib
import logging
import os
import time
import uuid

import pytest
from fastapi.testclient import TestClient

DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


@pytest.fixture()
def api(tmp_path, monkeypatch):
    monkeypatch.setenv("NORMALIZA_STORAGE", str(tmp_path))
    monkeypatch.setenv("NORMALIZA_RATE_LIMIT", "0")
    monkeypatch.setenv("NORMALIZA_CORS", "https://normaliza.exemplo")
    monkeypatch.setenv("NORMALIZA_RETENTION_HOURS", "24")
    import api.main as main
    importlib.reload(main)
    return TestClient(main.app), tmp_path, main


def _upload(c, data):
    return c.post("/api/documents", files={"file": ("t.docx", data, DOCX)}).json()["meta"]["id"]


def _age(folder, hours):
    past = time.time() - hours * 3600
    for f in [folder / "meta.json", folder]:
        os.utime(f, (past, past))


def test_expired_documents_are_purged_completely(api, problem_bytes):
    c, storage, main = api
    old, new = _upload(c, problem_bytes), _upload(c, problem_bytes)
    _age(storage / old, 25)
    from security.privacy import purge_expired
    assert purge_expired(storage) == [old]
    assert not (storage / old).exists() and (storage / new / "original.docx").exists()
    assert c.get(f"/api/documents/{old}").status_code == 404


def test_upload_runs_the_purge(api, problem_bytes):
    c, storage, _ = api
    old = _upload(c, problem_bytes)
    _age(storage / old, 30)
    _upload(c, problem_bytes)
    assert not (storage / old).exists()


def test_health_reports_retention(api):
    assert api[0].get("/api/health").json()["retention_hours"] == 24.0


def test_delete_removes_original_revisions_and_downloads(api, problem_bytes):
    c, storage, _ = api
    doc = _upload(c, problem_bytes)
    (storage / doc / "revisions" / "20260101T000000-abcdef").mkdir()
    (storage / doc / "revisions" / "20260101T000000-abcdef" / "revisado.docx").write_bytes(b"x")
    assert c.delete(f"/api/documents/{doc}").status_code == 200
    assert not (storage / doc).exists()
    assert c.get(f"/api/documents/{doc}").status_code == 404
    assert c.get(f"/api/documents/{doc}/revisions/20260101T000000-abcdef/docx").status_code == 404
    assert c.delete(f"/api/documents/{doc}").status_code == 404


def test_no_listing_and_uniform_not_found(api, problem_bytes):
    c, _, _ = api
    doc = _upload(c, problem_bytes)
    assert c.get("/api/documents").status_code in (404, 405)
    for bad in ("nao-e-uuid", str(uuid.uuid4()), "..%2F..%2Fetc", doc.upper()[:-1] + "0"):
        r = c.get(f"/api/documents/{bad}")
        assert r.status_code == 404 and "original" not in r.text
    assert c.get(f"/api/documents/{doc}/revisions/..%2F..%2Fmeta.json/docx").status_code == 404


def test_document_responses_are_not_cached_and_send_no_referer(api, problem_bytes):
    c, _, _ = api
    doc = _upload(c, problem_bytes)
    for path in (f"/api/documents/{doc}", f"/api/documents/{doc}/report?download=1"):
        h = c.get(path).headers
        assert h["cache-control"] == "no-store" and h["referrer-policy"] == "no-referrer"
        assert h["x-content-type-options"] == "nosniff"


def test_cors_only_for_the_configured_origin(api):
    c, _, _ = api
    ok = c.options("/api/documents", headers={"Origin": "https://normaliza.exemplo", "Access-Control-Request-Method": "POST"})
    bad = c.options("/api/documents", headers={"Origin": "https://outro.site", "Access-Control-Request-Method": "POST"})
    assert ok.headers.get("access-control-allow-origin") == "https://normaliza.exemplo"
    assert "access-control-allow-origin" not in bad.headers


def test_access_log_lines_do_not_carry_document_ids():
    from security.privacy import RedactIdsFilter
    doc = str(uuid.uuid4())
    rec = logging.LogRecord("uvicorn.access", logging.INFO, __file__, 1, '%s - "%s %s HTTP/%s" %d',
                            ("127.0.0.1:1", "GET", f"/api/documents/{doc}/report", "1.1", 200), None)
    RedactIdsFilter().filter(rec)
    assert doc not in rec.getMessage() and "/api/documents/<id>/report" in rec.getMessage()


def test_api_installs_the_redaction_filter(api):
    from security.privacy import RedactIdsFilter
    assert any(isinstance(f, RedactIdsFilter) for f in logging.getLogger("uvicorn.access").filters)


def test_forged_forwarded_for_does_not_escape_the_rate_limit(monkeypatch):
    """Atrás do proxy, vale o IP que o proxy acrescentou (o último), não o que o cliente forjou."""
    from types import SimpleNamespace

    from security.rate_limit import client_key

    monkeypatch.setenv("NORMALIZA_TRUST_PROXY", "1")
    req = lambda xff: SimpleNamespace(headers={"x-forwarded-for": xff}, client=SimpleNamespace(host="10.0.0.1"))  # noqa: E731
    assert client_key(req("1.1.1.1, 203.0.113.9")) == client_key(req("2.2.2.2, 203.0.113.9")) == "203.0.113.9"
    monkeypatch.setenv("NORMALIZA_TRUST_PROXY", "0")
    assert client_key(req("1.1.1.1")) == "10.0.0.1"
