"""Documentos SINTÉTICOS para validar a leitura de paginação e layout.

Nenhum é trabalho real nem tem dados pessoais. Servem para conferir se o
analisador reconhece cada recurso; não substituem a validação com trabalhos
reais anonimizados (documentation/VALIDACAO_DOCUMENTOS.md)."""
from __future__ import annotations

import io

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


def _field(paragraph, instr: str, shown: str = "1", size_pt: float | None = None):
    def fld(kind):
        r = OxmlElement("w:r")
        f = OxmlElement("w:fldChar")
        f.set(qn("w:fldCharType"), kind)
        r.append(f)
        return r

    paragraph._p.append(fld("begin"))
    r = OxmlElement("w:r")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    r.append(it)
    paragraph._p.append(r)
    paragraph._p.append(fld("separate"))
    run = paragraph.add_run(shown)
    if size_pt:
        run.font.size = Pt(size_pt)
    paragraph._p.append(fld("end"))


def _save(doc) -> bytes:
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def build_layout_doc(number_zone: str = "header", number_size: float = 10, number_format: str | None = None,
                     with_toc: bool = True) -> bytes:
    """Capa, sumário (campo TOC), quebra de página, seção contínua, seção em paisagem
    e número de página no cabeçalho ou no rodapé."""
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    doc.add_paragraph("CAPA SINTÉTICA")
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    if with_toc:
        doc.add_paragraph("SUMÁRIO")
        _field(doc.add_paragraph(), 'TOC \\o "1-3" \\h \\z \\u', shown="1 INTRODUÇÃO ........ 3")
    doc.add_heading("1 INTRODUÇÃO", level=1)
    doc.add_paragraph("Parágrafo sintético da introdução.")
    cont = doc.add_section(WD_SECTION.CONTINUOUS)
    cont.page_width, cont.page_height = Cm(21), Cm(29.7)
    doc.add_paragraph("Texto numa seção contínua.")
    land = doc.add_section(WD_SECTION.NEW_PAGE)
    land.orientation = WD_ORIENT.LANDSCAPE
    land.page_width, land.page_height = Cm(29.7), Cm(21)
    doc.add_paragraph("Quadro largo em página paisagem.")
    zone = sec.header if number_zone == "header" else sec.footer
    p = zone.paragraphs[0]
    p.alignment = 2  # direita
    instr = "PAGE" + (f" \\* {number_format}" if number_format else "")
    _field(p, instr, shown="3", size_pt=number_size)
    return _save(doc)
