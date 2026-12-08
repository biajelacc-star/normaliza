"""Segurança das correções, em todos os documentos sintéticos:
o registro (changelog) e o relatório correspondem exatamente ao que mudou no
XML; imagens, tabelas, notas, hyperlinks e seções ficam intactos; a correção
é reproduzível e, portanto, reversível (desfazer = gerar sem ela)."""
import io
import zipfile

import pytest
from lxml import etree

from conftest import analyze_simulated
from correction_engine.apply import apply_corrections
from document_analyzer.structure import iter_body_paragraphs
from document_processor.ooxml import DocxPackage, w
from export_engine.report import build_markdown


def _docs():
    import builders
    import complex_builder
    import layout_builder
    import objects_builder

    return {
        "problemas": builders.build_problem_tcc(),
        "complexo": complex_builder.build_complex_tcc(),
        "objetos": objects_builder.build_objects_tcc(),
        "layout": layout_builder.build_layout_doc(number_size=12),
    }


DOCS = _docs()


def _all_fixes(name):
    data = DOCS[name]
    res = analyze_simulated(name + ".docx", data)
    fs = res["diagnosis"]["findings"]
    ids = [f["id"] for f in fs if f["fix"] or f["fix_options"]]
    choices = {f["id"]: f["fix_options"][-1]["id"] for f in fs if f["fix_options"]}
    return data, res, ids, choices


@pytest.fixture(scope="module", params=sorted(DOCS))
def case(request):
    data, res, ids, choices = _all_fixes(request.param)
    out = apply_corrections(data, res["diagnosis"], ids, choices)
    return request.param, data, res, ids, choices, out


def _paragraph_xml(data):
    body = DocxPackage.from_bytes(data).xml("word/document.xml").find(w("body"))
    return [etree.tostring(p, method="c14n") for p in iter_body_paragraphs(body)]


def _sect_xml(data):
    doc = DocxPackage.from_bytes(data).xml("word/document.xml")
    return [etree.tostring(s, method="c14n") for s in doc.iter(w("sectPr"))]


def test_changelog_matches_what_actually_changed(case):
    name, data, res, ids, choices, out = case
    before, after = _paragraph_xml(data), _paragraph_xml(out["revised_bytes"])
    assert len(before) == len(after)
    changed = {i for i, (a, b) in enumerate(zip(before, after)) if a != b}
    sec_before, sec_after = _sect_xml(data), _sect_xml(out["revised_bytes"])
    changed_sections = {i + 1 for i, (a, b) in enumerate(zip(sec_before, sec_after)) if a != b}
    declared = {t["paragraph"] for c in out["changelog"] for t in c["targets"] if "paragraph" in t}
    declared_sections = {t["section"] for c in out["changelog"] for t in c["targets"] if "section" in t}
    # parágrafos que contêm a quebra de seção mudam quando a seção muda
    sect_holders = {i for i, p in enumerate(iter_body_paragraphs(
        DocxPackage.from_bytes(data).xml("word/document.xml").find(w("body")))) if p.find(f"{w('pPr')}/{w('sectPr')}") is not None}
    assert changed - sect_holders <= declared, f"{name}: mudança sem registro {sorted(changed - sect_holders - declared)}"
    assert declared <= changed, f"{name}: registro de mudança que não aconteceu {sorted(declared - changed)}"
    assert changed_sections == declared_sections, name


def test_every_authorized_finding_is_logged_once_with_status(case):
    name, data, res, ids, choices, out = case
    assert sorted(c["finding_id"] for c in out["changelog"]) == sorted(ids)
    for c in out["changelog"]:
        assert c["status"] in ("applied", "partial", "blocked")
        assert c["choice"] == choices.get(c["finding_id"])
        if c["status"] == "blocked":
            assert not c["targets"] and c["skipped"]


def test_report_lists_exactly_the_logged_changes(case):
    name, data, res, ids, choices, out = case
    revision = {"changelog": out["changelog"], "integrity": out["integrity"], "render": None}
    md = build_markdown(res["meta"], res["structure"], res["diagnosis"], revision)
    applied = md.split("## Correções aplicadas")[1].split("## Pendências")[0]
    logged = [line for line in applied.splitlines() if line.startswith("- **finding_")]
    assert len(logged) == len(out["changelog"])
    for c in out["changelog"]:
        assert f"**{c['finding_id']}** ({c['rule_id']}" in applied
    pend = md.split("## Pendências não resolvidas")[1].split("##")[0]
    not_fixed = [f["id"] for f in res["diagnosis"]["findings"] if f["id"] not in ids]
    assert all(f"{fid} ·" in pend for fid in not_fixed)


def test_objects_notes_links_and_sections_untouched(case):
    name, data, res, ids, choices, out = case
    zo, zr = zipfile.ZipFile(io.BytesIO(data)), zipfile.ZipFile(io.BytesIO(out["revised_bytes"]))
    for n in zo.namelist():
        if n != "word/document.xml":
            assert zo.read(n) == zr.read(n), f"{name}: {n} mudou"
    do = DocxPackage.from_bytes(data).xml("word/document.xml")
    dr = DocxPackage.from_bytes(out["revised_bytes"]).xml("word/document.xml")
    for tag in ("drawing", "pict", "tbl", "tr", "tc", "hyperlink", "footnoteReference", "sectPr", "object", "br"):
        assert sum(1 for _ in do.iter(w(tag))) == sum(1 for _ in dr.iter(w(tag))), (name, tag)
    for a, b in zip(do.iter(w("pgSz")), dr.iter(w("pgSz"))):
        assert a.get(w("orient")) == b.get(w("orient")), name  # orientação nunca muda
    assert out["integrity"]["ok"]


def test_correction_is_reproducible_and_reversible(case):
    """A mesma autorização gera o mesmo DOCX; sem uma correção, o trecho dela volta ao original."""
    name, data, res, ids, choices, out = case
    again = apply_corrections(data, res["diagnosis"], ids, choices)
    assert again["revised_bytes"] == out["revised_bytes"]
    para = [c for c in out["changelog"] if any("paragraph" in t for t in c["targets"])]
    if not para:
        pytest.skip("sem correção de parágrafo neste documento")
    undo = para[0]
    rest = [i for i in ids if i != undo["finding_id"]]
    if not rest:
        pytest.skip("só uma correção")
    partial = apply_corrections(data, res["diagnosis"], rest, {k: v for k, v in choices.items() if k in rest})
    others = {t["paragraph"] for c in partial["changelog"] for t in c["targets"] if "paragraph" in t}
    only_undone = {t["paragraph"] for t in undo["targets"] if "paragraph" in t} - others
    before, after = _paragraph_xml(data), _paragraph_xml(partial["revised_bytes"])
    for i in only_undone:
        assert before[i] == after[i], f"{name}: §{i} não voltou ao original"


def test_original_bytes_never_change(case):
    name, data, *_ = case
    assert data == DOCS[name]


@pytest.mark.parametrize("name", sorted(DOCS))
def test_each_correction_alone_changes_exactly_what_it_logs(name):
    """Uma a uma (a união de várias poderia esconder um registro incompleto)."""
    data, res, ids, choices = _all_fixes(name)
    before = _paragraph_xml(data)
    sec_before = _sect_xml(data)
    for fid in ids:
        out = apply_corrections(data, res["diagnosis"], [fid], {fid: choices[fid]} if fid in choices else {})
        after = _paragraph_xml(out["revised_bytes"])
        changed = {i for i, (a, b) in enumerate(zip(before, after)) if a != b}
        changed_sections = {i + 1 for i, (a, b) in enumerate(zip(sec_before, _sect_xml(out["revised_bytes"]))) if a != b}
        (entry,) = out["changelog"]
        declared = {t["paragraph"] for t in entry["targets"] if "paragraph" in t}
        declared_sections = {t["section"] for t in entry["targets"] if "section" in t}
        if declared_sections:
            assert changed_sections == declared_sections, (name, fid)
        else:
            assert changed == declared, (name, fid, entry["rule_id"], sorted(changed ^ declared))
