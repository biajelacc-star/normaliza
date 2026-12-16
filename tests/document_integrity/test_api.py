import os
import stat

import pytest
from fastapi.testclient import TestClient


def _client(tmp_path, monkeypatch, simulate_verification: bool, env: dict | None = None):
    monkeypatch.setenv("NORMALIZA_STORAGE", str(tmp_path))
    monkeypatch.setenv("NORMALIZA_RATE_LIMIT", "0")
    for k, v in (env or {}).items():
        monkeypatch.setenv(k, v)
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
    assert "meu_tcc_NORMALIZA.docx" in d.headers["content-disposition"]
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


def test_real_profile_produces_normative_findings_only_from_conferred_rules(real_client, problem_bytes):
    c, _ = real_client
    body = c.post("/api/documents", files={"file": ("t.docx", problem_bytes, DOCX)}).json()
    normative = [f for f in body["diagnosis"]["findings"] if f["validation_status"] != "auxiliary_check"]
    # regras normativas conferidas e ativas geram ocorrência no documento
    # problema, exceto NUM-002 e EST-001, conformes nele; nenhuma desligada gera
    assert {f["rule_id"] for f in normative} == {
        "UFMG-PAG-001", "UFMG-PAG-002", "UFMG-PAG-003", "UFMG-PAG-004", "UFMG-PAG-005", "UFMG-PAG-006",
        "UFMG-TIP-001", "UFMG-TIP-002", "UFMG-TIP-003", "UFMG-TIP-004", "UFMG-TIP-005",
        "UFMG-TIP-006", "UFMG-TIP-007", "UFMG-TIT-001", "UFMG-TIT-002", "UFMG-TIT-003", "UFMG-CIT-001", "UFMG-CIT-002",
        "UFMG-NUM-001", "UFMG-SUM-001", "UFMG-RES-001", "UFMG-REF-001"}
    statuses = {r["rule_id"]: r for r in body["diagnosis"]["rule_results"]}
    assert statuses["UFMG-PAG-002"]["status"] == "nonconform"
    assert statuses["UFMG-TIT-001"]["status"] != "disabled"  # leitura combinada 2026-12-15
    assert statuses["UFMG-TIT-002"]["status"] != "disabled"
    # TIP-006 e NUM-001: evidência completa em 2026-12-15, ativas
    assert statuses["UFMG-TIP-006"]["status"] == "nonconform"
    assert statuses["UFMG-NUM-001"]["status"] == "nonconform"
    assert statuses["UFMG-EST-002"]["status"] == "disabled"  # aviso condicional ao curso, não vira ocorrência
    assert "decisão registrada" in statuses["UFMG-EST-002"]["reason"]
    assert body["diagnosis"]["summary"]["rules_evaluated"] == 25
    assert body["diagnosis"]["summary"]["rules_disabled"] == 2
    assert not body["meta"]["profile_id"].endswith("SIMULACAO_DE_TESTE")


# ------------------------------------------------------- segurança de produção
def test_rate_limit_returns_429_with_retry_after(tmp_path, monkeypatch):
    c, _ = _client(tmp_path, monkeypatch, simulate_verification=False, env={"NORMALIZA_RATE_LIMIT": "2/600"})
    codes = [c.post("/api/documents", files={"file": ("x.doc", b"a", "application/msword")}).status_code for _ in range(3)]
    assert codes == [422, 422, 429]
    r = c.post("/api/documents", files={"file": ("x.doc", b"a", "application/msword")})
    assert r.status_code == 429 and int(r.headers["Retry-After"]) > 0
    assert r.json()["detail"]["code"] == "rate_limited"


def test_processing_timeout_is_reported_clearly(tmp_path, monkeypatch, problem_bytes):
    """Determinístico: o processo isolado roda uma função que nunca termina, com
    limite de 1 s, e é encerrado de verdade. (A versão anterior usava limite de
    0,05 s e dependia da análise ser mais lenta que isso; falhava às vezes.)"""
    import pipeline
    import sandbox_helpers
    from security.limits import Limits

    real_run_limited = pipeline.run_limited
    monkeypatch.setattr(
        pipeline, "run_limited",
        lambda fn, *a, **k: real_run_limited(sandbox_helpers.sleep_forever, limits=Limits(timeout_s=1, memory_mb=1024, cpu_s=20)),
    )
    c, storage = _client(tmp_path, monkeypatch, simulate_verification=False)
    r = c.post("/api/documents", files={"file": ("t.docx", problem_bytes, DOCX)})
    assert r.status_code == 422
    assert r.json()["detail"]["code"] == "limit_timeout"
    assert list(storage.iterdir()) == []  # nada gravado


def test_analysis_runs_in_sandbox_by_default(tmp_path, monkeypatch, problem_bytes):
    import pipeline

    calls = []
    real = pipeline.run_limited

    def spy(fn, *a, **k):
        calls.append(fn.__name__)
        return real(fn, *a, **k)

    monkeypatch.setattr(pipeline, "run_limited", spy)
    c, _ = _client(tmp_path, monkeypatch, simulate_verification=False)
    assert c.post("/api/documents", files={"file": ("t.docx", problem_bytes, DOCX)}).status_code == 200
    assert calls == ["_analyze_impl"]


def test_process_limits_are_read_from_environment(monkeypatch):
    from security.limits import Limits

    monkeypatch.setenv("NORMALIZA_PROCESS_TIMEOUT_S", "7.5")
    monkeypatch.setenv("NORMALIZA_PROCESS_MEMORY_MB", "1234")
    monkeypatch.setenv("NORMALIZA_PROCESS_CPU_S", "33")
    assert Limits.from_env() == Limits(timeout_s=7.5, memory_mb=1234, cpu_s=33)


def test_default_cors_allows_localhost_and_loopback_only(tmp_path, monkeypatch):
    monkeypatch.delenv("NORMALIZA_CORS", raising=False)
    c, _ = _client(tmp_path, monkeypatch, simulate_verification=False)
    for origin in ("http://localhost:3000", "http://127.0.0.1:3000"):
        r = c.get("/api/health", headers={"Origin": origin})
        assert r.headers.get("access-control-allow-origin") == origin
    r = c.get("/api/health", headers={"Origin": "https://exemplo.invalid"})
    assert r.headers.get("access-control-allow-origin") is None


def test_api_and_report_do_not_expose_literal_guideline_excerpts(real_client, problem_bytes):
    c, _ = real_client
    rules = c.get("/api/profiles/UFMG_TCC_GRADUACAO/rules").json()["rules"]
    assert rules and all("excerpt" not in r["source"] for r in rules)
    body = c.post("/api/documents", files={"file": ("t.docx", problem_bytes, DOCX)}).json()
    assert all("source_excerpt" not in f and "excerpt" not in f["source"] for f in body["diagnosis"]["findings"])
    report = c.get(f"/api/documents/{body['meta']['id']}/report").text
    assert "Trecho da fonte" not in report and "O que a regra pede, em resumo" in report
