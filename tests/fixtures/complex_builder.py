"""DOCX-001: documento com recursos avançados do Word, para testar preservação.

Inclui: caixa de texto (mc:AlternateContent + VML), equação (OMML), comentário,
células mescladas (gridSpan e vMerge), marcadores, campo PAGE no cabeçalho,
cabeçalho de primeira página diferente, quebra de seção contínua, hyperlink,
nota de rodapé, imagem e alteração de formatação controlada (pPrChange).
Ainda não inclui SmartArt, objeto OLE incorporado nem imagem ancorada
(limitação registrada na documentação).
"""
from __future__ import annotations

import io

from docx import Document
from docx.enum.section import WD_SECTION
from docx.oxml import parse_xml
from docx.shared import Cm, Pt

from builders import LOREM, _add_footnotes, _add_hyperlink, _add_page_field, _footnote_ref, _png_bytes

NSDECL = (
    'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
    'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
    'xmlns:v="urn:schemas-microsoft-com:vml" '
    'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"'
)

TEXTBOX_RUN = f"""<w:r {NSDECL}>
  <mc:AlternateContent>
    <mc:Choice Requires="v">
      <w:pict><v:shape id="caixa1" style="width:200pt;height:40pt" type="#_x0000_t202">
        <v:textbox><w:txbxContent><w:p><w:r><w:t>Texto dentro da caixa</w:t></w:r></w:p></w:txbxContent></v:textbox>
      </v:shape></w:pict>
    </mc:Choice>
    <mc:Fallback>
      <w:pict><v:shape id="caixa1f" style="width:200pt;height:40pt" type="#_x0000_t202">
        <v:textbox><w:txbxContent><w:p><w:r><w:t>Texto dentro da caixa</w:t></w:r></w:p></w:txbxContent></v:textbox>
      </v:shape></w:pict>
    </mc:Fallback>
  </mc:AlternateContent>
</w:r>"""

EQUATION = f"""<m:oMathPara {NSDECL}><m:oMath><m:r><m:t>E=m</m:t></m:r><m:sSup><m:e><m:r><m:t>c</m:t></m:r></m:e><m:sup><m:r><m:t>2</m:t></m:r></m:sup></m:sSup></m:oMath></m:oMathPara>"""

TRACKED_PPR_CHANGE = f"""<w:pPrChange {NSDECL} w:id="901" w:author="Orientadora" w:date="2026-12-01T10:00:00Z"><w:pPr><w:jc w:val="left"/></w:pPr></w:pPrChange>"""


def _bookmark(paragraph, name: str, bid: int):
    start = parse_xml(f'<w:bookmarkStart {NSDECL} w:id="{bid}" w:name="{name}"/>')
    end = parse_xml(f'<w:bookmarkEnd {NSDECL} w:id="{bid}"/>')
    paragraph._p.insert(1 if paragraph._p.pPr is not None else 0, start)
    paragraph._p.append(end)


def build_complex_tcc() -> bytes:
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.59), Cm(27.94)
    sec.top_margin = sec.left_margin = sec.bottom_margin = sec.right_margin = Cm(2.5)
    sec.different_first_page_header_footer = True
    sec.first_page_header.paragraphs[0].text = "Cabeçalho só da primeira página"
    _add_page_field(sec.header.paragraphs[0])

    doc.add_paragraph("UNIVERSIDADE FEDERAL DE MINAS GERAIS")
    doc.add_heading("1 INTRODUÇÃO", 1)
    p = doc.add_paragraph(LOREM + " ")
    _footnote_ref(p, 1)
    _bookmark(p, "_Ref_intro", 501)

    p = doc.add_paragraph("Parágrafo com caixa de texto ancorada: ")
    p._p.append(parse_xml(TEXTBOX_RUN))

    p = doc.add_paragraph("Equação de exemplo: ")
    p._p.append(parse_xml(EQUATION))

    p = doc.add_paragraph("Parágrafo comentado pela orientadora.")
    doc.add_comment(p.runs, text="Rever este trecho.", author="Orientadora", initials="OR")

    p = doc.add_paragraph("Parágrafo com mudança de formatação controlada pendente.")
    p._p.get_or_add_pPr().append(parse_xml(TRACKED_PPR_CHANGE))

    p = doc.add_paragraph("Consulte ")
    _add_hyperlink(p, "https://repositorio.ufmg.br/", "o repositório")

    t = doc.add_table(rows=3, cols=3)
    t.style = "Table Grid"
    t.cell(0, 0).merge(t.cell(0, 1))          # gridSpan
    t.cell(1, 2).merge(t.cell(2, 2))          # vMerge
    t.cell(0, 0).text = "Material"
    t.cell(1, 0).text = "Linho"

    doc.add_paragraph().add_run().add_picture(io.BytesIO(_png_bytes()), width=Cm(3))
    doc.add_paragraph("Figura 1 – Amostra")

    doc.add_section(WD_SECTION.CONTINUOUS)
    doc.add_paragraph(LOREM)
    doc.add_heading("REFERÊNCIAS", 1)
    doc.add_paragraph("BARTHES, Roland. Sistema da moda. São Paulo: WMF Martins Fontes, 2009.")
    _add_footnotes(doc, [("Nota de rodapé.", 12)])
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
