"""Rodada da tarde de 2026-12-16: documentos novos e difíceis.

Controle correto completo, difícil com citação longa entre aspas e recuo
parcial, e controles de falso positivo para a classificação nova.
"""
import io

from docx import Document
from docx.shared import Cm, Pt

from conftest import simulated_verified_profile
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from rules_engine.engine import diagnose

LONG = (
    "A vendedora separa a arara por tecido, depois por cor, e só então decide o "
    "preço de cada peça, porque a cliente de brechó compra primeiro pelo toque "
    "e pela memória que a roupa carrega, e o preço vem depois dessa leitura "
    "rápida que ela faz com a mão, com o olho e com a lembrança de outra roupa "
    "parecida que já teve em casa"
)


def _bytes(doc):
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _findings(data, rid):
    res = diagnose(analyze(DocxPackage.from_bytes(data)), simulated_verified_profile())
    return [f for f in res["findings"] if f["rule_id"] == rid], res


def _doc(text, left_cm=2, size=12):
    doc = Document()
    doc.add_heading("1 INTRODUÇÃO", level=1)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(left_cm)
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run(text)
    r.font.size = Pt(size)
    doc.add_heading("REFERÊNCIAS", level=1)
    return _bytes(doc)


def test_long_quote_with_quotes_and_partial_indent_is_recognized():
    data = _doc(f"“{LONG}” (Costa, 2021, p. 22)")
    assert _findings(data, "UFMG-CIT-001")[0], "fonte 12 em citação longa deve apontar"
    assert _findings(data, "UFMG-CIT-002")[0], "recuo de 2 cm deve apontar"


def test_long_quote_partial_indent_without_quotes_is_recognized():
    data = _doc(f"{LONG} (Costa, 2021, p. 22)")
    assert _findings(data, "UFMG-CIT-002")[0]


def test_commentary_with_short_quoted_phrase_is_not_long_quote():
    text = (
        f"{LONG} e a entrevistada resumiu o gesto numa frase curta, "
        "“a gente vende lembrança”, que aparece aqui só como exemplo dentro "
        "do comentário da autora sobre o campo realizado na cidade "
        "(Costa, 2021, p. 22)."
    )
    data = _doc(text, left_cm=0)
    assert _findings(data, "UFMG-CIT-001")[0] == []
