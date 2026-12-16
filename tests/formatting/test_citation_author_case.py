"""CIT-003: sobrenome do autor com só a inicial maiúscula na chamada.

Diretrizes UFMG 3. ed. 2025, seção 2, adotam a NBR 10520/2023 para
citações. Nessa edição a chamada autor-data usa maiúsculas e minúsculas
também entre parênteses. Antes, entre parênteses, era caixa alta integral.
"""
import io

from conftest import analyze_simulated, findings
from docx import Document


def _doc(*paragraphs, references=()):
    doc = Document()
    doc.add_heading("1 INTRODUÇÃO", level=1)
    for text in paragraphs:
        doc.add_paragraph(text)
    if references:
        doc.add_heading("REFERÊNCIAS", level=1)
        for ref in references:
            doc.add_paragraph(ref)
    buf = io.BytesIO()
    doc.save(buf)
    return analyze_simulated("citacao.docx", buf.getvalue())


def test_parenthetical_uppercase_surname_flagged():
    result = _doc("A moda é sistema de signos (SILVA, 2020, p. 15).")
    (f,) = findings(result, "UFMG-CIT-003")
    assert f["severity"] == "attention"
    assert "SILVA" in f["detected_value"]
    assert "Silva" in f["suggested_action"]
    assert f["fix"] is None


def test_correct_forms_accepted():
    result = _doc(
        "A moda é sistema de signos (Silva, 2020, p. 15).",
        "Segundo Silva (2020), a roupa comunica.",
        "Outros autores concordam (Silva; Santos, 2021).",
        "Estudos recentes confirmam (Silva et al., 2022).",
    )
    assert findings(result, "UFMG-CIT-003") == []


def test_narrative_uppercase_and_et_al_flagged():
    result = _doc("Segundo SILVA (2020), a roupa comunica. SANTOS et al. (2021) concordam.")
    detected = " ".join(f["detected_value"] for f in findings(result, "UFMG-CIT-003"))
    assert "SILVA" in detected and "SANTOS" in detected


def test_apud_and_multiple_works_flagged():
    result = _doc("A tese aparece cedo (SILVA apud SANTOS, 2020; COSTA, 2019).")
    detected = " ".join(f["detected_value"] for f in findings(result, "UFMG-CIT-003"))
    assert "SILVA" in detected and "SANTOS" in detected and "COSTA" in detected


def test_institution_acronym_not_flagged():
    result = _doc("As diretrizes valem para a universidade (UFMG, 2025) e seguem a norma (ABNT, 2023).")
    assert findings(result, "UFMG-CIT-003") == []


def test_references_list_uppercase_not_flagged():
    result = _doc(
        "A moda é sistema de signos (Silva, 2020).",
        references=("SILVA, Maria. Sistema da moda. Belo Horizonte: Editora, 2020.",),
    )
    assert findings(result, "UFMG-CIT-003") == []


def test_no_citation_is_not_applicable():
    result = _doc("Texto sem nenhuma chamada de autor e ano.")
    assert findings(result, "UFMG-CIT-003") == []
    statuses = {r["rule_id"]: r["status"] for r in result["diagnosis"]["rule_results"]}
    assert statuses["UFMG-CIT-003"] == "not_applicable"
