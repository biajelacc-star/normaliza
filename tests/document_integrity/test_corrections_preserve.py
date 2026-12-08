import copy
import io
import zipfile

import pytest
from docx import Document

from correction_engine.apply import CorrectionRejected, apply_corrections
from correction_engine.integrity import verify
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from pipeline import analyze_bytes


def _fixable(result, automation=None):
    return [f["id"] for f in result["diagnosis"]["findings"] if f["fix"] and (automation is None or f["automation"] == automation)]


@pytest.fixture(scope="module")
def revised(problem, problem_bytes):
    original_copy = bytes(problem_bytes)
    out = apply_corrections(problem_bytes, problem["diagnosis"], _fixable(problem))
    assert problem_bytes == original_copy  # original intacto em memória
    return out


def test_integrity_report_all_green(revised):
    assert revised["integrity"]["ok"], revised["integrity"]


def test_only_document_and_footnotes_change(problem_bytes, revised):
    zo, zr = zipfile.ZipFile(io.BytesIO(problem_bytes)), zipfile.ZipFile(io.BytesIO(revised["revised_bytes"]))
    changed = [n for n in zo.namelist() if zo.read(n) != zr.read(n)]
    assert changed == ["word/document.xml", "word/footnotes.xml"]


def test_text_images_tables_notes_links_preserved(problem_bytes, revised):
    a, b = Document(io.BytesIO(problem_bytes)), Document(io.BytesIO(revised["revised_bytes"]))
    assert [p.text for p in a.paragraphs] == [p.text for p in b.paragraphs]
    assert len(a.tables) == len(b.tables) == 2
    assert len(a.inline_shapes) == len(b.inline_shapes) == 1
    assert len(a.sections) == len(b.sections) == 3
    mb = analyze(DocxPackage.from_bytes(revised["revised_bytes"]))
    assert mb.inventory["footnotes"] == 1 and mb.inventory["hyperlinks"] == 1


def test_landscape_section_untouched(revised):
    m = analyze(DocxPackage.from_bytes(revised["revised_bytes"]))
    land = m.sections[1]
    assert land.orientation == "landscape" and land.margins_cm["top"] == 2.0 and land.width_cm == 29.7


def test_corrected_document_rediagnoses_clean_for_fixed_rules(problem, revised):
    fixed_rules = {f["rule_id"] for f in problem["diagnosis"]["findings"] if f["fix"]}
    again = analyze_bytes("rev.docx", revised["revised_bytes"])
    remaining = {f["rule_id"] for f in again["diagnosis"]["findings"] if f["fix"]}
    assert not (fixed_rules & remaining)


def test_changelog_has_one_entry_per_authorized_finding(problem, revised):
    assert [c["finding_id"] for c in revised["changelog"]] == sorted(_fixable(problem))
    assert all(c["source"] for c in revised["changelog"])


def test_only_authorized_findings_applied(problem, problem_bytes):
    margin_top = next(f["id"] for f in problem["diagnosis"]["findings"] if f["rule_id"] == "UFMG-PAG-002")
    out = apply_corrections(problem_bytes, problem["diagnosis"], [margin_top])
    m = analyze(DocxPackage.from_bytes(out["revised_bytes"]))
    assert m.sections[0].margins_cm["top"] == 3.0
    assert abs(m.sections[0].margins_cm["left"] - 2.5) < 0.01  # não autorizado, não alterado
    assert m.sections[0].width_cm == 21.59


def test_rejects_empty_unknown_and_manual_only(problem, problem_bytes):
    with pytest.raises(CorrectionRejected):
        apply_corrections(problem_bytes, problem["diagnosis"], [])
    with pytest.raises(CorrectionRejected):
        apply_corrections(problem_bytes, problem["diagnosis"], ["finding_9999"])
    manual = next(f["id"] for f in problem["diagnosis"]["findings"] if not f["fix"])
    with pytest.raises(CorrectionRejected):
        apply_corrections(problem_bytes, problem["diagnosis"], [manual])


def test_rejects_diagnosis_from_other_file(problem, conform_bytes):
    diag = copy.deepcopy(problem["diagnosis"])
    with pytest.raises(CorrectionRejected):
        apply_corrections(conform_bytes, diag, _fixable(problem)[:1])


def test_integrity_detects_text_change(problem_bytes):
    tampered = problem_bytes.replace(b"x", b"x")  # sanidade: igual
    assert verify(problem_bytes, tampered, set())["ok"]
    z = zipfile.ZipFile(io.BytesIO(problem_bytes))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as out:
        for n in z.namelist():
            data = z.read(n)
            if n == "word/document.xml":
                data = data.replace("Introdução".encode(), "Introducao".encode())
            out.writestr(n, data)
    report = verify(problem_bytes, buf.getvalue(), {"word/document.xml"})
    assert not report["ok"]
    assert not next(c for c in report["checks"] if c["name"].startswith("Texto idêntico"))["ok"]
