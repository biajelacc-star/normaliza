"""REGRA-002: o carregador recusa combinações incoerentes entre `enabled` e a validação."""
from copy import deepcopy

import pytest

from rules_engine.loader import RuleConfigError, load_profile, validate_rule


def _base_rule():
    return deepcopy(next(r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"] if r["id"] == "UFMG-PAG-002"))


def test_enabled_source_located_rule_is_refused():
    rule = _base_rule()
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


def test_human_verified_requires_location_date_and_method():
    for field in ("location", "last_verified_at", "method"):
        rule = _base_rule()
        rule["validation"].update(status="human_verified", last_verified_at="2026-12-09", method="Conferido por Bianca no PDF, p. 8")
        rule["enabled"] = True
        if field == "location":
            rule["source"]["location"] = None
        else:
            rule["validation"][field] = None
        with pytest.raises(RuleConfigError, match="human_verified sem"):
            validate_rule(rule)


def test_complete_human_verification_is_accepted():
    rule = _base_rule()
    rule["validation"].update(status="human_verified", last_verified_at="2026-12-09", method="Conferido por Bianca no PDF, p. 8")
    rule["enabled"] = True
    validate_rule(rule)


def test_auxiliary_check_cannot_carry_a_norm():
    rule = _base_rule()  # regra UFMG com norma ABNT
    rule["validation"]["status"] = "auxiliary_check"
    with pytest.raises(RuleConfigError, match="auxiliary_check"):
        validate_rule(rule)


def test_source_located_requires_location():
    rule = _base_rule()
    rule["source"]["location"] = None
    with pytest.raises(RuleConfigError, match="localização"):
        validate_rule(rule)


def test_shipped_profile_has_no_active_normative_rule():
    active = [r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"] if r["enabled"]]
    assert all(r["validation"]["status"] == "auxiliary_check" for r in active)
    assert all(r["source"]["institution"] == "NORMALIZA" and not r["source"]["norm"] for r in active)
