"""Escapes do teste diferente de 2026-12-16, corrigidos.

Citação longa sem recuo, sumário digitado sem estilo e tamanho da
paginação em campo PAGE sem texto no run. Cada conserto tem controle
correto para não gerar falso positivo.
"""
import io
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from conftest import simulated_verified_profile
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from rules_engine.checks import check_toc
from rules_engine.engine import diagnose
from rules_engine.loader import load_profile

DIFERENTE = Path(__file__).resolve().parents[3] / "teste-diferente-2026-12-16" / "tcc-diferente.docx"

LONG_QUOTE = (
    "A vendedora separa a arara por tecido, depois por cor, e só então decide o "
    "preço de cada peça, porque a cliente de brechó compra primeiro pelo toque "
    "e pela memória que a roupa carrega, e o preço vem depois dessa leitura "
    "rápida que ela faz com a mão, com o olho e com a lembrança de outra roupa "
    "parecida que já teve em casa (Mendes, 2021, p. 44)."
)


def _bytes(doc):
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _findings(data, rid):
    res = diagnose(analyze(DocxPackage.from_bytes(data)), simulated_verified_profile())
    return [f for f in res["findings"] if f["rule_id"] == rid], res


def _doc_with_quote(first_line_cm=0, left_cm=0, size=12, text=LONG_QUOTE):
    doc = Document()
    doc.add_heading("1 INTRODUÇÃO", level=1)
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(first_line_cm)
    p.paragraph_format.left_indent = Cm(left_cm)
    r = p.add_run(text)
    r.font.size = Pt(size)
    doc.add_heading("REFERÊNCIAS", level=1)
    return _bytes(doc)


def test_long_quote_without_indent_is_recognized():
    fs, _ = _findings(_doc_with_quote(), "UFMG-CIT-001")
    assert fs, "citação longa sem recuo deve gerar ocorrência de fonte"
    fs2, _ = _findings(_doc_with_quote(), "UFMG-CIT-002")
    assert fs2, "citação longa sem recuo deve gerar ocorrência de recuo"


def test_body_paragraph_with_first_line_indent_is_not_long_quote():
    # Controle: parágrafo comum longo terminando em citação, com recuo de
    # primeira linha do corpo, não é citação longa.
    fs, res = _findings(_doc_with_quote(first_line_cm=1.25), "UFMG-CIT-001")
    assert fs == []
    assert next(r for r in res["rule_results"] if r["rule_id"] == "UFMG-CIT-001")["status"] == "not_applicable"


def test_short_quoted_citation_is_not_long_quote():
    text = 'Uma vendedora resumiu assim: "a gente vende roupa, mas entrega lembrança" (Ribeiro, 2022, p. 18).'
    fs, _ = _findings(_doc_with_quote(text=text), "UFMG-CIT-001")
    assert fs == []


def test_typed_toc_without_style_is_identified():
    doc = Document()
    doc.add_heading("SUMÁRIO", level=1)
    for entry in ("1 INTRODUÇÃO .... 5", "2 MÉTODOS .... 7", "3 RESULTADOS .... 9", "REFERÊNCIAS .... 11"):
        doc.add_paragraph(entry)
    doc.add_heading("1 INTRODUÇÃO", level=1)
    doc.add_paragraph("Texto.")
    doc.add_heading("2 METODOLOGIA", level=1)
    doc.add_paragraph("Texto.")
    doc.add_heading("REFERÊNCIAS", level=1)
    rule = next(r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"] if r["id"] == "UFMG-SUM-001")
    out = check_toc(rule, analyze(DocxPackage.from_bytes(_bytes(doc))))
    assert not any(o.get("unverifiable") for o in out)
    orphan = [o for o in out if "sem título igual" in o["detected"]]
    assert orphan and "2" in orphan[0]["detected"]
    excerpts = {p["excerpt"] for p in orphan[0]["locations"]["paragraphs"]}
    assert any("MÉTODOS" in e for e in excerpts) and any("RESULTADOS" in e for e in excerpts)
    assert any("sem entrada no sumário" in o["detected"] for o in out)


def test_typed_toc_matching_headings_has_no_mismatch():
    doc = Document()
    doc.add_heading("SUMÁRIO", level=1)
    for entry in ("1 INTRODUÇÃO .... 5", "REFERÊNCIAS .... 11"):
        doc.add_paragraph(entry)
    doc.add_heading("1 INTRODUÇÃO", level=1)
    doc.add_paragraph("Texto.")
    doc.add_heading("REFERÊNCIAS", level=1)
    rule = next(r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"] if r["id"] == "UFMG-SUM-001")
    out = check_toc(rule, analyze(DocxPackage.from_bytes(_bytes(doc))))
    assert not any("sem título igual" in o["detected"] or "sem entrada" in o["detected"] for o in out)


def _doc_with_footer_page(size):
    doc = Document()
    sec = doc.sections[0]
    footer_p = sec.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer_p.add_run()
    for tag, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if text:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = text
        else:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        run._r.append(el)
    run.font.size = Pt(size)
    doc.add_heading("1 INTRODUÇÃO", level=1)
    doc.add_paragraph("Texto.")
    return _bytes(doc)


def test_page_field_size_without_text_run_is_read():
    fs, _ = _findings(_doc_with_footer_page(14), "UFMG-NUM-002")
    assert fs and "14 pt" in fs[0]["detected_value"]


def test_page_field_size_10_is_conform():
    fs, _ = _findings(_doc_with_footer_page(10), "UFMG-NUM-002")
    assert fs == []


def test_different_file_escapes_are_fixed():
    if not DIFERENTE.exists():
        return
    data = DIFERENTE.read_bytes()
    res = diagnose(analyze(DocxPackage.from_bytes(data)), simulated_verified_profile())
    by_rule = {}
    for f in res["findings"]:
        by_rule.setdefault(f["rule_id"], []).append(f)
    assert by_rule.get("UFMG-CIT-001"), "CIT-001 deve apontar a citação longa sem recuo"
    assert by_rule.get("UFMG-CIT-002"), "CIT-002 deve apontar a falta de recuo"
    assert by_rule.get("UFMG-NUM-002"), "NUM-002 deve ler fonte 14 do rodapé"
    assert any("sem título igual" in f["detected_value"] for f in by_rule.get("UFMG-SUM-001", []))
    assert not any(f.get("unverifiable") for f in by_rule.get("UFMG-SUM-001", []))
