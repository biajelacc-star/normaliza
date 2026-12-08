"""Leitura de paginação e layout (documentos SINTÉTICOS de layout_builder)."""
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from layout_builder import build_layout_doc


def _model(**kw):
    return analyze(DocxPackage.from_bytes(build_layout_doc(**kw)))


def test_toc_field_page_break_and_section_types_are_read():
    inv = _model().inventory
    assert inv["has_toc_field"] is True
    assert inv["page_breaks"] >= 1
    assert inv["section_breaks"] == {"continuous": 1, "nextPage": 1}
    assert inv["landscape_sections"] == 1


def test_page_number_in_header_with_size_and_alignment():
    m = _model(number_zone="header", number_size=10)
    (h,) = m.headers
    assert h.has_page_field and h.zone == "header" and h.page_field_alignment == "right"
    assert h.page_field_sizes == [10.0] and h.page_field_format is None
    assert m.footers == []


def test_page_number_in_footer_is_read_as_footer():
    m = _model(number_zone="footer", number_size=12)
    assert not any(h.has_page_field for h in m.headers)
    (f,) = m.footers
    assert f.zone == "footer" and f.has_page_field and f.page_field_sizes == [12.0]
    assert m.inventory["footers"] == 1


def test_roman_format_switch_is_read():
    (h,) = _model(number_format="ROMAN").headers
    assert h.page_field_format == "ROMAN"


def test_toc_paragraph_is_not_treated_as_body_text():
    m = _model()
    toc = [p for p in m.paragraphs if "INTRODUÇÃO ........" in p.text]
    assert toc and all(p.role == "toc" for p in toc)
