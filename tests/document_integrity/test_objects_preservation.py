"""DOCX-001: SmartArt, objeto OLE incorporado e imagem ancorada sobrevivem às
correções sem nenhuma alteração, e qualquer adulteração neles é detectada."""
import io
import zipfile

import pytest
from lxml import etree

from conftest import analyze_simulated
from correction_engine.apply import apply_corrections
from correction_engine.integrity import verify
from document_processor.ooxml import parse_xml, serialize_xml
from export_engine.render import libreoffice_available
from objects_builder import DGM, WP, build_objects_tcc

O_NS = "urn:schemas-microsoft-com:office:office"
V_NS = "urn:schemas-microsoft-com:vml"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
OBJECT_PARTS = ["word/diagrams/data1.xml", "word/diagrams/layout1.xml", "word/diagrams/quickStyle1.xml",
                "word/diagrams/colors1.xml", "word/embeddings/oleObject1.bin"]


@pytest.fixture(scope="module")
def original():
    return build_objects_tcc()


@pytest.fixture(scope="module")
def corrected(original):
    res = analyze_simulated("objetos.docx", original)
    ids = [f["id"] for f in res["diagnosis"]["findings"] if f["fix"]]
    assert len(ids) >= 8  # página, margens, corpo, títulos, referências
    return apply_corrections(original, res["diagnosis"], ids)


def _zip(data):
    return zipfile.ZipFile(io.BytesIO(data))


def _doc(data):
    return parse_xml(_zip(data).read("word/document.xml"))


def _c14n_all(root, tag):
    return [etree.tostring(e, method="c14n") for e in root.iter(tag)]


def test_integrity_ok_and_only_document_xml_changed(original, corrected):
    assert corrected["integrity"]["ok"], [c for c in corrected["integrity"]["checks"] if not c["ok"]]
    zo, zr = _zip(original), _zip(corrected["revised_bytes"])
    assert [n for n in zo.namelist() if zo.read(n) != zr.read(n)] == ["word/document.xml"]
    for part in OBJECT_PARTS:
        assert zo.read(part) == zr.read(part)


@pytest.mark.parametrize("tag", [
    f"{{{DGM}}}relIds",            # SmartArt e suas quatro relações
    f"{{{W_NS}}}object",           # objeto OLE
    f"{{{O_NS}}}OLEObject",
    f"{{{V_NS}}}imagedata",        # pré-visualização do OLE
    f"{{{WP}}}anchor",             # imagem ancorada: posição, quebra, empilhamento
])
def test_object_xml_identical_after_correction(original, corrected, tag):
    a, b = _c14n_all(_doc(original), tag), _c14n_all(_doc(corrected["revised_bytes"]), tag)
    assert a and a == b


def test_body_text_around_anchor_was_corrected(corrected):
    # o parágrafo que contém a âncora recebeu correção de formatação, e a âncora não mudou
    changed = {t["paragraph"] for c in corrected["changelog"] for t in c["targets"] if "paragraph" in t}
    root = _doc(corrected["revised_bytes"])
    paras = list(root.find(f"{{{W_NS}}}body").iter(f"{{{W_NS}}}p"))
    anchor_para = next(i for i, p in enumerate(paras) if p.find(f".//{{{WP}}}anchor") is not None)
    assert anchor_para in changed


# --------------------------------------------------------------- adulterações
def _tamper_document(data, mutate):
    z = _zip(data)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as out:
        for n in z.namelist():
            blob = z.read(n)
            if n == "word/document.xml":
                root = parse_xml(blob)
                mutate(root)
                blob = serialize_xml(root)
            out.writestr(n, blob)
    return buf.getvalue()


def _set_attr(tag, attr, value):
    def mutate(root):
        next(root.iter(tag)).set(attr, value)
    return mutate


def _move_anchor(root):
    next(root.iter(f"{{{WP}}}posOffset")).text = "999999"


def _remove(tag):
    def mutate(root):
        el = next(root.iter(tag))
        el.getparent().remove(el)
    return mutate


@pytest.mark.parametrize("name,mutate", [
    ("âncora movida", _move_anchor),
    ("imagem passou para trás do texto", _set_attr(f"{{{WP}}}anchor", "behindDoc", "1")),
    ("quebra de texto removida", _remove(f"{{{WP}}}wrapSquare")),
    ("objeto OLE removido", _remove(f"{{{O_NS}}}OLEObject")),
    ("OLE trocado de modo de exibição", _set_attr(f"{{{O_NS}}}OLEObject", "DrawAspect", "Icon")),
    ("SmartArt religado a outra parte", _set_attr(f"{{{DGM}}}relIds", f"{{{R_NS}}}dm", "rId999")),
])
def test_tampering_with_objects_is_detected(original, name, mutate):
    tampered = _tamper_document(original, mutate)
    report = verify(original, tampered, {"word/document.xml"}, {"paragraphs": set(range(50)), "sections": {1}})
    assert not report["ok"], name


def test_tampering_with_embedded_part_is_detected(original):
    z = _zip(original)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as out:
        for n in z.namelist():
            blob = z.read(n)
            if n == "word/embeddings/oleObject1.bin":
                blob = blob[:-1] + b"X"
            out.writestr(n, blob)
    report = verify(original, buf.getvalue(), {"word/document.xml"}, {})
    failed = [c["name"] for c in report["checks"] if not c["ok"]]
    assert any("byte a byte" in n for n in failed)


@pytest.mark.skipif(not libreoffice_available(), reason="LibreOffice ausente")
def test_pdf_check_keeps_ole_preview_and_anchored_image(original):
    from pipeline import correct_bytes

    res = analyze_simulated("objetos.docx", original)
    ids = [f["id"] for f in res["diagnosis"]["findings"] if f["fix"]]
    out = correct_bytes(original, res["diagnosis"], ids, render=True)
    images = next(c for c in out["render"]["checks"] if "imagens" in c["name"])
    assert images["ok"] and images["detail"] == "2 → 2"
