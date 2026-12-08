"""Documento com objetos que o Word costuma gerar e que o NORMALIZA nunca altera:

- SmartArt (gráfico de diagrama com as partes data, layout, quickStyle e colors);
- objeto OLE incorporado (w:object + o:OLEObject + imagem de pré-visualização);
- imagem ancorada (wp:anchor com posição, quebra de texto e ordem de empilhamento).

Os XML são mínimos e escritos à mão; servem para provar preservação, não para
reproduzir exatamente a saída do Word.
"""
from __future__ import annotations

import io
from copy import deepcopy

from docx import Document
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import parse_xml
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from builders import LOREM, _png_bytes

DGM = "http://schemas.openxmlformats.org/drawingml/2006/diagram"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
RT = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
CT = "application/vnd.openxmlformats-officedocument.drawingml."
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"

SMARTART_PARTS = {
    "data": ("diagramData", "diagramData+xml", f"""<dgm:dataModel xmlns:dgm="{DGM}" xmlns:a="{A}"><dgm:ptLst>
<dgm:pt modelId="{{00000000-0000-0000-0000-000000000001}}" type="doc"><dgm:prSet/><dgm:spPr/><dgm:t><a:bodyPr/><a:p><a:r><a:t>Processo</a:t></a:r></a:p></dgm:t></dgm:pt>
<dgm:pt modelId="{{00000000-0000-0000-0000-000000000002}}"><dgm:prSet/><dgm:spPr/><dgm:t><a:bodyPr/><a:p><a:r><a:t>Pesquisa</a:t></a:r></a:p></dgm:t></dgm:pt>
<dgm:pt modelId="{{00000000-0000-0000-0000-000000000003}}"><dgm:prSet/><dgm:spPr/><dgm:t><a:bodyPr/><a:p><a:r><a:t>Modelagem</a:t></a:r></a:p></dgm:t></dgm:pt>
</dgm:ptLst><dgm:cxnLst>
<dgm:cxn modelId="{{00000000-0000-0000-0000-000000000011}}" srcId="{{00000000-0000-0000-0000-000000000001}}" destId="{{00000000-0000-0000-0000-000000000002}}" srcOrd="0" destOrd="0"/>
<dgm:cxn modelId="{{00000000-0000-0000-0000-000000000012}}" srcId="{{00000000-0000-0000-0000-000000000001}}" destId="{{00000000-0000-0000-0000-000000000003}}" srcOrd="1" destOrd="0"/>
</dgm:cxnLst><dgm:bg/><dgm:whole/></dgm:dataModel>"""),
    "layout": ("diagramLayout", "diagramLayout+xml", f'<dgm:layoutDef xmlns:dgm="{DGM}" uniqueId="urn:microsoft.com/office/officeart/2005/8/layout/default"><dgm:layoutNode name="diagram"/></dgm:layoutDef>'),
    "quickStyle": ("diagramQuickStyle", "diagramStyle+xml", f'<dgm:styleDef xmlns:dgm="{DGM}" uniqueId="urn:microsoft.com/office/officeart/2005/8/quickstyle/simple1"/>'),
    "colors": ("diagramColors", "diagramColors+xml", f'<dgm:colorsDef xmlns:dgm="{DGM}" uniqueId="urn:microsoft.com/office/officeart/2005/8/colors/accent1_2"/>'),
}

OLE_CT = "application/vnd.openxmlformats-officedocument.oleObject"
# Conteúdo opaco: o NORMALIZA nunca abre nem executa objetos incorporados.
OLE_BLOB = b"NORMALIZA-TESTE-OBJETO-OLE-OPACO\x00" * 64


def _add_part(doc, name: str, content_type: str, blob: bytes, reltype: str) -> str:
    part = Part(PackURI(name), content_type, blob, doc.part.package)
    return doc.part.relate_to(part, reltype)


def _smartart_run(doc) -> str:
    rids = {}
    for key, (rel, ct, xml) in SMARTART_PARTS.items():
        rids[key] = _add_part(doc, f"/word/diagrams/{key}1.xml", CT + ct, xml.encode("utf-8"), RT + rel)
    return f"""<w:r xmlns:w="{W}" xmlns:wp="{WP}" xmlns:a="{A}" xmlns:r="{R}" xmlns:dgm="{DGM}"><w:drawing>
<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="3600000" cy="1440000"/><wp:effectExtent l="0" t="0" r="0" b="0"/>
<wp:docPr id="901" name="Diagrama 1"/><wp:cNvGraphicFramePr/>
<a:graphic><a:graphicData uri="{DGM}"><dgm:relIds r:dm="{rids['data']}" r:lo="{rids['layout']}" r:qs="{rids['quickStyle']}" r:cs="{rids['colors']}"/></a:graphicData></a:graphic>
</wp:inline></w:drawing></w:r>"""


def _ole_run(doc) -> str:
    ole_rid = _add_part(doc, "/word/embeddings/oleObject1.bin", OLE_CT, OLE_BLOB, RT + "oleObject")
    img_rid, _ = doc.part.get_or_add_image(io.BytesIO(_png_bytes()))
    return f"""<w:r xmlns:w="{W}" xmlns:r="{R}" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">
<w:object w:dxaOrig="1440" w:dyaOrig="960">
<v:shape id="_x0000_i1025" type="#_x0000_t75" style="width:72pt;height:48pt" o:ole=""><v:imagedata r:id="{img_rid}" o:title=""/></v:shape>
<o:OLEObject Type="Embed" ProgID="Package" ShapeID="_x0000_i1025" DrawAspect="Content" ObjectID="_1700000001" r:id="{ole_rid}"/>
</w:object></w:r>"""


def _anchor_picture(paragraph, width_cm: float):
    """Insere uma imagem e converte wp:inline em wp:anchor (posição fixa, texto ao redor)."""
    run = paragraph.add_run()
    run.add_picture(io.BytesIO(_png_bytes()), width=Cm(width_cm))
    inline = run._r.find(f".//{{{WP}}}inline")
    anchor = parse_xml(
        f'<wp:anchor xmlns:wp="{WP}" distT="0" distB="0" distL="114300" distR="114300" simplePos="0" '
        'relativeHeight="251659264" behindDoc="0" locked="0" layoutInCell="1" allowOverlap="1">'
        '<wp:simplePos x="0" y="0"/>'
        '<wp:positionH relativeFrom="column"><wp:posOffset>1800000</wp:posOffset></wp:positionH>'
        '<wp:positionV relativeFrom="paragraph"><wp:posOffset>90000</wp:posOffset></wp:positionV>'
        "</wp:anchor>"
    )
    anchor.append(deepcopy(inline.find(qn("wp:extent"))))
    anchor.append(parse_xml(f'<wp:effectExtent xmlns:wp="{WP}" l="0" t="0" r="0" b="0"/>'))
    anchor.append(parse_xml(f'<wp:wrapSquare xmlns:wp="{WP}" wrapText="bothSides"/>'))
    for tag in ("wp:docPr", "wp:cNvGraphicFramePr", "a:graphic"):
        anchor.append(deepcopy(inline.find(qn(tag))))
    inline.getparent().replace(inline, anchor)


def build_objects_tcc() -> bytes:
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.59), Cm(27.94)
    sec.top_margin = sec.left_margin = sec.bottom_margin = sec.right_margin = Cm(2.5)

    doc.add_heading("1 INTRODUÇÃO", 1)
    doc.add_paragraph(LOREM)
    p = doc.add_paragraph("Diagrama do processo criativo:")
    doc.add_paragraph()._p.append(parse_xml(_smartart_run(doc)))
    doc.add_paragraph("Figura 1 – Processo criativo (SmartArt)")
    p = doc.add_paragraph("Planilha de custos incorporada: ")
    p._p.append(parse_xml(_ole_run(doc)))
    p = doc.add_paragraph(LOREM + " Texto que contorna a imagem ancorada. " + LOREM)
    _anchor_picture(p, 3)
    doc.add_heading("REFERÊNCIAS", 1)
    doc.add_paragraph("BARTHES, Roland. Sistema da moda. São Paulo: WMF Martins Fontes, 2009.")
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
