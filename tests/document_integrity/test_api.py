import os
import stat

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("NORMALIZA_STORAGE", str(tmp_path))
    import importlib

    import api.main as main

    importlib.reload(main)
    return TestClient(main.app), tmp_path


DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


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
    rev = c.post(f"/api/documents/{doc_id}/revisions", json={"finding_ids": safe, "render_pdf": False})
    assert rev.status_code == 200, rev.text
    rev_id = rev.json()["id"]
    assert rev.json()["integrity"]["ok"]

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
    r = c.post(f"/api/documents/{body['meta']['id']}/revisions", json={"finding_ids": [manual], "render_pdf": False})
    assert r.status_code == 422


def test_path_traversal_on_ids(client):
    c, _ = client
    assert c.get("/api/documents/../../etc").status_code == 404
