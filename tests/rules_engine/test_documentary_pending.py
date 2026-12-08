"""Pendências documentais (EST-001, TIT-001, EST-002): registradas, sem
mudança de classificação, e leitura automatizada nunca tratada como conferência."""
from copy import deepcopy

import pytest

from rules_engine.loader import RuleConfigError, load_profile, validate_rule


def _rules():
    return {r["id"]: r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"]}


def test_est001_classification_is_kept_until_authorization():
    r = _rules()["UFMG-EST-001"]
    assert (r["normative_force"], r["normative_force_confirmed"], r["validation"]["status"], r["enabled"],
            r["normative_layer"]) == ("informational", False, "source_located", False, "ufmg_guideline")
    assert any("Declarado × executado" in q for q in r["open_questions"])


def test_tit001_scope_unchanged_and_blocked_with_pending_question():
    r = _rules()["UFMG-TIT-001"]
    assert r["conditions"]["regions"] == ["textual", "posttextual"] and r["conditions"]["heading_levels"] == [1]
    assert r["enabled"] is False and r["source"]["excerpt"] is None
    assert any("sem indicativo numérico" in q for q in r["open_questions"])


def test_est002_stays_blocked_and_unconfirmed(problem):
    r = _rules()["UFMG-EST-002"]
    assert r["enabled"] is False and r["validation"]["status"] == "source_located"
    assert "não conferida" in r["description"]
    (f,) = [f for f in problem["diagnosis"]["findings"] if f["rule_id"] == "UFMG-EST-002"]  # só na simulação
    assert "ainda não conferida" in f["explanation"] and "Nada disso está confirmado" in f["explanation"]


def test_automated_reading_is_never_presented_as_confirmed():
    for rid, r in _rules().items():
        texts = [r["description"], *(r.get("open_questions") or [])]
        texts += [r["source"][k]["note"] or "" for k in ("page_printed", "page_pdf")]
        for t in texts:
            if "leitura automatizada" in t.lower():
                assert "não conferid" in t.lower(), (rid, t)


def test_open_questions_must_be_a_list_of_texts():
    rule = deepcopy(_rules()["UFMG-TIT-001"])
    rule["open_questions"] = "texto solto"
    with pytest.raises(RuleConfigError, match="open_questions"):
        validate_rule(rule)
