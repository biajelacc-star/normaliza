"""Carregador e motor exigem exatamente o mesmo registro de conferência.

Cada caso parte de uma regra com registro completo (controle positivo: ela
executa e gera ocorrência) e remove um único item. Em todos os casos:
- o carregador recusa a regra ligada;
- o motor, recebendo um perfil montado em memória, não executa a regra,
  não gera ocorrência e não oferece correção.
"""
from copy import deepcopy

import pytest

from conftest import test_pages

from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from rules_engine.engine import diagnose
from rules_engine.loader import RuleConfigError, load_profile, validate_rule
from rules_engine.verification import HUMAN_RECORD, execution_gaps

TARGET = "UFMG-PAG-002"  # margem superior: o TCC de teste tem 2,5 cm, então gera ocorrência


def _complete(rule: dict) -> dict:
    rule = deepcopy(rule)
    rule["validation"].update(status="human_verified", verified_by="Bianca", last_verified_at="2026-12-08",
                              method="Conferido no PDF oficial, seção 2.2, p. 8")
    rule["source"].update(excerpt="(trecho literal de teste)", excerpt_verified=True, section="2.2", **test_pages())
    rule["normative_force_confirmed"] = True
    rule["enabled"] = True
    return rule


def _profile_with_only(rule: dict) -> dict:
    """Perfil em memória com todas as regras desligadas, menos `rule`."""
    profile = deepcopy(load_profile("UFMG_TCC_GRADUACAO"))
    profile["rules"] = [dict(r, enabled=False) for r in profile["rules"] if r["id"] != rule["id"]] + [rule]
    return profile


def _base():
    return next(r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"] if r["id"] == TARGET)


@pytest.fixture(scope="module")
def model(problem_bytes):
    return analyze(DocxPackage.from_bytes(problem_bytes))


def _run(model, rule):
    return diagnose(model, _profile_with_only(rule))


def _assert_blocked(res, expect_in_reason: str):
    assert [f for f in res["findings"] if f["rule_id"] == TARGET] == []
    assert not any(f["fix"] or f["fix_options"] for f in res["findings"])
    assert res["summary"]["auto_fixable"] == 0
    status = {r["rule_id"]: r for r in res["rule_results"]}[TARGET]
    assert status["status"] == "disabled"
    assert expect_in_reason in status["reason"]


# ------------------------------------------------------------ controle positivo
def test_complete_record_executes(model):
    rule = _complete(_base())
    validate_rule(rule)
    assert execution_gaps(rule) == []
    res = _run(model, rule)
    found = [f for f in res["findings"] if f["rule_id"] == TARGET]
    assert found and found[0]["fix"]  # sem isso os testes de bloqueio não provariam nada


# -------------------------------------------------- casos pedidos, um a um
def _drop(path: str):
    def mutate(rule):
        obj, key = (rule, path) if "." not in path else (rule[path.split(".")[0]], path.split(".")[1])
        obj[key] = None
        return rule
    return mutate


def _set(path: str, value):
    def mutate(rule):
        obj, key = rule[path.split(".")[0]], path.split(".")[1]
        obj[key] = value
        return rule
    return mutate


CASES = {
    # 1. sem data de conferência
    "sem data": (_drop("validation.last_verified_at"), "data da conferência"),
    # 2. sem método de conferência
    "sem método": (_drop("validation.method"), "método da conferência"),
    # 3. sem responsável
    "sem responsável": (_drop("validation.verified_by"), "quem conferiu"),
    # 4. sem trecho literal / sem confirmação literal
    "sem trecho": (_drop("source.excerpt"), "trecho literal da fonte"),
    "trecho em branco": (_set("source.excerpt", "   "), "trecho literal da fonte"),
    "trecho não conferido": (_set("source.excerpt_verified", False), "conferência literal do trecho"),
    # 5. classificação não confirmada
    "classificação provisória": (lambda r: {**r, "normative_force_confirmed": False}, "classificação normativa confirmada"),
    # completam o registro exigido pelo carregador
    "página impressa pendente": (_set("source.page_printed", {"status": "pending", "value": None, "note": None}),
                                 "página impressa determinada"),
    "página do PDF pendente": (_set("source.page_pdf", {"status": "pending", "value": None, "note": None}),
                               "página do PDF determinada"),
    "nenhuma página registrada": (lambda r: {**r, "source": {**r["source"],
                                   "page_printed": {"status": "unavailable", "value": None, "note": "não obtida (teste)"},
                                   "page_pdf": {"status": "unavailable", "value": None, "note": "não obtida (teste)"}}},
                                  "localização suficiente"),
    "sem seção": (_drop("source.section"), "seção"),
    "sem publicação": (_drop("source.document"), "publicação"),
    "sem edição": (_drop("source.edition"), "edição"),
    "sem ano": (_drop("source.year"), "ano (source.year)"),
    "data em branco": (_set("validation.last_verified_at", ""), "data da conferência"),
}


@pytest.mark.parametrize("case", list(CASES))
def test_loader_refuses_incomplete_record(case):
    mutate, _ = CASES[case]
    with pytest.raises(RuleConfigError):
        validate_rule(mutate(_complete(_base())))


@pytest.mark.parametrize("case", list(CASES))
def test_engine_blocks_incomplete_record_in_memory(model, case):
    """6. perfil em memória tentando executar regra incompleta."""
    mutate, reason = CASES[case]
    _assert_blocked(_run(model, mutate(_complete(_base()))), reason)


def test_every_record_field_is_covered_by_a_case():
    labels = {label for _, label, _ in HUMAN_RECORD}
    covered = {reason for _, reason in CASES.values()}
    assert all(any(c in label for c in covered) for label in labels), labels


# ------------------------------------------------------------- paridade geral
@pytest.mark.parametrize("case", list(CASES) + ["completo"])
def test_loader_and_engine_agree(model, case):
    rule = _complete(_base()) if case == "completo" else CASES[case][0](_complete(_base()))
    try:
        validate_rule(rule)
        loader_accepts = True
    except RuleConfigError:
        loader_accepts = False
    executed = any(f["rule_id"] == TARGET for f in _run(model, rule)["findings"])
    assert loader_accepts == executed


# ---------------------------------------------- outras tentativas em memória
def test_normative_rule_disguised_as_auxiliary_check_is_blocked(model):
    rule = deepcopy(_base())
    rule["validation"]["status"] = "auxiliary_check"
    rule["enabled"] = True
    _assert_blocked(_run(model, rule), "auxiliary_check com fonte normativa")


def test_source_located_rule_forced_on_in_memory_is_blocked(model):
    rule = deepcopy(_base())
    rule["validation"]["status"] = "source_located"
    rule["enabled"] = True
    _assert_blocked(_run(model, rule), "conferência humana")


def test_whole_shipped_profile_forced_on_in_memory_yields_only_complete_records(model):
    """Forçar enabled em tudo não fura a trava: só executa quem tem registro
    completo (as 16 com evidência registrada e a técnica PAG-007). As 9
    restantes, incompletas ou sem conferência, não geram ocorrência nem correção."""
    complete = {
        "UFMG-PAG-001", "UFMG-PAG-002", "UFMG-PAG-003", "UFMG-PAG-004", "UFMG-PAG-005", "UFMG-PAG-006",
        "UFMG-PAG-007", "UFMG-TIP-001", "UFMG-TIP-002", "UFMG-TIP-003", "UFMG-TIP-004", "UFMG-TIP-005",
        "UFMG-TIT-001", "UFMG-TIT-002", "UFMG-TIT-003", "UFMG-CIT-001", "UFMG-CIT-002"}
    profile = deepcopy(load_profile("UFMG_TCC_GRADUACAO"))
    for rule in profile["rules"]:
        rule["enabled"] = True
    res = diagnose(model, profile)
    assert {f["rule_id"] for f in res["findings"]} <= complete
    assert {r["rule_id"] for r in res["rule_results"] if r["status"] == "disabled"} == \
        {r["id"] for r in profile["rules"]} - complete


def test_enabled_rules_in_files_are_exactly_the_conferred_ones():
    on = [r["id"] for r in load_profile("UFMG_TCC_GRADUACAO")["rules"] if r["enabled"]]
    assert on == ["UFMG-PAG-001", "UFMG-PAG-002", "UFMG-PAG-003", "UFMG-PAG-004", "UFMG-PAG-005",
                  "UFMG-PAG-006", "UFMG-PAG-007", "UFMG-TIP-001", "UFMG-TIP-002", "UFMG-TIP-003",
                  "UFMG-TIP-004", "UFMG-TIP-005", "UFMG-TIT-003", "UFMG-CIT-001", "UFMG-CIT-002"]
