"""RES-001: resumo de 150 a 500 palavras e palavras-chave formatadas.

Diretrizes UFMG 3. ed. 2025, seção 3.2.8, página impressa 22. A faixa e o
formato conferem com os guias de biblioteca sobre a NBR 6028:2021.
"""
import io

from conftest import analyze_simulated, findings
from docx import Document

WORDS = " ".join(["moda"] * 200) + "."


def _doc(abstract=WORDS, keywords="Palavras-chave: moda; arquivo; ateliê."):
    doc = Document()
    if abstract is not None:
        doc.add_heading("RESUMO", level=1)
        doc.add_paragraph(abstract)
        if keywords is not None:
            doc.add_paragraph(keywords)
    doc.add_heading("1 INTRODUÇÃO", level=1)
    doc.add_paragraph("Texto de abertura do trabalho.")
    doc.add_heading("REFERÊNCIAS", level=1)
    doc.add_paragraph("SILVA, Maria. Sistema da moda. Belo Horizonte: Editora, 2020.")
    buf = io.BytesIO()
    doc.save(buf)
    return analyze_simulated("resumo.docx", buf.getvalue())


def test_abstract_in_range_with_keywords_accepted():
    assert findings(_doc(), "UFMG-RES-001") == []


def test_short_abstract_flagged_with_count():
    result = _doc(abstract="Resumo curto demais para a faixa prevista.")
    (f,) = findings(result, "UFMG-RES-001")
    assert f["severity"] == "attention"
    assert "7 palavras" in f["detected_value"]
    assert f["fix"] is None


def test_long_abstract_flagged():
    result = _doc(abstract=" ".join(["moda"] * 501) + ".")
    (f,) = findings(result, "UFMG-RES-001")
    assert "501 palavras" in f["detected_value"]


def test_keywords_wrong_separator_and_no_final_period_flagged():
    result = _doc(keywords="Palavras-chave: moda, arquivo, ateliê")
    (f,) = findings(result, "UFMG-RES-001")
    assert "vírgula" in f["detected_value"]
    assert "ponto final" in f["detected_value"]


def test_missing_keywords_flagged():
    result = _doc(keywords=None)
    (f,) = findings(result, "UFMG-RES-001")
    assert "palavras-chave não encontradas" in f["detected_value"]


def test_missing_abstract_is_unverifiable_not_error():
    result = _doc(abstract=None)
    (f,) = findings(result, "UFMG-RES-001")
    assert f["severity"] == "attention"
    assert "não identificado" in f["detected_value"]
