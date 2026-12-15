"""Verificações antes pendentes, agora implementadas (sem ativar nenhuma regra):
NUM-001 (rodapé, algarismos), NUM-002 (tamanho do número) e os critérios
técnicos de SUM-001. Documentos SINTÉTICOS (layout_builder)."""
import io

import pytest
from docx import Document

from conftest import simulated_verified_profile
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from layout_builder import build_layout_doc
from rules_engine.checks import check_toc
from rules_engine.engine import diagnose
from rules_engine.loader import load_profile


def _findings(data, rid):
    res = diagnose(analyze(DocxPackage.from_bytes(data)), simulated_verified_profile())
    return [f for f in res["findings"] if f["rule_id"] == rid]


def _rule(rid):
    return next(r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"] if r["id"] == rid)


# ---------------------------------------------------------------- NUM-001
def test_number_in_footer_is_a_position_finding_not_absence():
    fs = _findings(build_layout_doc(number_zone="footer"), "UFMG-NUM-001")
    pos = [f for f in fs if f["criterion"] == "posicao"]
    assert len(pos) == 1 and pos[0]["detected_value"] == "número de página no rodapé"
    assert not [f for f in fs if f["criterion"] == "exibicao" and not f["unverifiable"]]


def test_roman_numbering_in_textual_part_is_flagged():
    fs = _findings(build_layout_doc(number_format="ROMAN"), "UFMG-NUM-001")
    (f,) = [f for f in fs if f["criterion"] == "algarismos"]
    assert "ROMAN" in f["detected_value"] and f["criterion_kind"] == "normative" and f["fix"] is None


def test_arabic_numbering_has_no_numeral_finding():
    assert not [f for f in _findings(build_layout_doc(), "UFMG-NUM-001") if f["criterion"] == "algarismos"]


# ---------------------------------------------------------------- NUM-002
@pytest.mark.parametrize("size,flag", [(10, False), (11, False), (12, True), (9, True)])
def test_page_number_size_10_or_11(size, flag):
    fs = _findings(build_layout_doc(number_size=size), "UFMG-NUM-002")
    assert bool(fs) is flag
    for f in fs:
        assert f"{size} pt" in f["detected_value"] and f["fix"] is None  # só diagnostica


def test_page_number_size_not_applicable_without_page_field():
    doc = Document()
    doc.add_paragraph("Sem número de página.")
    buf = io.BytesIO()
    doc.save(buf)
    res = diagnose(analyze(DocxPackage.from_bytes(buf.getvalue())), simulated_verified_profile())
    assert next(r for r in res["rule_results"] if r["rule_id"] == "UFMG-NUM-002")["status"] == "not_applicable"


# ------------------------------------------------- SUM-001 (correspondência conferida)
def test_toc_rule_executes_with_conferred_origin():
    res = diagnose(analyze(DocxPackage.from_bytes(build_layout_doc())), simulated_verified_profile())
    r = next(r for r in res["rule_results"] if r["rule_id"] == "UFMG-SUM-001")
    assert r["status"] == "conform" and r["implemented"] is True
    assert not [f for f in res["findings"] if f["rule_id"] == "UFMG-SUM-001"]


def test_toc_field_matching_headings_raises_nothing():
    m = analyze(DocxPackage.from_bytes(build_layout_doc()))
    assert check_toc(_rule("UFMG-SUM-001"), m) == []


def test_typed_toc_and_mismatched_entries_are_technical_suggestions():
    doc = Document()
    styles = doc.styles
    toc_style = styles.add_style("toc 1", 1)
    doc.add_paragraph("SUMÁRIO")
    doc.add_paragraph("1 INTRODUÇÃO ........ 3", style=toc_style)
    doc.add_paragraph("2 MÉTODO ANTIGO ........ 5", style=toc_style)
    doc.add_heading("1 INTRODUÇÃO", level=1)
    doc.add_paragraph("Texto.")
    doc.add_heading("2 MÉTODO", level=1)
    doc.add_paragraph("Texto.")
    doc.add_heading("REFERÊNCIAS", level=1)
    buf = io.BytesIO()
    doc.save(buf)
    out = check_toc(_rule("UFMG-SUM-001"), analyze(DocxPackage.from_bytes(buf.getvalue())))
    by = {o["criterion"] + ":" + o["detected"].split(" ")[0]: o for o in out}
    assert "campo_toc:sumário" in by  # digitado, sem campo
    orphan = [o for o in out if "sem título igual" in o["detected"]]
    missing = [o for o in out if "sem entrada no sumário" in o["detected"]]
    assert orphan and "MÉTODO ANTIGO" in orphan[0]["locations"]["paragraphs"][0]["excerpt"]
    assert missing and {p["excerpt"] for p in missing[0]["locations"]["paragraphs"]} == {"2 MÉTODO", "REFERÊNCIAS"}
    assert all(o["severity"] == "suggestion" and o["fix"] is None for o in out)


def test_case_difference_from_caps_formatting_is_not_a_mismatch():
    m = analyze(DocxPackage.from_bytes(build_layout_doc()))
    for p in m.paragraphs:
        if p.role == "heading":
            p.text = p.text.lower()  # caixa alta só por formatação: o texto guardado é minúsculo
    assert check_toc(_rule("UFMG-SUM-001"), m) == []


def test_no_toc_is_declared_unverifiable():
    doc = Document()
    doc.add_heading("1 INTRODUÇÃO", level=1)
    buf = io.BytesIO()
    doc.save(buf)
    (o,) = check_toc(_rule("UFMG-SUM-001"), analyze(DocxPackage.from_bytes(buf.getvalue())))
    assert o.get("unverifiable") and o["detected"] == "sumário não identificado"


def test_toc_out_of_sequence_and_without_page_number_are_flagged():
    doc = Document()
    toc_style = doc.styles.add_style("toc 1", 1)
    doc.add_paragraph("SUMÁRIO")
    doc.add_paragraph("2 MÉTODO ........ 5", style=toc_style)
    doc.add_paragraph("1 INTRODUÇÃO", style=toc_style)
    doc.add_heading("1 INTRODUÇÃO", level=1)
    doc.add_paragraph("Texto.")
    doc.add_heading("2 MÉTODO", level=1)
    doc.add_paragraph("Texto.")
    buf = io.BytesIO(); doc.save(buf)
    out = check_toc(_rule("UFMG-SUM-001"), analyze(DocxPackage.from_bytes(buf.getvalue())))
    assert any("fora da sequência" in o["detected"] for o in out)
    assert any("sem número de folha" in o["detected"] for o in out)


def test_page_number_in_footer_does_not_duplicate_unverifiable_notice():
    fs = _findings(build_layout_doc(number_zone="footer"), "UFMG-NUM-001")
    assert not [f for f in fs if f["unverifiable"]]
