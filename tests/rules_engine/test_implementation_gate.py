"""Regra sem verificação implementada no motor nunca executa nem pode ser ligada.

Distingue regra cadastrada, carregada, implementada, executável e executada,
e confirma que o carregador e o motor usam o mesmo critério para isso."""
from copy import deepcopy

import pytest

import rules_engine.checks as checks_mod
import rules_engine.verification as verification
from conftest import simulated_verified_profile, test_pages
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from rules_engine.engine import diagnose
from rules_engine.inventory import registered_rule_ids, rule_stages
from rules_engine.loader import RuleConfigError, load_profile, validate_rule

PROFILE = "UFMG_TCC_GRADUACAO"
# Cópia independente: regras cujas verificações ainda não existem no motor.
NOT_IMPLEMENTED = {"UFMG-TIT-004"}


def _rules():
    return {r["id"]: r for r in load_profile(PROFILE)["rules"]}


def _complete(rule):
    rule = deepcopy(rule)
    rule["validation"].update(status="human_verified", verified_by="Bianca", last_verified_at="2026-12-08",
                              method="Conferido no PDF oficial (teste)")
    rule["source"].update(institution="UFMG", document="Diretrizes (teste)", edition="1", year=2000,
                          excerpt="(trecho literal de teste)",
                          excerpt_verified=True, section="2.2", **test_pages())
    rule["normative_layer"] = "ufmg_guideline"
    rule["normative_force_confirmed"] = True
    rule["enabled"] = True
    return rule


def _only(rule):
    profile = deepcopy(load_profile(PROFILE))
    profile["rules"] = [dict(r, enabled=False) for r in profile["rules"] if r["id"] != rule["id"]] + [rule]
    return profile


@pytest.fixture(scope="module")
def model(problem_bytes):
    return analyze(DocxPackage.from_bytes(problem_bytes))


# ------------------------------------------------------ o que está implementado
def test_exactly_the_known_rules_lack_an_implementation():
    missing = {rid for rid, r in _rules().items() if r["check"] not in checks_mod.CHECKS}
    assert missing == NOT_IMPLEMENTED


def test_unimplemented_rules_say_so_in_their_engine_behavior():
    """A ficha da regra não pode prometer o que o motor não faz."""
    for rid, r in _rules().items():
        says_missing = "não implementad" in r["engine_behavior"].lower() or "sem verificação implementad" in r["engine_behavior"].lower()
        assert says_missing == (rid in NOT_IMPLEMENTED), rid


# ----------------------------------------------------- bloqueio nos dois fluxos
@pytest.mark.parametrize("rid", sorted(NOT_IMPLEMENTED))
def test_loader_refuses_to_enable_unimplemented_rule_even_with_full_record(rid):
    rule = _complete(_rules()[rid])
    assert verification.execution_gaps(rule) == [verification.implementation_gap(rule)]
    with pytest.raises(RuleConfigError, match="verificação implementada no motor"):
        validate_rule(rule)


@pytest.mark.parametrize("rid", sorted(NOT_IMPLEMENTED))
def test_engine_blocks_unimplemented_rule_from_in_memory_profile(model, rid):
    res = diagnose(model, _only(_complete(_rules()[rid])))
    result = next(r for r in res["rule_results"] if r["rule_id"] == rid)
    assert result["status"] == "disabled" and result["implemented"] is False
    assert "não implementada" in result["reason"]
    assert not [f for f in res["findings"] if f["rule_id"] == rid]
    assert res["summary"]["rules_not_implemented"] == len(NOT_IMPLEMENTED)


def test_unimplemented_rule_stays_loadable_while_disabled():
    """Cadastrar e carregar continua possível: só ligar e executar é bloqueado."""
    for rid in NOT_IMPLEMENTED:
        validate_rule(_rules()[rid])


def test_removing_a_check_from_the_engine_blocks_its_rule_in_both_flows(model, monkeypatch):
    """O critério é dinâmico: some a verificação, some a execução (carregador e motor)."""
    rule = _complete(_rules()["UFMG-PAG-002"])
    profile = _only(rule)  # montado antes: recarregar o perfil sem a verificação já seria recusado
    assert any(f["rule_id"] == "UFMG-PAG-002" for f in diagnose(model, profile)["findings"])  # controle
    monkeypatch.delitem(checks_mod.CHECKS, "page.margin")
    with pytest.raises(RuleConfigError, match="verificação implementada"):
        validate_rule(rule)
    assert not any(f["rule_id"] == "UFMG-PAG-002" for f in diagnose(model, profile)["findings"])


def test_invented_check_name_is_blocked(model):
    rule = _complete(_rules()["UFMG-PAG-002"])
    rule["check"] = "page.margin_v2_inexistente"
    with pytest.raises(RuleConfigError):
        validate_rule(rule)
    assert not [f for f in diagnose(model, _only(rule))["findings"] if f["rule_id"] == "UFMG-PAG-002"]


def test_auxiliary_check_also_needs_an_implementation():
    rule = deepcopy(_rules()["UFMG-PAG-007"])
    rule["check"] = "inexistente"
    with pytest.raises(RuleConfigError, match="verificação implementada"):
        validate_rule(rule)


# --------------------------------------------- cadastrada → carregada → executada
def test_registered_equals_loaded():
    assert registered_rule_ids(PROFILE) == [r["id"] for r in load_profile(PROFILE)["rules"]]


def test_stages_are_nested_in_the_real_profile(model):
    profile = load_profile(PROFILE)
    stages = rule_stages(profile, diagnose(model, profile))
    for s in stages:
        assert s["loaded"]
        assert not s["executed"] or s["executable"], s
        assert not s["executable"] or s["implemented"], s
    # 25 ativas executam: 24 normativas conferidas e a técnica PAG-007
    assert {s["rule_id"] for s in stages if s["executed"]} == {
        "UFMG-PAG-001", "UFMG-PAG-002", "UFMG-PAG-003", "UFMG-PAG-004", "UFMG-PAG-005", "UFMG-PAG-006",
        "UFMG-PAG-007", "UFMG-TIP-001", "UFMG-TIP-002", "UFMG-TIP-003", "UFMG-TIP-004", "UFMG-TIP-005",
        "UFMG-TIP-006", "UFMG-TIP-007", "UFMG-TIT-001", "UFMG-TIT-002", "UFMG-TIT-003", "UFMG-CIT-001", "UFMG-CIT-002", "UFMG-CIT-003",
        "UFMG-NUM-001", "UFMG-NUM-002", "UFMG-EST-001", "UFMG-SUM-001", "UFMG-RES-001", "UFMG-REF-001"}
    assert {s["rule_id"] for s in stages if not s["implemented"]} == NOT_IMPLEMENTED


def test_with_simulated_verification_only_implemented_rules_execute(model):
    """Mesmo com conferência simulada para tudo, as não implementadas não rodam."""
    profile = simulated_verified_profile()
    stages = rule_stages(profile, diagnose(model, profile))
    executed = {s["rule_id"] for s in stages if s["executed"]}
    assert not executed & NOT_IMPLEMENTED
    assert executed == {s["rule_id"] for s in stages if s["executable"]}
