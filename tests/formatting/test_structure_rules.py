import io

from docx import Document

from conftest import findings
from conftest import analyze_simulated


def test_landmarks_found(problem):
    lm = problem["structure"]["landmarks"]
    assert lm["introducao"] is not None and lm["referencias"] is not None
    assert findings(problem, "UFMG-EST-001") == []


def test_missing_landmarks_lower_confidence():
    doc = Document()
    doc.add_paragraph("Texto sem títulos marcados com estilo.")
    buf = io.BytesIO()
    doc.save(buf)
    res = analyze_simulated("sem_titulos.docx", buf.getvalue())
    assert findings(res, "UFMG-EST-001")
    body = [f for f in res["diagnosis"]["findings"] if f["rule_id"].startswith("UFMG-TIP-00") and f["fix"]]
    assert body and all(f["confidence"] == "low" for f in body)


def test_catalog_card_is_never_an_error(problem):
    (f,) = findings(problem, "UFMG-EST-002")
    assert f["severity"] == "attention" and f["unverifiable"]


def test_references_region_works_without_introduction_heading_style():
    """Introdução sem estilo não pode jogar as referências na região textual."""
    import io
    from docx import Document
    from conftest import analyze_simulated
    doc = Document()
    p = doc.add_paragraph()
    run = p.add_run("1 INTRODUÇÃO")
    run.bold = True
    doc.add_paragraph("Texto principal.")
    doc.add_heading("REFERÊNCIAS", level=1)
    doc.add_paragraph("SOUZA, Ana. Obra. 2020.")
    buf = io.BytesIO(); doc.save(buf)
    res = analyze_simulated("sem-intro.docx", buf.getvalue())
    # Desde a rodada da noite de 2026-12-16, introdução manual em negrito
    # e caixa alta também é marco reconhecido.
    assert res["structure"]["landmarks"]["introducao"] == 0
    assert res["structure"]["landmarks"]["referencias"] is not None
    status = {r["rule_id"]: r["status"] for r in res["diagnosis"]["rule_results"]}
    assert status["UFMG-REF-001"] != "not_applicable"
    assert not [f for f in res["diagnosis"]["findings"]
                if f["rule_id"] == "UFMG-TIP-005"
                and any("SOUZA" in p["excerpt"] for p in f["location"].get("paragraphs", []))]
