"""DOCX-001 e DOCX-002: preservação de recursos avançados e detecção de adulteração."""
import io
import zipfile

import pytest
from lxml import etree

from complex_builder import build_complex_tcc
from conftest import analyze_simulated
from correction_engine.apply import apply_corrections
from correction_engine.integrity import verify
from document_processor.ooxml import NS, parse_xml, serialize_xml, w

M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"


@pytest.fixture(scope="module")
def complex_bytes():
    return build_complex_tcc()


@pytest.fixture(scope="module")
def complex_result(complex_bytes):
    res = analyze_simulated("complexo.docx", complex_bytes)
    ids = [f["id"] for f in res["diagnosis"]["findings"] if f["fix"]]
    return res, apply_corrections(complex_bytes, res["diagnosis"], ids)


def _doc(data: bytes):
    return parse_xml(zipfile.ZipFile(io.BytesIO(data)).read("word/document.xml"))


def _count(root, tag):
    return sum(1 for _ in root.iter(tag))


def test_all_fixes_pass_strict_integrity(complex_result):
    _, out = complex_result
    assert out["integrity"]["ok"], [c for c in out["integrity"]["checks"] if not c["ok"]]
    names = [c["name"] for c in out["integrity"]["checks"]]
    assert any("XML canônico" in n for n in names)
    assert any("autorizados" in n for n in names)


def test_advanced_features_preserved(complex_bytes, complex_result):
    _, out = complex_result
    a, b = _doc(complex_bytes), _doc(out["revised_bytes"])
    for tag in (
        f"{{{NS['mc']}}}AlternateContent", w("txbxContent"), f"{{{M_NS}}}oMath", w("commentRangeStart"),
        w("commentReference"), w("gridSpan"), w("vMerge"), w("bookmarkStart"), w("hyperlink"),
        w("footnoteReference"), w("drawing"), w("titlePg"), w("pPrChange"),
    ):
        assert _count(a, tag) == _count(b, tag) > 0, tag
    assert a.nsmap == b.nsmap
    assert a.get(f"{{{NS['mc']}}}Ignorable") == b.get(f"{{{NS['mc']}}}Ignorable")
    zb = zipfile.ZipFile(io.BytesIO(out["revised_bytes"]))
    assert "word/comments.xml" in zb.namelist()


def test_continuous_section_break_kept(complex_bytes, complex_result):
    _, out = complex_result
    types = [t.get(w("val")) for t in _doc(out["revised_bytes"]).iter(w("type"))]
    assert "continuous" in types


def test_tracked_formatting_paragraph_is_blocked_not_changed(complex_bytes, complex_result):
    res, out = complex_result
    skipped = [s for c in out["changelog"] for s in c["skipped"]]
    assert skipped and all("controlada" in s["reason"] for s in skipped)
    idx = skipped[0]["paragraph"]
    a = list(_doc(complex_bytes).find(w("body")).iter(w("p")))[idx]
    b = list(_doc(out["revised_bytes"]).find(w("body")).iter(w("p")))[idx]
    assert etree.tostring(a, method="c14n") == etree.tostring(b, method="c14n")


# ------------------------------------------------------------ adulterações
def _tamper(data: bytes, mutate) -> bytes:
    z = zipfile.ZipFile(io.BytesIO(data))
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


def _remove_first(tag):
    def mutate(root):
        el = next(root.iter(tag))
        el.getparent().remove(el)
    return mutate


@pytest.mark.parametrize("tag", [w("gridSpan"), w("vMerge"), w("bookmarkStart"), w("commentRangeStart"), w("titlePg"), f"{{{M_NS}}}sSup"])
def test_removing_structure_is_detected(complex_bytes, tag):
    tampered = _tamper(complex_bytes, _remove_first(tag))
    report = verify(complex_bytes, tampered, {"word/document.xml"}, {"paragraphs": set(range(100)), "sections": {1, 2}})
    assert not report["ok"]
    failed = [c["name"] for c in report["checks"] if not c["ok"]]
    assert any("XML canônico" in n or "Contagem" in n for n in failed), failed


def test_change_to_unauthorized_paragraph_is_detected(complex_bytes):
    def mutate(root):
        p = list(root.find(w("body")).iter(w("p")))[2]
        ppr = p.find(w("pPr"))
        if ppr is None:
            ppr = etree.SubElement(p, w("pPr"))
            p.insert(0, ppr)
        jc = etree.SubElement(ppr, w("jc"))
        jc.set(w("val"), "center")

    tampered = _tamper(complex_bytes, mutate)
    report = verify(complex_bytes, tampered, {"word/document.xml"}, {"paragraphs": {5}})
    failed = {c["name"]: c["detail"] for c in report["checks"] if not c["ok"]}
    assert "Só parágrafos e seções autorizados foram alterados" in failed
    assert "[2]" in failed["Só parágrafos e seções autorizados foram alterados"]


def test_change_to_unauthorized_section_is_detected(complex_bytes):
    def mutate(root):
        pgmar = next(root.iter(w("pgMar")))
        pgmar.set(w("top"), "1701")

    report = verify(complex_bytes, _tamper(complex_bytes, mutate), {"word/document.xml"}, {"sections": {2}})
    assert not report["ok"]


def test_change_to_non_whitelisted_property_is_detected(complex_bytes):
    def mutate(root):
        p = list(root.find(w("body")).iter(w("p")))[2]
        rpr = etree.SubElement(next(p.iter(w("r"))), w("rPr"))
        etree.SubElement(rpr, w("i"))  # itálico não é propriedade permitida

    report = verify(complex_bytes, _tamper(complex_bytes, mutate), {"word/document.xml"}, {"paragraphs": {2}})
    failed = [c["name"] for c in report["checks"] if not c["ok"]]
    assert any("XML canônico" in n for n in failed)
