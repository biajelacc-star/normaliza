import os
import stat

import pytest
from fastapi.testclient import TestClient


def _client(tmp_path, monkeypatch, simulate_verification: bool):
    monkeypatch.setenv("NORMALIZA_STORAGE", str(tmp_path))
    import importlib

    import api.main as main
    import pipeline

    if simulate_verification:
        from conftest import simulated_verified_profile

        monkeypatch.setattr(pipeline, "load_profile", lambda _pid: simulated_verified_profile())
    importlib.reload(main)
    return TestClient(main.app), tmp_path


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """API com conferência humana SIMULADA (para exercitar o fluxo de correção)."""
    return _client(tmp_path, monkeypatch, simulate_verification=True)


@pytest.fixture()
def real_client(tmp_path, monkeypatch):
    """API com o perfil real, como roda em produção."""
    return _client(tmp_path, monkeypatch, simulate_verification=False)


DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


@pytest.mark.skipif(not __import__("export_engine.render", fromlist=["x"]).libreoffice_available(), reason="LibreOffice ausente: exportação exige conferência do PDF")
def test_full_vertical_flow(client, problem_bytes):
    c, storage = client
    r = c.post("/api/documents", files={"file": ("meu tcc.docx", problem_bytes, DOCX)})
    assert r.status_code == 200, r.text
    body = r.json()
    doc_id = body["meta"]["id"]
    original = storage / doc_id / "original.docx"
    assert original.read_bytes() == problem_bytes
    assert not os.stat(original).st_mode & stat.S_IWUSR  # somente leitura

    safe = [f["id"] for f in body["diagnosis"]["findings"] if f["automation"] == "safe"]
    rev = c.post(f"/api/documents/{doc_id}/revisions", json={"finding_ids": safe})
    assert rev.status_code == 200, rev.text
    rev_id = rev.json()["id"]
    assert rev.json()["integrity"]["ok"]
    assert rev.json()["render"]["ok"] is True
    assert c.get(f"/api/documents/{doc_id}/revisions/{rev_id}/pdf").content[:4] == b"%PDF"

    d = c.get(f"/api/documents/{doc_id}/revisions/{rev_id}/docx")
    assert d.status_code == 200 and d.content[:2] == b"PK"
    assert "meu%20tcc_NORMALIZA.docx" in d.headers["content-disposition"]
    rep = c.get(f"/api/documents/{doc_id}/revisions/{rev_id}/report")
    assert "Correções aplicadas" in rep.text and "Pendências" in rep.text
    assert original.read_bytes() == problem_bytes  # continua intacto

    assert c.get(f"/api/documents/{doc_id}").json()["revisions"][0]["id"] == rev_id
    assert c.delete(f"/api/documents/{doc_id}").status_code == 200
    assert not (storage / doc_id).exists()


def test_bad_upload_returns_clear_error(client):
    c, _ = client
    r = c.post("/api/documents", files={"file": ("tcc.doc", b"abc", "application/msword")})
    assert r.status_code == 422
    assert r.json()["detail"]["code"] == "unsupported_format"


def test_manual_finding_cannot_be_auto_applied(client, problem_bytes):
    c, _ = client
    body = c.post("/api/documents", files={"file": ("t.docx", problem_bytes, DOCX)}).json()
    manual = next(f["id"] for f in body["diagnosis"]["findings"] if not f["fix"])
    r = c.post(f"/api/documents/{body['meta']['id']}/revisions", json={"finding_ids": [manual], })
    assert r.status_code == 422


def test_path_traversal_on_ids(client):
    c, _ = client
    assert c.get("/api/documents/../../etc").status_code == 404


def test_real_profile_produces_no_normative_findings_until_human_verification(real_client, problem_bytes):
    c, _ = real_client
    body = c.post("/api/documents", files={"file": ("t.docx", problem_bytes, DOCX)}).json()
    normative = [f for f in body["diagnosis"]["findings"] if f["validation_status"] != "auxiliary_check"]
    assert normative == []
    statuses = {r["rule_id"]: r for r in body["diagnosis"]["rule_results"]}
    assert statuses["UFMG-PAG-002"]["status"] == "disabled"
    assert "conferência humana" in statuses["UFMG-PAG-002"]["reason"]
    assert not body["meta"]["profile_id"].endswith("SIMULACAO_DE_TESTE")
