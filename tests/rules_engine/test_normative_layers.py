"""Separação entre ABNT, Diretrizes UFMG e instruções de curso.

Nenhuma norma ABNT é associada a uma regra sem evidência conferida; a origem
da exigência (camada) é um eixo separado da força normativa."""
from copy import deepcopy

import pytest

import rules_engine.verification as verification
from conftest import analyze_simulated
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from export_engine.report import build_markdown
from rules_engine.engine import diagnose
from rules_engine.loader import RuleConfigError, load_profile, validate_rule

PROFILE = "UFMG_TCC_GRADUACAO"
# Cópia independente das camadas aceitas.
LAYERS = {"abnt_requirement", "ufmg_guideline", "course_unit_specific", "normaliza_technical", "undetermined"}


def _rules():
    return {r["id"]: r for r in load_profile(PROFILE)["rules"]}


def _complete(rule):
    rule = deepcopy(rule)
    rule["validation"].update(status="human_verified", verified_by="Bianca", last_verified_at="2026-12-08",
                              method="Conferido no PDF oficial (teste)")
    rule["source"].update(excerpt="(trecho literal de teste)", excerpt_verified=True, page=8, section="2.2",
                          location="seção 2.2, p. 8")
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


# ------------------------------------------------------- estado do perfil
def test_layers_are_the_documented_set():
    assert verification.NORMATIVE_LAYERS == LAYERS


def test_no_shipped_rule_associates_an_abnt_norm_without_evidence():
    for rid, r in _rules().items():
        assert "norm" not in r["source"], rid
        assert r["abnt_basis"]["status"] != "verified", rid  # nenhuma correspondência foi conferida ainda
        assert r["abnt_basis"]["norm"] is None, rid


def test_each_rule_has_origin_and_force_as_separate_axes():
    expected_layer = {"UFMG": "ufmg_guideline", "NORMALIZA": "normaliza_technical", None: "undetermined"}
    for rid, r in _rules().items():
        assert r["normative_force"] in {"required", "recommended", "conditional", "informational"}
        assert r["normative_layer"] == expected_layer[r["source"]["institution"]], rid


def test_rules_with_unverified_origin_are_marked_undetermined():
    rules = _rules()
    assert {rid for rid, r in rules.items() if r["normative_layer"] == "undetermined"} == {"UFMG-TIT-004", "UFMG-SUM-001"}
    for rid in ("UFMG-TIT-004", "UFMG-SUM-001"):
        assert rules[rid]["source"]["institution"] is None and rules[rid]["source"]["document"] is None
        assert "não verificada" in rules[rid]["description"]


# ------------------------------------------------- o carregador recusa suposições
def _expect_refused(rule, match):
    with pytest.raises(RuleConfigError, match=match):
        validate_rule(rule)


def test_old_source_norm_field_is_refused():
    rule = deepcopy(_rules()["UFMG-PAG-002"])
    rule["source"]["norm"] = "ABNT NBR 14724:2024"
    _expect_refused(rule, "source.norm")


def test_norm_without_verified_evidence_is_refused():
    rule = deepcopy(_rules()["UFMG-PAG-002"])
    rule["abnt_basis"]["norm"] = "ABNT NBR 14724:2024"
    _expect_refused(rule, "sem evidência conferida")


@pytest.mark.parametrize("missing", ["norm", "location", "excerpt", "excerpt_verified"])
def test_verified_abnt_correspondence_needs_full_evidence(missing):
    rule = deepcopy(_rules()["UFMG-PAG-002"])
    rule["abnt_basis"].update(status="verified", norm="ABNT NBR (teste)", location="seção (teste)",
                              excerpt="(trecho de teste)", excerpt_verified=True)
    validate_rule(rule)  # controle: completo é aceito
    rule["abnt_basis"][missing] = False if missing == "excerpt_verified" else None
    _expect_refused(rule, "abnt_basis")


def test_abnt_requirement_cannot_come_from_a_ufmg_source():
    rule = deepcopy(_rules()["UFMG-PAG-002"])
    rule["normative_layer"] = "abnt_requirement"
    _expect_refused(rule, "exigência ABNT exige fonte ABNT")


def test_course_instruction_cannot_borrow_ufmg_source():
    rule = deepcopy(_rules()["UFMG-PAG-002"])
    rule["normative_layer"] = "course_unit_specific"
    _expect_refused(rule, "curso")


@pytest.mark.parametrize("status", ["source_located", "human_verified"])
def test_undetermined_origin_cannot_be_located_or_verified(status):
    rule = deepcopy(_rules()["UFMG-TIT-004"])
    rule["validation"].update(status=status, last_verified_at="2026-12-08", method="teste")
    rule["source"]["location"] = "p. 1"
    _expect_refused(rule, "origem não determinada")


def test_normative_rule_cannot_pose_as_technical():
    rule = deepcopy(_rules()["UFMG-PAG-002"])
    rule["normative_layer"] = "normaliza_technical"
    _expect_refused(rule, "auxiliary_check")


# ------------------------------------------- o motor também bloqueia (perfil em memória)
@pytest.mark.parametrize("change", ["undetermined", "norm_sem_evidencia", "source_norm"])
def test_engine_blocks_rule_with_unproven_origin(model, change):
    rule = _complete(_rules()["UFMG-PAG-002"])
    assert any(f["rule_id"] == "UFMG-PAG-002" for f in diagnose(model, _only(rule))["findings"])  # controle
    if change == "undetermined":
        rule["normative_layer"] = "undetermined"
    elif change == "norm_sem_evidencia":
        rule["abnt_basis"]["norm"] = "ABNT NBR 14724:2024"
    else:
        rule["source"]["norm"] = "ABNT NBR 14724:2024"
    assert verification.execution_gaps(rule)
    with pytest.raises(RuleConfigError):
        validate_rule(rule)
    assert not [f for f in diagnose(model, _only(rule))["findings"] if f["rule_id"] == "UFMG-PAG-002"]


def test_verified_abnt_requirement_is_shown_with_its_norm(model):
    """Controle positivo: com evidência conferida, a norma aparece (dados fictícios de teste)."""
    rule = _complete(_rules()["UFMG-PAG-002"])
    rule["source"].update(institution="ABNT", document="Norma de teste")
    rule["normative_layer"] = "abnt_requirement"
    rule["abnt_basis"].update(status="verified", norm="ABNT NBR TESTE", location="seção 0.0",
                              excerpt="(trecho de teste)", excerpt_verified=True)
    validate_rule(rule)
    (f, *_) = [f for f in diagnose(model, _only(rule))["findings"] if f["rule_id"] == "UFMG-PAG-002"]
    assert f["scope_label"] == "Exigência expressa em norma ABNT"
    assert "ABNT NBR TESTE" in f["abnt_label"] and "conferido" in f["abnt_label"]


# ---------------------------------------------- nada atribuído aparece ao usuário
def test_findings_and_report_never_cite_an_unverified_norm(problem_bytes):
    res = analyze_simulated("t.docx", problem_bytes)
    diag = res["diagnosis"]
    assert diag["findings"]
    for f in diag["findings"]:
        assert "NBR" not in f["source_label"] and "NBR" not in f["scope_label"] and "NBR" not in f["abnt_label"]
        if f["normative_layer"] == "ufmg_guideline":
            assert f["abnt_label"].startswith("Correspondência com norma ABNT não estabelecida")
    report = build_markdown(res["meta"], res["structure"], diag)
    assert "base: ABNT" not in report and "NBR" not in report
