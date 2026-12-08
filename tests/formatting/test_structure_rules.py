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
