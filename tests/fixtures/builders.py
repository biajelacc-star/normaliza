"""Gera documentos de teste com recursos complexos do Word.

Os documentos são criados em tempo de teste (nada de trabalho real de
estudante no repositório).
"""
from __future__ import annotations

import io

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

LOREM = (
    "A moda constitui um sistema de signos que atravessa a vida social e se transforma "
    "conforme as condições materiais e simbólicas de cada época, o que exige do pesquisador "
    "atenção às fontes, aos objetos e às práticas de produção e consumo."
)
FOOTNOTES_CT = "application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _png_bytes() -> bytes:
    from PIL import Image

    img = Image.new("RGB", (120, 80), (180, 120, 90))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _add_page_field(paragraph):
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
    it.text = " PAGE "
    r.append(it)
    paragraph._p.append(r)
    paragraph._p.append(fld("separate"))
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    paragraph._p.append(r)
    paragraph._p.append(fld("end"))


def _add_hyperlink(paragraph, url: str, text: str):
    rid = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = text
    r.append(t)
    h.append(r)
    paragraph._p.append(h)


def _add_footnotes(doc, notes: list[tuple[str, float]]):
    body = [
        f'<w:footnotes xmlns:w="{W}">',
        '<w:footnote w:type="separator" w:id="-1"><w:p><w:r><w:separator/></w:r></w:p></w:footnote>',
        '<w:footnote w:type="continuationSeparator" w:id="0"><w:p><w:r><w:continuationSeparator/></w:r></w:p></w:footnote>',
    ]
    for i, (text, size) in enumerate(notes, start=1):
        sz = int(size * 2)
        body.append(
            f'<w:footnote w:id="{i}"><w:p><w:pPr><w:spacing w:line="240" w:lineRule="auto"/></w:pPr>'
            f'<w:r><w:rPr><w:vertAlign w:val="superscript"/></w:rPr><w:footnoteRef/></w:r>'
            f'<w:r><w:rPr><w:sz w:val="{sz}"/></w:rPr><w:t xml:space="preserve"> {text}</w:t></w:r></w:p></w:footnote>'
        )
    body.append("</w:footnotes>")
    part = Part(PackURI("/word/footnotes.xml"), FOOTNOTES_CT, "".join(body).encode("utf-8"), doc.part.package)
    doc.part.relate_to(part, RT.FOOTNOTES)


def _footnote_ref(paragraph, note_id: int):
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    va = OxmlElement("w:vertAlign")
    va.set(qn("w:val"), "superscript")
    rpr.append(va)
    r.append(rpr)
    ref = OxmlElement("w:footnoteReference")
    ref.set(qn("w:id"), str(note_id))
    r.append(ref)
    paragraph._p.append(r)


def _add_toc(doc, entries: list[str]):
    """Sumário como campo TOC com resultado já calculado (como o Word grava)."""
    def fld(kind):
        r = OxmlElement("w:r")
        f = OxmlElement("w:fldChar")
        f.set(qn("w:fldCharType"), kind)
        r.append(f)
        return r

    for i, entry in enumerate(entries):
        par = doc.add_paragraph()
        if i == 0:
            par._p.append(fld("begin"))
            r = OxmlElement("w:r")
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = ' TOC \\o "1-3" \\h \\z \\u '
            r.append(it)
            par._p.append(r)
            par._p.append(fld("separate"))
        title, _, page = entry.partition("|")
        r = OxmlElement("w:r")
        t = OxmlElement("w:t")
        t.text = title
        r.append(t)
        r.append(OxmlElement("w:tab"))
        t2 = OxmlElement("w:t")
        t2.text = page
        r.append(t2)
        par._p.append(r)
        if i == len(entries) - 1:
            par._p.append(fld("end"))


NATUREZA = (
    "Trabalho de Conclusão de Curso apresentado ao Curso de Design de Moda da Escola de Belas Artes "
    "da Universidade Federal de Minas Gerais, como requisito parcial para obtenção do título de Bacharel."
)


def _set_section_page(section, width_cm, height_cm, top, left, bottom, right, landscape=False):
    section.orientation = WD_ORIENT.LANDSCAPE if landscape else WD_ORIENT.PORTRAIT
    section.page_width, section.page_height = Cm(width_cm), Cm(height_cm)
    section.top_margin, section.left_margin = Cm(top), Cm(left)
    section.bottom_margin, section.right_margin = Cm(bottom), Cm(right)


def _save(doc) -> bytes:
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def build_problem_tcc() -> bytes:
    """TCC com várias não conformidades e todos os elementos complexos."""
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    sec = doc.sections[0]
    _set_section_page(sec, 21.59, 27.94, 2.5, 2.5, 2.5, 2.5)  # Carta, margens 2,5
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _add_page_field(hp)

    for t in ("UNIVERSIDADE FEDERAL DE MINAS GERAIS", "Escola de Belas Artes", "Autora Exemplo", "TÍTULO DO TRABALHO"):
        doc.add_paragraph(t).alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph(NATUREZA).alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_heading("RESUMO", level=1)
    doc.add_paragraph("Resumo do trabalho. " * 5)
    doc.add_heading("SUMÁRIO", level=1)
    _add_toc(doc, ["1 INTRODUÇÃO|3", "2 CONSIDERAÇÕES FINAIS|5", "REFERÊNCIAS|6"])  # desatualizado: falta 1.1

    doc.add_heading("1 Introdução", level=1)
    p = doc.add_paragraph(LOREM + " ")
    _footnote_ref(p, 1)
    doc.add_paragraph(LOREM).paragraph_format.line_spacing = 1.0
    p = doc.add_paragraph("Ver acervo em ")
    _add_hyperlink(p, "https://repositorio.ufmg.br/", "repositório institucional")
    doc.add_paragraph("Primeiro item da lista", style="List Bullet")

    doc.add_heading("1.1 CONTEXTO DA PESQUISA", level=2)
    q = doc.add_paragraph(LOREM + " " + LOREM)
    q.paragraph_format.left_indent = Cm(3)
    q.paragraph_format.line_spacing = 1.5
    for r in q.runs:
        r.font.size = Pt(12)
    ok = doc.add_paragraph(LOREM)
    ok.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    ok.paragraph_format.line_spacing = 1.5
    ok.paragraph_format.first_line_indent = Cm(1.25)
    for r in ok.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)

    doc.add_paragraph("Tabela 1 – Distribuição dos entrevistados")
    t = doc.add_table(rows=2, cols=2)
    t.style = "Table Grid"
    for i, txt in enumerate(("Grupo", "Total", "A", "12")):
        t.cell(i // 2, i % 2).text = txt
    doc.add_paragraph("Fonte: elaborado pela autora.")
    doc.add_paragraph().add_run().add_picture(io.BytesIO(_png_bytes()), width=Cm(4))
    doc.add_paragraph("Figura 1 – Amostra têxtil")

    land = doc.add_section(WD_SECTION.NEW_PAGE)
    _set_section_page(land, 29.7, 21.0, 2.0, 2.0, 2.0, 2.0, landscape=True)
    doc.add_paragraph("Quadro 1 – Ficha técnica em paisagem")
    q2 = doc.add_table(rows=1, cols=3)
    q2.style = "Table Grid"
    back = doc.add_section(WD_SECTION.NEW_PAGE)
    _set_section_page(back, 21.59, 27.94, 2.5, 2.5, 2.5, 2.5)

    doc.add_heading("2 CONSIDERAÇÕES FINAIS", level=1)
    doc.add_paragraph(LOREM)
    doc.add_heading("REFERÊNCIAS", level=1)
    for ref in (
        "BARTHES, Roland. Sistema da moda. São Paulo: WMF Martins Fontes, 2009.",
        "SOUZA, Gilda de Mello e. O espírito das roupas: a moda no século dezenove. São Paulo: Companhia das Letras, 1987.",
    ):
        rp = doc.add_paragraph(ref)
        rp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        rp.paragraph_format.line_spacing = 1.5
    _add_footnotes(doc, [("Nota explicativa em tamanho 12.", 12)])
    return _save(doc)


def build_conforming_tcc() -> bytes:
    """TCC que atende às regras objetivas ativas do perfil."""
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    doc.styles["Heading 1"].paragraph_format.page_break_before = True
    for lvl, bold in ((1, True), (2, False)):
        st = doc.styles[f"Heading {lvl}"]
        st.font.name = "Times New Roman"
        st.font.size = Pt(12)
        st.font.bold = bold
        st.font.italic = False
        st.font.color.rgb = None
        rpr = st.element.get_or_add_rPr()
        fonts = rpr.find(qn("w:rFonts"))
        for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if fonts is not None and fonts.get(qn(attr)) is not None:
                del fonts.attrib[qn(attr)]
    sec = doc.sections[0]
    _set_section_page(sec, 21.0, 29.7, 3, 3, 2, 2)
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _add_page_field(hp)

    def body(text):
        p = doc.add_paragraph(text)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.first_line_indent = Cm(1.25)
        return p

    doc.add_paragraph("UNIVERSIDADE FEDERAL DE MINAS GERAIS").alignment = WD_ALIGN_PARAGRAPH.CENTER
    nat = doc.add_paragraph(NATUREZA)
    nat.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    nat.paragraph_format.left_indent = Cm(8)
    nat.paragraph_format.line_spacing = 1.0
    for r in nat.runs:
        r.font.size = Pt(10)
    doc.add_heading("SUMÁRIO", level=1)
    _add_toc(doc, ["1 INTRODUÇÃO|3", "1.1 Contexto da pesquisa|3", "REFERÊNCIAS|4"])
    doc.add_heading("1 INTRODUÇÃO", level=1)
    p = body(LOREM)
    _footnote_ref(p, 1)
    doc.add_heading("1.1 Contexto da pesquisa", level=2)
    body(LOREM)
    q = doc.add_paragraph(LOREM + " " + LOREM)
    q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    q.paragraph_format.left_indent = Cm(4)
    q.paragraph_format.line_spacing = 1.0
    for r in q.runs:
        r.font.size = Pt(10)
    doc.add_heading("REFERÊNCIAS", level=1)
    rp = doc.add_paragraph("BARTHES, Roland. Sistema da moda. São Paulo: WMF Martins Fontes, 2009.")
    rp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    rp.paragraph_format.line_spacing = 1.0
    for h in (p for p in doc.paragraphs if p.style.name.startswith("Heading")):
        h.paragraph_format.left_indent = Cm(0)
        h.paragraph_format.first_line_indent = Cm(0)
    _add_footnotes(doc, [("Nota explicativa em tamanho 10.", 10)])
    return _save(doc)
