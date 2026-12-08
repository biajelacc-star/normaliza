"""Uma correção numa área não pode alterar outra."""
import json

import pytest

from correction_engine.apply import apply_corrections
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from rules_engine.loader import RuleConfigError, load_profile, validate_rule


def _ids(result, rule_prefix):
    return [f["id"] for f in result["diagnosis"]["findings"] if f["fix"] and f["rule_id"].startswith(rule_prefix)]


def _props(data):
    m = analyze(DocxPackage.from_bytes(data))
    return {p.index: (p.props, [(r.size_pt, r.font, r.bold, r.caps) for r in p.runs]) for p in m.paragraphs}, m


def test_page_fixes_do_not_touch_paragraphs(problem, problem_bytes):
    out = apply_corrections(problem_bytes, problem["diagnosis"], _ids(problem, "UFMG-PAG"))
    before, _ = _props(problem_bytes)
    after, _ = _props(out["revised_bytes"])
    assert before == after


def test_body_fixes_do_not_touch_headings_quotes_or_captions(problem, problem_bytes):
    body_rules = ("UFMG-TIP-001", "UFMG-TIP-002", "UFMG-TIP-003", "UFMG-TIP-004")  # TIP-007 trata legendas de propósito
    ids = [f["id"] for f in problem["diagnosis"]["findings"] if f["fix"] and f["rule_id"] in body_rules]
    out = apply_corrections(problem_bytes, problem["diagnosis"], ids)
    before, m = _props(problem_bytes)
    after, _ = _props(out["revised_bytes"])
    for p in m.paragraphs:
        if p.role in ("heading", "long_quote", "caption", "source_note", "table_cell", "pretextual", "reference"):
            assert before[p.index] == after[p.index], (p.role, p.text)


def test_heading_fix_keeps_text_and_uses_caps_property(problem, problem_bytes):
    out = apply_corrections(problem_bytes, problem["diagnosis"], _ids(problem, "UFMG-TIT"))
    _, m = _props(out["revised_bytes"])
    intro = next(p for p in m.paragraphs if p.text == "1 Introdução")
    before = next(p for p in _props(problem_bytes)[1].paragraphs if p.text == "1 Introdução")
    assert all(r.caps and r.bold for r in intro.runs)
    # o tamanho não é exigido (não confirmado na conferência), então não muda
    assert [r.size_pt for r in intro.runs] == [r.size_pt for r in before.runs]


def test_profile_rules_are_valid_and_pending_rules_disabled():
    profile = load_profile("UFMG_TCC_GRADUACAO")
    for rule in profile["rules"]:
        if rule["validation"]["status"] == "pending_source_verification":
            assert rule["enabled"] is False


def test_enabling_unverified_rule_is_refused():
    profile = load_profile("UFMG_TCC_GRADUACAO")
    rule = json.loads(json.dumps(next(r for r in profile["rules"] if r["id"] == "UFMG-TIT-004")))
    rule["enabled"] = True
    with pytest.raises(RuleConfigError):
        validate_rule(rule)


def test_diagnosis_is_deterministic(problem_bytes):
    from conftest import analyze_simulated

    a = analyze_simulated("a.docx", problem_bytes)["diagnosis"]["findings"]
    b = analyze_simulated("a.docx", problem_bytes)["diagnosis"]["findings"]
    assert a == b
