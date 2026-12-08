"""Regras da etapa 2: seção primária em nova página, sumário, natureza do trabalho, notas."""
import io

from docx import Document

from builders import NATUREZA, _add_toc
from conftest import findings
from correction_engine.apply import apply_corrections
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from pipeline import analyze_bytes


def _ids(result, rule_id):
    return [f["id"] for f in findings(result, rule_id) if f["fix"]]


# ------------------------------------------------ seção primária em nova página
def test_primary_heading_without_break_flagged(problem):
    (f,) = findings(problem, "UFMG-TIT-004")
    texts = [p["excerpt"] for p in f["location"]["paragraphs"]]
    assert texts == ["1 Introdução", "REFERÊNCIAS"]
    # "2 CONSIDERAÇÕES FINAIS" vem logo após quebra de seção de nova página: não é ocorrência


def test_page_break_fix_sets_property_only(problem, problem_bytes):
    out = apply_corrections(problem_bytes, problem["diagnosis"], _ids(problem, "UFMG-TIT-004"))
    m = analyze(DocxPackage.from_bytes(out["revised_bytes"]))
    intro = next(p for p in m.paragraphs if p.text == "1 Introdução")
    assert intro.props["page_break_before"]
    again = analyze_bytes("r.docx", out["revised_bytes"])
    assert findings(again, "UFMG-TIT-004") == []


def test_manual_page_break_counts_as_new_page():
    doc = Document()
    doc.add_heading("1 INTRODUÇÃO", 1)
    doc.add_paragraph("Texto.")
    doc.add_paragraph().add_run().add_break(__import__("docx").enum.text.WD_BREAK.PAGE)
    doc.add_heading("2 DESENVOLVIMENTO", 1)
    buf = io.BytesIO()
    doc.save(buf)
    assert findings(analyze_bytes("x.docx", buf.getvalue()), "UFMG-TIT-004") == []


# ------------------------------------------------------------------ sumário
def test_outdated_toc_reports_missing_title(problem):
    (f,) = findings(problem, "UFMG-SUM-001")
    assert f["detected_value"] == "1 título(s) ausente(s)"
    assert f["location"]["paragraphs"][0]["excerpt"] == "1.1 CONTEXTO DA PESQUISA"
    assert f["fix"] is None


def test_toc_paragraphs_are_not_body_text(problem):
    roles = problem["structure"]["roles"]
    assert roles.get("toc") == 3
    for rid in ("UFMG-TIP-002", "UFMG-TIP-003"):
        for f in findings(problem, rid):
            assert not any(p["excerpt"].startswith("2 CONSIDERAÇÕES FINAIS\t") for p in f["location"]["paragraphs"])


def _doc_with(manual_toc: bool | None) -> bytes:
    doc = Document()
    doc.add_heading("SUMÁRIO", 1)
    if manual_toc is True:
        for t in ("1 INTRODUÇÃO ........ 3", "2 MÉTODO ........ 4", "REFERÊNCIAS ........ 5"):
            doc.add_paragraph(t)
    elif manual_toc is False:
        _add_toc(doc, ["1 INTRODUÇÃO|3", "2 MÉTODO|4", "REFERÊNCIAS|5"])
    for t in ("1 INTRODUÇÃO", "2 MÉTODO", "REFERÊNCIAS"):
        doc.add_heading(t, 1)
        doc.add_paragraph("Texto.")
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_manual_toc_is_suggestion_and_matching():
    fs = findings(analyze_bytes("m.docx", _doc_with(True)), "UFMG-SUM-001")
    assert [f["severity"] for f in fs] == ["suggestion"]


def test_field_toc_matching_has_no_findings():
    assert findings(analyze_bytes("f.docx", _doc_with(False)), "UFMG-SUM-001") == []


def test_missing_toc_flagged():
    doc = Document()
    for t in ("1 INTRODUÇÃO", "2 MÉTODO", "REFERÊNCIAS"):
        doc.add_heading(t, 1)
        doc.add_paragraph("Texto.")
    buf = io.BytesIO()
    doc.save(buf)
    (f,) = findings(analyze_bytes("n.docx", buf.getvalue()), "UFMG-SUM-001")
    assert f["detected_value"] == "sumário não encontrado"


# ------------------------------------------------------- natureza do trabalho
def test_nature_note_detected_and_fixed(problem, problem_bytes):
    (f,) = findings(problem, "UFMG-EST-003")
    assert f["location"]["paragraphs"][0]["excerpt"].startswith("Trabalho de Conclusão de Curso")
    out = apply_corrections(problem_bytes, problem["diagnosis"], [f["id"]])
    m = analyze(DocxPackage.from_bytes(out["revised_bytes"]))
    nat = next(p for p in m.paragraphs if p.text == NATUREZA)
    assert nat.props["left_indent_twips"] == 4535 and nat.props["alignment"] == "both"
    assert {r.size_pt for r in nat.runs} == {10}


def test_nature_note_conform(conform):
    assert findings(conform, "UFMG-EST-003") == []


# ------------------------------------------------------------- notas de rodapé
def test_footnote_fix_changes_size_not_text_or_reference(problem, problem_bytes):
    out = apply_corrections(problem_bytes, problem["diagnosis"], _ids(problem, "UFMG-TIP-006"))
    assert out["integrity"]["ok"]
    m = analyze(DocxPackage.from_bytes(out["revised_bytes"]))
    (fn,) = m.footnotes
    assert fn.text == "Nota explicativa em tamanho 12."
    assert fn.sizes_pt == [10.0] and fn.line_multiples == [1.0]
    names = [c["name"] for c in out["integrity"]["checks"]]
    assert "notas de rodapé: texto idêntico" in names
