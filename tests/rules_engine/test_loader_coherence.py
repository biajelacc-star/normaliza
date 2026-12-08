"""REGRA-002: o carregador recusa combinações incoerentes entre `enabled` e a validação."""
from copy import deepcopy

import pytest

from conftest import test_pages

from rules_engine.loader import RuleConfigError, load_profile, validate_rule


def _source_located_rule():
    rule = deepcopy(next(r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"] if r["id"] == "UFMG-NUM-001"))
    assert rule["validation"]["status"] == "source_located"
    return rule


def _base_rule():
    return deepcopy(next(r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"] if r["id"] == "UFMG-PAG-002"))


def test_enabled_source_located_rule_is_refused():
    rule = _source_located_rule()
    assert rule["validation"]["status"] == "source_located"
    rule["enabled"] = True
    with pytest.raises(RuleConfigError, match="só"):
        validate_rule(rule)


def test_enabled_pending_rule_is_refused():
    rule = _base_rule()
    rule["validation"]["status"] = "pending_source_verification"
    rule["enabled"] = True
    with pytest.raises(RuleConfigError):
        validate_rule(rule)


def test_human_verified_requires_section_date_and_method():
    for field in ("section", "last_verified_at", "method"):
        rule = _base_rule()
        rule["validation"].update(status="human_verified", last_verified_at="2026-12-09", method="Conferido por Bianca no PDF, p. 8")
        rule["enabled"] = True
        if field == "section":
            rule["source"]["section"] = None
        else:
            rule["validation"][field] = None
        with pytest.raises(RuleConfigError, match="human_verified sem"):
            validate_rule(rule)


def _complete(rule):
    rule["validation"].update(status="human_verified", last_verified_at="2026-12-08", method="Conferido por Bianca no PDF, p. 8", verified_by="Bianca")
    rule["source"].update(excerpt="(trecho literal colado do PDF)", excerpt_verified=True, section="2.2", **test_pages())
    rule["normative_force_confirmed"] = True
    rule["enabled"] = True
    return rule


def test_complete_human_verification_is_accepted():
    validate_rule(_complete(_base_rule()))


@pytest.mark.parametrize("gap", ["excerpt", "excerpt_verified", "page", "force", "verified_by"])
def test_enabling_requires_complete_verification_record(gap):
    rule = _complete(_base_rule())
    if gap == "excerpt":
        rule["source"]["excerpt"] = "  "
    elif gap == "excerpt_verified":
        rule["source"]["excerpt_verified"] = False
    elif gap == "page":
        rule["source"]["page_pdf"] = {"status": "pending", "value": None, "note": None}
    elif gap == "force":
        rule["normative_force_confirmed"] = False
    else:
        rule["validation"]["verified_by"] = None
    with pytest.raises(RuleConfigError, match="não pode ser ativada sem"):
        validate_rule(rule)


def test_engine_refuses_incomplete_record_even_in_memory(problem_bytes):
    from document_analyzer.structure import analyze
    from document_processor.ooxml import DocxPackage
    from rules_engine.engine import diagnose

    profile = deepcopy(load_profile("UFMG_TCC_GRADUACAO"))
    for rule in profile["rules"]:
        if rule["validation"]["status"] == "human_verified":
            rule["enabled"] = True  # sem trecho literal nem classificação confirmada
    res = diagnose(analyze(DocxPackage.from_bytes(problem_bytes)), profile)
    normative = [f for f in res["findings"] if f["validation_status"] == "human_verified"]
    assert normative == []
    reasons = {r["rule_id"]: r.get("reason", "") for r in res["rule_results"]}
    assert "registro está incompleto" in reasons["UFMG-TIP-002"]


def test_auxiliary_check_cannot_carry_a_norm():
    rule = _base_rule()  # regra UFMG com norma ABNT
    rule["validation"]["status"] = "auxiliary_check"
    with pytest.raises(RuleConfigError, match="auxiliary_check"):
        validate_rule(rule)


def test_source_located_requires_location():
    rule = _source_located_rule()
    rule["source"].update(section=None, locator=None,
                          page_printed={"status": "pending", "value": None, "note": None},
                          page_pdf={"status": "pending", "value": None, "note": None})
    with pytest.raises(RuleConfigError, match="localização"):
        validate_rule(rule)


def test_shipped_profile_has_no_active_normative_rule():
    active = [r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"] if r["enabled"]]
    assert all(r["validation"]["status"] == "auxiliary_check" for r in active)
    assert all(r["source"]["institution"] == "NORMALIZA" and r["normative_layer"] == "normaliza_technical"
               and r["abnt_basis"]["status"] == "not_applicable" and not r["abnt_basis"]["norm"] for r in active)
