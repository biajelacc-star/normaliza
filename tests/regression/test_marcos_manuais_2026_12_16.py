"""Marcos estruturais digitados na mão, sem estilo de título.

Trabalho real de testadora raramente usa Título 1: RESUMO, SUMÁRIO,
1 INTRODUÇÃO e REFERÊNCIAS vêm em negrito e caixa alta. Antes desta
correção, resumo, entradas do sumário e referências caíam como corpo de
texto e recebiam ocorrência de parágrafo comum, enquanto REF-001 e
SUM-001 nem avaliavam. Documento manual correto ganhava erro e atenções
falsos; documento manual com referências fora de ordem passava batido.
"""
import io

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from conftest import simulated_verified_profile
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from rules_engine.engine import diagnose

LOREM = (
    "A pesquisa observa práticas de vestir em Belo Horizonte e relaciona memória, "
    "trabalho e circulação de roupas usadas, com atenção às fontes orais, aos objetos "
    "guardados pelas famílias e aos modos de apresentar essas histórias no espaço público. "
)
REFS_OK = [
    "COSTA, Ana. Roupas e memória. Belo Horizonte: Editora Exemplo, 2021.",
    "SILVA, Maria. Objetos do vestir. São Paulo: Editora Exemplo, 2020.",
]


def _manual_title(doc, text, center=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p


def _body(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.first_line_indent = Cm(1.25)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p


def _doc_manual(refs, ref_align=WD_ALIGN_PARAGRAPH.LEFT, ref_spacing=1.0,
                toc_entries=("1 INTRODUÇÃO ........ 5",
                             "2 CONSIDERAÇÕES FINAIS ........ 9",
                             "REFERÊNCIAS ........ 10")):
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.top_margin, sec.left_margin = Cm(3), Cm(3)
    sec.bottom_margin, sec.right_margin = Cm(2), Cm(2)
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for kind in ("begin", None, "separate", "end"):
        r = OxmlElement("w:r")
        rpr = OxmlElement("w:rPr")
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), "20")
        rpr.append(sz)
        r.append(rpr)
        if kind:
            f = OxmlElement("w:fldChar")
            f.set(qn("w:fldCharType"), kind)
            r.append(f)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = " PAGE "
            r.append(it)
        hp._p.append(r)

    _manual_title(doc, "RESUMO", center=True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(" ".join((LOREM.split() * 20)[:180]))
    r.font.size = Pt(12)
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run("Palavras-chave: Moda; Memória; Belo Horizonte.")
    r.font.size = Pt(12)

    _manual_title(doc, "SUMÁRIO", center=True)
    for entry in toc_entries:
        p = doc.add_paragraph(entry)
        p.paragraph_format.line_spacing = 1.5
        for r in p.runs:
            r.font.size = Pt(12)

    _manual_title(doc, "1 INTRODUÇÃO")
    _body(doc, LOREM + " Segundo Silva (2020), o objeto guarda marcas do uso.")
    _manual_title(doc, "2 CONSIDERAÇÕES FINAIS")
    _body(doc, LOREM)

    _manual_title(doc, "REFERÊNCIAS", center=True)
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = ref_align
        p.paragraph_format.line_spacing = ref_spacing
        r = p.add_run(ref)
        r.font.size = Pt(12)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _diagnose(data):
    model = analyze(DocxPackage.from_bytes(data))
    return model, diagnose(model, simulated_verified_profile())


def test_manual_correto_sem_falso_positivo():
    model, res = _diagnose(_doc_manual(REFS_OK))
    roles = [p.role for p in model.paragraphs]
    assert roles.count("reference") == 2
    assert roles.count("toc") == 3
    severities = [f["severity"] for f in res["findings"] if not f.get("unverifiable")]
    assert "error" not in severities
    assert "attention" not in severities
    assert not [f for f in res["findings"] if f["rule_id"] in ("UFMG-REF-001", "UFMG-EST-001")]


def test_manual_com_erros_aponta_referencias_e_sumario():
    data = _doc_manual(
        list(reversed(REFS_OK)),
        ref_align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        ref_spacing=1.5,
        toc_entries=("1 INTRODUÇÃO ........ 5", "2 RESULTADOS ........ 8",
                     "REFERÊNCIAS ........ 10"),
    )
    _, res = _diagnose(data)
    ref = [f for f in res["findings"] if f["rule_id"] == "UFMG-REF-001"]
    assert len(ref) == 2  # fora de ordem; justificado e entrelinha 1,5
    toc = [f for f in res["findings"] if f["rule_id"] == "UFMG-SUM-001"
           and "sem título igual" in f["detected_value"]]
    assert len(toc) == 1


def test_entrada_de_sumario_nao_vira_marco():
    # "REFERÊNCIAS ........ 10" no sumário não pode abrir o pós-textual
    # antes da introdução; a lista de verdade continua sendo referência.
    model, _ = _diagnose(_doc_manual(REFS_OK))
    intro = next(p for p in model.paragraphs if p.text.strip() == "1 INTRODUÇÃO")
    assert intro.region == "textual"
    refs = [p for p in model.paragraphs if p.role == "reference"]
    assert all(p.index > intro.index for p in refs)
    assert model.landmarks["introducao"] == intro.index
    assert model.landmarks["referencias"] is not None
