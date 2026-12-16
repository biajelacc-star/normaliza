"""Documento sintético difícil da noite de 15 para 16/12/2026.

Junta, num arquivo só, os casos que costumam quebrar a leitura: título sem
estilo formatado na mão, citação longa com recuo errado de 2 cm, legenda
livre sem "Figura N", legenda numerada errada, tabela, imagem, nota de
rodapé, sumário digitado divergente e referências fora de ordem.
Nada de trabalho real de estudante: texto e dados são inventados aqui.
"""
from __future__ import annotations

import io

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

from builders import LOREM, _add_footnotes, _footnote_ref, _png_bytes, _save, _set_section_page


def build_difficult_tcc() -> bytes:
    doc = Document()
    doc.styles["Normal"].font.name = "Times New Roman"
    doc.styles["Normal"].font.size = Pt(12)
    _set_section_page(doc.sections[0], 21.0, 29.7, 3, 3, 2, 2)

    existing = {s.name for s in doc.styles}
    for name in ("TOC 1", "TOC 2"):
        if name not in existing:
            doc.styles.add_style(name, 1)
    doc.add_heading("SUMÁRIO", level=1)
    for text in (
        "1 INTRODUÇÃO .......... 5",
        "2 METODOLOGIA ANTIGA .......... 9",  # título que não existe mais no texto
        "3 RESULTADOS .......... 12",
        "REFERÊNCIAS",  # sem número de folha
    ):
        doc.add_paragraph(text, style="TOC 1")

    doc.add_heading("1 INTRODUÇÃO", level=1)
    p = doc.add_paragraph(LOREM)
    _footnote_ref(p, 1)
    # Citação longa com recuo errado de 2 cm, fonte 10 e espaço simples.
    quote = doc.add_paragraph(LOREM + " " + LOREM + " (BARTHES, 2009, p. 42).")
    quote.paragraph_format.left_indent = Cm(2)
    quote.paragraph_format.line_spacing = 1.0
    for run in quote.runs:
        run.font.size = Pt(10)

    # Título sem estilo, formatado na mão.
    title = doc.add_paragraph("2 METODOLOGIA")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.runs[0].bold = True
    title.runs[0].font.size = Pt(14)
    doc.add_paragraph(LOREM)

    doc.add_heading("3 RESULTADOS", level=1)
    doc.add_paragraph().add_run().add_picture(io.BytesIO(_png_bytes()), width=Cm(5))
    # Legenda livre, sem "Figura N", já em fonte 10 e espaço simples.
    caption = doc.add_paragraph("Amostra do tecido coletado em campo, vista frontal.")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.paragraph_format.line_spacing = 1.0
    for run in caption.runs:
        run.font.size = Pt(10)
    # Legenda numerada errada, fonte 12, e indicação de fonte errada.
    doc.add_paragraph("Tabela 1 – Distribuição dos entrevistados por grupo")
    table = doc.add_table(rows=3, cols=3)
    table.style = "Table Grid"
    for i, text in enumerate(("Grupo", "A", "B", "Total", "12", "9", "Média", "4", "3")):
        table.cell(i // 3, i % 3).text = text
    source = doc.add_paragraph("Fonte: elaborado pela autora.")
    source.paragraph_format.line_spacing = 1.5
    for run in source.runs:
        run.font.size = Pt(12)

    doc.add_heading("REFERÊNCIAS", level=1)
    for ref in (
        "SOUZA, Gilda de Mello e. O espírito das roupas. São Paulo: Companhia das Letras, 1987.",
        "BARTHES, Roland. Sistema da moda. São Paulo: WMF Martins Fontes, 2009.",
        "ÁVILA, Maria. Tecidos e memória. Belo Horizonte: UFMG, 2015.",
    ):
        rp = doc.add_paragraph(ref)
        rp.paragraph_format.line_spacing = 1.0
    _add_footnotes(doc, [("Nota explicativa longa. " * 8, 12)])
    return _save(doc)


def build_large_tcc(sections: int = 60, paragraphs_per_section: int = 8) -> bytes:
    """Arquivo grande sintético: muitas seções, tabelas e imagens."""
    doc = Document()
    doc.styles["Normal"].font.name = "Times New Roman"
    doc.styles["Normal"].font.size = Pt(12)
    _set_section_page(doc.sections[0], 21.0, 29.7, 3, 3, 2, 2)
    doc.add_heading("1 INTRODUÇÃO", level=1)
    doc.add_paragraph(LOREM)
    for s in range(2, sections + 2):
        doc.add_heading(f"{s} SEÇÃO {s}", level=1)
        doc.add_heading(f"{s}.1 Detalhe da seção {s}", level=2)
        for _ in range(paragraphs_per_section):
            p = doc.add_paragraph(LOREM + " " + LOREM)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.first_line_indent = Cm(1.25)
        if s % 6 == 0:
            doc.add_paragraph(f"Tabela {s // 6} – Dados da seção {s}")
            table = doc.add_table(rows=4, cols=3)
            table.style = "Table Grid"
            for i in range(12):
                table.cell(i // 3, i % 3).text = f"Célula {i}"
            doc.add_paragraph().add_run().add_picture(io.BytesIO(_png_bytes()), width=Cm(4))
            doc.add_paragraph(f"Figura {s // 6} – Amostra da seção {s}")
    doc.add_heading("REFERÊNCIAS", level=1)
    rp = doc.add_paragraph("BARTHES, Roland. Sistema da moda. São Paulo: WMF Martins Fontes, 2009.")
    rp.paragraph_format.line_spacing = 1.0
    return _save(doc)
