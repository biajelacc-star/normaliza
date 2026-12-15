"""RULES-003: obrigação, recomendação, condição e informação; alternativas válidas."""
from copy import deepcopy

import pytest

from conftest import analyze_simulated, findings
from correction_engine.apply import CorrectionRejected, apply_corrections
from rules_engine.loader import RuleConfigError, load_profile, validate_rule


def _rule(rid):
    return deepcopy(next(r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"] if r["id"] == rid))


def test_every_rule_declares_normative_force():
    forces = {r["id"]: r["normative_force"] for r in load_profile("UFMG_TCC_GRADUACAO")["rules"]}
    assert forces["UFMG-TIP-001"] == "recommended"  # "sugere-se"
    assert forces["UFMG-EST-002"] == "conditional"  # ficha depende do curso
    assert forces["UFMG-PAG-002"] == "required"


@pytest.mark.parametrize("force", ["recommended", "informational"])
def test_recommendation_cannot_be_error_or_safe_fix(force):
    rule = _rule("UFMG-TIP-001")
    rule["normative_force"] = force
    rule["severity"] = "error"
    with pytest.raises(RuleConfigError):
        validate_rule(rule)
    rule["severity"] = "attention"
    rule["automation"] = "safe"
    with pytest.raises(RuleConfigError):
        validate_rule(rule)


def test_conditional_requirement_cannot_be_error():
    rule = _rule("UFMG-EST-002")
    rule["severity"] = "error"
    with pytest.raises(RuleConfigError, match="conditional"):
        validate_rule(rule)


def test_unknown_force_refused():
    rule = _rule("UFMG-PAG-002")
    rule["normative_force"] = "obrigatorio"
    with pytest.raises(RuleConfigError):
        validate_rule(rule)


# ----------------------------------------- separação de parágrafos: duas formas válidas
def _sep(problem):
    (f,) = findings(problem, "UFMG-TIP-005")
    return f


def test_paragraph_separation_offers_both_valid_forms(problem):
    f = _sep(problem)
    assert f["fix"] is None
    assert [o["id"] for o in f["fix_options"]] == ["espaco", "recuo_primeira_linha", "recuo_paragrafo"]
    # a fonte não diz "primeira linha": nenhuma opção é imposta como a única certa
    assert f["normative_force"] == "required"


def test_choice_is_mandatory(problem, problem_bytes):
    with pytest.raises(CorrectionRejected, match="escolha"):
        apply_corrections(problem_bytes, problem["diagnosis"], [_sep(problem)["id"]])
    with pytest.raises(CorrectionRejected):
        apply_corrections(problem_bytes, problem["diagnosis"], [_sep(problem)["id"]], {_sep(problem)["id"]: "outra"})


@pytest.mark.parametrize("choice", ["espaco", "recuo_primeira_linha", "recuo_paragrafo"])
def test_each_option_resolves_the_finding(problem, problem_bytes, choice):
    fid = _sep(problem)["id"]
    out = apply_corrections(problem_bytes, problem["diagnosis"], [fid], {fid: choice})
    assert out["integrity"]["ok"]
    (entry,) = out["changelog"]
    assert entry["choice"] == choice
    again = analyze_simulated("r.docx", out["revised_bytes"])
    assert findings(again, "UFMG-TIP-005") == []


# ---------------------------------------------------------------- PROFILE-001
def test_scope_notice_and_labels(problem):
    kinds = [n["kind"] for n in problem["diagnosis"]["notices"]]
    assert "scope" in kinds
    f = findings(problem, "UFMG-PAG-002")[0]
    assert "não substituem regras do curso" in f["scope_label"]
    assert f["normative_force_label"] == "obrigatória"


def test_real_profile_warns_that_unverified_rules_are_not_conformity(problem_bytes):
    from pipeline import analyze_bytes

    res = analyze_bytes("t.docx", problem_bytes)
    texts = " ".join(n["text"] for n in res["diagnosis"]["notices"])
    assert "conferência, decisão ou implementação pendente" in texts and "não significa conformidade" in texts
