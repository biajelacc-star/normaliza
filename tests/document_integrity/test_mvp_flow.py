"""Fluxo principal do MVP de ponta a ponta pela API:
envio → leitura → diagnóstico → revisão → correção autorizada → exportação.

Dois cenários:
- perfil real (como em produção): 23 regras normativas conferidas e ativas e
  1 verificação técnica, o diagnóstico diz o que foi e o que não foi aplicado,
  e o relatório pode ser baixado;
- conferência SIMULADA (só em teste): correções escolhidas pelo usuário,
  inclusive entre alternativas, aplicadas numa cópia, com o original intacto e
  o relatório igual ao que aconteceu."""
import importlib
import io

import pytest
from docx import Document
from fastapi.testclient import TestClient

DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _client(tmp_path, monkeypatch, simulated: bool):
    monkeypatch.setenv("NORMALIZA_STORAGE", str(tmp_path))
    monkeypatch.setenv("NORMALIZA_RATE_LIMIT", "0")
    import api.main as main
    import pipeline

    if simulated:
        from conftest import simulated_verified_profile

        monkeypatch.setattr(pipeline, "load_profile", lambda _pid: simulated_verified_profile())
    importlib.reload(main)
    return TestClient(main.app), tmp_path


@pytest.fixture()
def real(tmp_path, monkeypatch):
    return _client(tmp_path, monkeypatch, simulated=False)


@pytest.fixture()
def simulated(tmp_path, monkeypatch):
    return _client(tmp_path, monkeypatch, simulated=True)


def _texts(data: bytes) -> list[str]:
    return [p.text for p in Document(io.BytesIO(data)).paragraphs]


# --------------------------------------------------------------- perfil real
def test_real_profile_diagnosis_explains_what_was_and_was_not_applied(real, problem_bytes):
    c, storage = real
    body = c.post("/api/documents", files={"file": ("Trabalho Final.docx", problem_bytes, DOCX)}).json()
    d = body["diagnosis"]
    applied = [r for r in d["rule_results"] if r["status"] not in ("disabled", "not_implemented")]
    not_applied = [r for r in d["rule_results"] if r["status"] == "disabled"]
    # 25 aplicadas (24 normativas conferidas + técnica PAG-007), 2 não aplicadas
    assert {r["rule_id"] for r in applied} == {
        "UFMG-PAG-001", "UFMG-PAG-002", "UFMG-PAG-003", "UFMG-PAG-004", "UFMG-PAG-005", "UFMG-PAG-006",
        "UFMG-PAG-007", "UFMG-TIP-001", "UFMG-TIP-002", "UFMG-TIP-003", "UFMG-TIP-004", "UFMG-TIP-005",
        "UFMG-TIP-006", "UFMG-TIP-007", "UFMG-TIT-001", "UFMG-TIT-002", "UFMG-TIT-003", "UFMG-CIT-001", "UFMG-CIT-002", "UFMG-CIT-003",
        "UFMG-NUM-001", "UFMG-NUM-002", "UFMG-EST-001", "UFMG-SUM-001", "UFMG-RES-001", "UFMG-REF-001"}
    assert len(not_applied) == 2 and all(r["reason"] for r in not_applied)
    assert {r["rule_id"] for r in not_applied} == {"UFMG-TIT-004", "UFMG-EST-002"}
    # ocorrências só das regras ativas; NUM-002 e EST-001 conformes e CIT-003 não aplicada neste documento, sem chamada autor-data
    assert {f["rule_id"] for f in d["findings"]} == {r["rule_id"] for r in applied} - {"UFMG-NUM-002", "UFMG-EST-001", "UFMG-CIT-003"}
    assert any(f["fix"] or f["fix_options"] for f in d["findings"])  # há correção segura disponível

    rep = c.get(f"/api/documents/{body['meta']['id']}/report?download=1")
    assert rep.status_code == 200
    assert 'attachment; filename="Trabalho_Final_diagnostico_NORMALIZA.md"' == rep.headers["content-disposition"]
    assert "## Limitações desta análise" in rep.text and "2 regra(s) do perfil não foram aplicadas" in rep.text
    for r in not_applied:
        assert f"| {r['rule_id']} |" in rep.text and r["reason"] in rep.text
    assert "parágrafo(s) dentro de tabelas" in rep.text  # elemento não avaliado, declarado
    assert (storage / body["meta"]["id"] / "original.docx").read_bytes() == problem_bytes


def test_report_download_name_is_safe_for_any_filename(real, problem_bytes):
    c, _ = real
    body = c.post("/api/documents", files={"file": ("Introdução & Conclusão (v2).docx", problem_bytes, DOCX)}).json()
    cd = c.get(f"/api/documents/{body['meta']['id']}/report?download=1").headers["content-disposition"]
    assert cd == 'attachment; filename="Introducao_Conclusao_v2_diagnostico_NORMALIZA.md"'


@pytest.mark.parametrize("builder,expected", [
    ("objects", {"smartart", "ole"}),
    ("complex", {"textbox", "table_cell", "equation"}),
])
def test_unsupported_elements_are_declared_not_silently_ignored(real, builder, expected):
    import complex_builder
    import objects_builder

    data = objects_builder.build_objects_tcc() if builder == "objects" else complex_builder.build_complex_tcc()
    c, _ = real
    body = c.post("/api/documents", files={"file": ("t.docx", data, DOCX)}).json()
    kinds = {x["kind"] for x in body["meta"]["limitations"]}
    assert expected <= kinds
    assert all("preservado" in x["text"] for x in body["meta"]["limitations"])
    rep = c.get(f"/api/documents/{body['meta']['id']}/report").text
    for x in body["meta"]["limitations"]:
        assert x["text"] in rep


# ------------------------------------------------------ conferência simulada
def test_authorized_corrections_with_user_choices_end_to_end(simulated, problem_bytes):
    c, storage = simulated
    body = c.post("/api/documents", files={"file": ("tcc.docx", problem_bytes, DOCX)}).json()
    doc_id, findings = body["meta"]["id"], body["diagnosis"]["findings"]

    font = next(f for f in findings if f["rule_id"] == "UFMG-TIP-001")
    small = [f for f in findings if f["rule_id"] in ("UFMG-TIP-007", "UFMG-CIT-001")]
    margin = next(f for f in findings if f["rule_id"] == "UFMG-PAG-002")
    chosen = [font["id"], margin["id"]] + [f["id"] for f in small]
    choices = {font["id"]: "arial", **{f["id"]: "tamanho_11" for f in small}}

    # sem escolha, a alternativa não é decidida pelo sistema
    refused = c.post(f"/api/documents/{doc_id}/revisions", json={"finding_ids": [font["id"]]})
    assert refused.status_code == 422 and "escolha uma" in refused.json()["detail"]["message"]

    rev = c.post(f"/api/documents/{doc_id}/revisions", json={"finding_ids": chosen, "choices": choices})
    assert rev.status_code == 200, rev.text
    revision = rev.json()
    assert revision["integrity"]["ok"] and revision["render"]["ok"] is True
    log = {e["finding_id"]: e for e in revision["changelog"]}
    assert set(log) == set(chosen)
    assert log[font["id"]]["choice"] == "arial" and log[font["id"]]["after"].startswith("Arial")

    revised = c.get(f"/api/documents/{doc_id}/revisions/{revision['id']}/docx").content
    assert _texts(revised) == _texts(problem_bytes)  # conteúdo intelectual intacto
    assert (storage / doc_id / "original.docx").read_bytes() == problem_bytes

    # nova análise da cópia: só o que foi autorizado mudou
    again = c.post("/api/documents", files={"file": ("tcc_corrigido.docx", revised, DOCX)}).json()["diagnosis"]
    remaining = {f["rule_id"] for f in again["findings"]}
    assert not {"UFMG-TIP-001", "UFMG-PAG-002", "UFMG-TIP-007", "UFMG-CIT-001"} & remaining
    assert {"UFMG-PAG-003", "UFMG-TIP-002"} <= remaining  # não autorizadas continuam

    report = c.get(f"/api/documents/{doc_id}/revisions/{revision['id']}/report").text
    assert report.count("opção escolhida pelo usuário") == 1 + len(small)
    for fid in chosen:
        assert f"**{fid}**" in report
    pend = report.split("## Pendências não resolvidas")[1].split("##")[0]
    assert all(f["id"] in pend for f in findings if f["id"] not in chosen)
    assert not any(f"{fid} ·" in pend for fid in chosen)


def test_each_revision_starts_from_the_untouched_original(simulated, problem_bytes):
    """Desfazer = gerar outra cópia sem a correção; as cópias não se acumulam."""
    c, _ = simulated
    body = c.post("/api/documents", files={"file": ("tcc.docx", problem_bytes, DOCX)}).json()
    doc_id = body["meta"]["id"]
    margin = next(f for f in body["diagnosis"]["findings"] if f["rule_id"] == "UFMG-PAG-002")
    size = next(f for f in body["diagnosis"]["findings"] if f["rule_id"] == "UFMG-TIP-002")
    r1 = c.post(f"/api/documents/{doc_id}/revisions", json={"finding_ids": [margin["id"], size["id"]]}).json()
    r2 = c.post(f"/api/documents/{doc_id}/revisions", json={"finding_ids": [margin["id"]]}).json()
    assert {e["finding_id"] for e in r2["changelog"]} == {margin["id"]}
    docx2 = c.get(f"/api/documents/{doc_id}/revisions/{r2['id']}/docx").content
    again = c.post("/api/documents", files={"file": ("r2.docx", docx2, DOCX)}).json()["diagnosis"]
    assert any(f["rule_id"] == "UFMG-TIP-002" for f in again["findings"])  # a de r1 não foi herdada
    assert len(c.get(f"/api/documents/{doc_id}").json()["revisions"]) == 2 and r1["id"] != r2["id"]


# ------------------------------------------------------------ linha de comando
def test_cli_real_profile_diagnoses_and_corrects_the_safe_findings(tmp_path, problem_bytes):
    import subprocess
    import sys
    from pathlib import Path

    backend = Path(__file__).resolve().parents[2] / "backend"
    src = tmp_path / "tcc.docx"
    src.write_bytes(problem_bytes)
    diag = subprocess.run([sys.executable, "cli.py", "diagnosticar", str(src)], cwd=backend, capture_output=True, text=True)
    assert diag.returncode == 0 and "## Limitações desta análise" in diag.stdout
    assert "2 regra(s) do perfil não foram aplicadas" in diag.stdout
    # com regras normativas conferidas e ativas, há correção segura: o CLI gera
    # a cópia corrigida e o relatório, sem tocar o original
    fix = subprocess.run([sys.executable, "cli.py", "corrigir", str(src), "--todas-seguras", "--sem-pdf"],
                         cwd=backend, capture_output=True, text=True)
    assert fix.returncode == 0, fix.stderr
    assert (tmp_path / "tcc_NORMALIZA.docx").read_bytes()[:2] == b"PK"
    assert (tmp_path / "tcc_NORMALIZA_relatorio.md").exists()
    assert src.read_bytes() == problem_bytes
