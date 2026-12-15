"""Contrato da função compartilhada de execução (verification.py).

Protege contra regressão: se alguém remover, renomear ou afrouxar uma exigência,
ou reintroduzir uma cópia local da lógica no carregador ou no motor, estes
testes falham.

ATENÇÃO: a lista abaixo é uma cópia INDEPENDENTE e proposital do código.
Alterá-la exige decisão explícita e revisão (não é para "sincronizar" com o
código quando o teste falhar).
"""
import ast
import inspect
from copy import deepcopy
from pathlib import Path

import pytest

from conftest import test_pages

import rules_engine.engine as engine_mod
import rules_engine.loader as loader_mod
import rules_engine.verification as verification
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from rules_engine.engine import diagnose
from rules_engine.loader import RuleConfigError, load_profile, validate_rule

# Contrato do registro completo exigido para uma regra normativa executar.
REQUIRED_FOR_EXECUTION = frozenset({
    "source.document",
    "source.edition",
    "source.year",
    "source.section",
    "source.page_printed",
    "source.page_pdf",
    "source",  # localização suficiente: seção e ao menos uma página registrada
    "source.excerpt",
    "source.excerpt_verified",
    "normative_force_confirmed",
    "validation.verified_by",
    "validation.last_verified_at",
    "validation.method",
})
# Mínimo para uma regra estar marcada human_verified, mesmo desligada.
REQUIRED_FOR_HUMAN_VERIFIED = frozenset({"source.section", "validation.last_verified_at", "validation.method"})
# Únicos status que podem executar.
EXECUTABLE = frozenset({"human_verified", "auxiliary_check"})

# Valores que NÃO podem contar como preenchidos, por campo.
EMPTY_VALUES = {
    "source.excerpt_verified": [None, False, "true", 1],
    "normative_force_confirmed": [None, False, "true", 1],
    # página pendente, malformada ou com número sem status: nunca conta como determinada
    "source.page_printed": [None, {}, {"status": "pending", "value": None, "note": None},
                            {"status": "recorded", "value": None}, {"status": "recorded", "value": "8a"},
                            {"status": "unavailable", "value": None, "note": ""},
                            {"status": "pending", "value": 8, "note": "estimada"}],
    "source.page_pdf": [None, {}, {"status": "pending", "value": None, "note": None},
                        {"status": "recorded", "value": 0}, {"status": "not_applicable", "value": None, "note": None}],
    "source": [None, {}],
}
DEFAULT_EMPTY = [None, "", "   ", [], {}]

TARGET = "UFMG-PAG-002"


def _complete():
    rule = deepcopy(next(r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"] if r["id"] == TARGET))
    rule["validation"].update(status="human_verified", verified_by="Bianca", last_verified_at="2026-12-08",
                              method="Conferido no PDF oficial, seção 2.2, p. 8")
    rule["source"].update(excerpt="(trecho literal de teste)", excerpt_verified=True, section="2.2", **test_pages())
    rule["normative_force_confirmed"] = True
    rule["enabled"] = True
    return rule


def _set(rule, path, value):
    *parents, last = path.split(".")
    obj = rule
    for key in parents:
        obj = obj[key]
    obj[last] = value
    return rule


def _delete(rule, path):
    *parents, last = path.split(".")
    obj = rule
    for key in parents:
        obj = obj[key]
    obj.pop(last, None)
    return rule


def _only(rule):
    profile = deepcopy(load_profile("UFMG_TCC_GRADUACAO"))
    profile["rules"] = [dict(r, enabled=False) for r in profile["rules"] if r["id"] != rule["id"]] + [rule]
    return profile


@pytest.fixture(scope="module")
def model(problem_bytes):
    return analyze(DocxPackage.from_bytes(problem_bytes))


def _executes(model, rule) -> bool:
    res = diagnose(model, _only(rule))
    return any(f["rule_id"] == TARGET for f in res["findings"])


# ------------------------------------------------------------ 1. contrato fixo
def test_required_fields_match_contract_exactly():
    """Remover, renomear ou acrescentar exigência quebra aqui."""
    assert {path for path, _, _ in verification.HUMAN_RECORD} == REQUIRED_FOR_EXECUTION


def test_minimum_for_human_verified_matches_contract():
    assert set(verification.HUMAN_VERIFIED_MINIMUM) == REQUIRED_FOR_HUMAN_VERIFIED
    assert REQUIRED_FOR_HUMAN_VERIFIED <= REQUIRED_FOR_EXECUTION


def test_executable_statuses_match_contract():
    assert set(verification.EXECUTABLE_STATUSES) == EXECUTABLE


def test_complete_record_still_executes(model):
    """Controle positivo: sem ele, os bloqueios abaixo não provariam nada."""
    rule = _complete()
    validate_rule(rule)
    assert _executes(model, rule)


# ------------------------------------- 2. cada exigência do contrato é aplicada
CASES = [(path, "ausente") for path in sorted(REQUIRED_FOR_EXECUTION)] + [
    (path, value) for path in sorted(REQUIRED_FOR_EXECUTION) for value in EMPTY_VALUES.get(path, DEFAULT_EMPTY)
]


@pytest.mark.parametrize("path,value", CASES, ids=[f"{p}={v!r}" for p, v in CASES])
def test_each_contract_field_blocks_both_flows(model, path, value):
    rule = _complete()
    rule = _delete(rule, path) if value == "ausente" else _set(rule, path, value)
    assert verification.execution_gaps(rule), "a função compartilhada deixou passar"
    with pytest.raises(RuleConfigError):
        validate_rule(rule)
    assert not _executes(model, rule), "o motor executou uma regra incompleta"


# --------------------------- 3. os dois fluxos passam pela MESMA função, em execução
def test_loader_and_engine_use_the_shared_function_objects():
    assert loader_mod.execution_gaps is verification.execution_gaps
    assert engine_mod.execution_gaps is verification.execution_gaps
    assert loader_mod.status_record_gaps is verification.status_record_gaps


def test_new_requirement_added_to_shared_list_reaches_both_flows(model, monkeypatch):
    """Uma exigência nova, só na função compartilhada, passa a bloquear o carregador e o motor."""
    extra = ("validation.reviewed_by_second_person", "segunda conferência (teste)", verification._present)
    rule = _complete()
    profile = _only(rule)  # montado antes: recarregar o perfil com a exigência nova já seria recusado
    monkeypatch.setattr(verification, "HUMAN_RECORD", verification.HUMAN_RECORD + [extra])
    with pytest.raises(RuleConfigError, match="segunda conferência"):
        validate_rule(rule)
    assert not any(f["rule_id"] == TARGET for f in diagnose(model, profile)["findings"])


# ------------------------------- 4. nenhuma cópia local da lógica nos dois fluxos
GATED_FIELD_NAMES = {path.split(".")[-1] for path in REQUIRED_FOR_EXECUTION}
# Leituras permitidas: só para exibir a fonte no relatório, nunca para decidir.
DISPLAY_ONLY = {"engine.py": {"excerpt", "excerpt_verified", "document", "edition", "year", "section", "page_printed", "page_pdf", "source",
                              "verified_by"}}  # verified_by: só no rótulo da correspondência ABNT já conferida


def _string_constants(module) -> set[str]:
    tree = ast.parse(Path(inspect.getfile(module)).read_text(encoding="utf-8"))
    return {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)}


@pytest.mark.parametrize("module", [loader_mod, engine_mod], ids=["loader.py", "engine.py"])
def test_flows_do_not_test_record_fields_themselves(module):
    name = Path(inspect.getfile(module)).name
    used = (_string_constants(module) & GATED_FIELD_NAMES) - DISPLAY_ONLY.get(name, set())
    # normative_force_confirmed e source aparecem no carregador só no esquema (campos obrigatórios)
    # e para entregar a fonte à validação compartilhada, nunca para decidir por conta própria
    if name == "loader.py":
        used -= {"normative_force_confirmed", "source"}
    assert not used, f"{name} referencia campos do registro diretamente: {sorted(used)}; use verification.py"


def test_engine_display_reads_do_not_gate_execution(model):
    """O motor lê trecho, publicação, seção e páginas só para mostrar a fonte; uma regra com eles mas sem o resto não roda."""
    rule = _complete()
    rule["validation"]["method"] = None
    assert rule["source"]["excerpt"] and rule["source"]["section"] and rule["source"]["page_pdf"]["value"]
    assert not _executes(model, rule)


# ------------------------- 5. a implementação da verificação também faz parte do contrato
def test_missing_implementation_blocks_both_flows(model, monkeypatch):
    """Registro completo não basta: sem a verificação no motor, nada roda.
    Remover a exigência de implementação de execution_gaps quebra este teste."""
    rule = _complete()
    profile = _only(rule)  # montado antes: recarregar o perfil sem a verificação já seria recusado
    monkeypatch.setattr(verification, "CHECKS", {k: v for k, v in verification.CHECKS.items() if k != rule["check"]})
    assert verification.implementation_gap(rule) in verification.execution_gaps(rule)
    with pytest.raises(RuleConfigError, match="verificação implementada no motor"):
        validate_rule(rule)
    assert not any(f["rule_id"] == TARGET for f in diagnose(model, profile)["findings"])


def test_implementation_registry_is_the_engines_registry():
    import rules_engine.checks as checks_mod
    assert verification.CHECKS is checks_mod.CHECKS is engine_mod.CHECKS


# ------------------- 6. origem determinada e sem norma presumida fazem parte do contrato
CONTRACT_LAYERS = frozenset({"abnt_requirement", "ufmg_guideline", "course_unit_specific", "normaliza_technical", "undetermined"})
CONTRACT_ABNT_STATUSES = frozenset({"not_established", "verified", "not_applicable"})
CONTRACT_ABNT_EVIDENCE = frozenset({"norm", "edition", "section", "page_printed", "page_pdf", "excerpt",
                                    "excerpt_verified", "verified_by", "verified_at"})


def test_provenance_vocabulary_matches_contract():
    assert verification.NORMATIVE_LAYERS == CONTRACT_LAYERS
    assert verification.ABNT_BASIS_STATUSES == CONTRACT_ABNT_STATUSES
    assert {key for key, _, _ in verification.ABNT_VERIFIED_RECORD} == CONTRACT_ABNT_EVIDENCE


@pytest.mark.parametrize("change", ["layer_undetermined", "norm_presumida", "source_norm", "sem_abnt_basis"])
def test_unproven_origin_blocks_both_flows(model, change):
    rule = _complete()
    if change == "layer_undetermined":
        rule["normative_layer"] = "undetermined"
    elif change == "norm_presumida":
        rule["abnt_basis"]["norm"] = "ABNT NBR 14724:2024"
    elif change == "source_norm":
        rule["source"]["norm"] = "ABNT NBR 14724:2024"
    else:
        del rule["abnt_basis"]
    assert verification.execution_gaps(rule)
    with pytest.raises(RuleConfigError):
        validate_rule(rule)
    assert not _executes(model, rule)
