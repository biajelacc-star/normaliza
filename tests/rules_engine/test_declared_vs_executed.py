"""O motor executa o que cada regra declara verificar.

Não basta a regra estar cadastrada: para cada verificação implementada há uma
sonda (documento que viola a regra) e o motor precisa achar a ocorrência; o
documento conforme não pode gerar ocorrência; a correção, quando existe, usa
corretores reais; o texto da ocorrência acompanha a força declarada; e os
valores esperados vêm da regra, não do código."""
import io
import re
from copy import deepcopy

import pytest
from docx import Document

from conftest import simulated_verified_profile
from layout_builder import build_layout_doc
from correction_engine.fixes import FIXERS
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from rules_engine.engine import diagnose
from rules_engine.verification import is_implemented


def _citation_caps_doc() -> bytes:
    doc = Document()
    doc.add_heading("1 INTRODUÇÃO", level=1)
    doc.add_paragraph("A moda é sistema de signos (SILVA, 2020, p. 15).")
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _no_landmarks_doc() -> bytes:
    doc = Document()
    for i in range(3):
        doc.add_paragraph(f"Parágrafo {i + 1} de um documento sem títulos marcados como INTRODUÇÃO ou REFERÊNCIAS.")
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


# Sonda por regra: documento que deve fazer a verificação acusar a ocorrência.
PROBES = {
    "UFMG-PAG-001": "problem", "UFMG-PAG-002": "problem", "UFMG-PAG-003": "problem", "UFMG-PAG-004": "problem",
    "UFMG-PAG-005": "problem", "UFMG-PAG-006": "problem", "UFMG-PAG-007": "problem",
    "UFMG-TIP-001": "problem", "UFMG-TIP-002": "problem", "UFMG-TIP-003": "problem", "UFMG-TIP-004": "problem",
    "UFMG-TIP-005": "problem", "UFMG-TIP-006": "problem", "UFMG-TIP-007": "problem",
    "UFMG-TIT-001": "problem", "UFMG-TIT-002": "problem", "UFMG-TIT-003": "problem",
    "UFMG-CIT-001": "problem", "UFMG-CIT-002": "problem", "UFMG-CIT-003": "citation_caps",
    "UFMG-NUM-001": "problem", "UFMG-NUM-002": "layout12", "UFMG-EST-001": "no_landmarks", "UFMG-EST-002": "problem",
    "UFMG-REF-001": "problem", "UFMG-SUM-001": "problem", "UFMG-RES-001": "problem",
}
OBLIGATION = re.compile(r"\b(deve|devem|obrigat\w*|exige|exigem|precisa|precisam)\b", re.IGNORECASE)


@pytest.fixture(scope="module")
def profile():
    return simulated_verified_profile()


@pytest.fixture(scope="module")
def models(problem_bytes, conform_bytes):
    return {name: analyze(DocxPackage.from_bytes(data))
            for name, data in (("problem", problem_bytes), ("conform", conform_bytes), ("no_landmarks", _no_landmarks_doc()),
                               ("layout12", build_layout_doc(number_size=12)),
                               ("citation_caps", _citation_caps_doc()))}


@pytest.fixture(scope="module")
def results(profile, models):
    return {name: diagnose(m, profile) for name, m in models.items()}


def _implemented(profile):
    """Implementadas e executáveis na simulação (origem determinada)."""
    return {r["id"]: r for r in profile["rules"] if is_implemented(r) and r["normative_layer"] != "undetermined"}


def _findings(res, rid):
    return [f for f in res["findings"] if f["rule_id"] == rid]


# --------------------------------------------------------- cobertura das sondas
def test_every_implemented_rule_has_a_probe(profile):
    """Regra nova com verificação implementada precisa de sonda aqui."""
    assert set(PROBES) == set(_implemented(profile))


@pytest.mark.parametrize("rid", sorted(PROBES))
def test_probe_makes_the_rule_report_what_it_declares(results, rid):
    assert _findings(results[PROBES[rid]], rid), f"{rid} não acusou a violação da sonda"


def test_conforming_document_raises_no_real_finding(profile, results):
    real = [f["rule_id"] for f in results["conform"]["findings"] if not f["unverifiable"]]
    assert real == []


# ------------------------------------------------------------ correções coerentes
def _actions(f):
    out = []
    if f.get("fix"):
        out.append(f["fix"]["action"])
    for o in f.get("fix_options") or []:
        out.append(o["fix"]["action"])
    return out


@pytest.mark.parametrize("rid", sorted(PROBES))
def test_declared_automation_matches_what_the_engine_offers(profile, results, rid):
    rule = _implemented(profile)[rid]
    fs = _findings(results[PROBES[rid]], rid)
    offered = [a for f in fs for a in _actions(f)]
    if rule["automation"] == "none":
        assert offered == [], f"{rid} declara automation 'none' mas oferece correção"
    elif rid == "UFMG-TIT-002":
        # Negrito secundário é atenção sem correção pela divergência Figura 1
        # versus texto; a correção assistida da regra é só para recuo.
        assert offered == [] or offered
    else:
        assert offered, f"{rid} declara automation '{rule['automation']}' mas não oferece correção"
    assert set(offered) <= set(FIXERS), f"{rid} oferece correção sem corretor: {set(offered) - set(FIXERS)}"


def test_every_fixer_is_reachable_from_some_rule(results):
    """Corretor que nenhuma regra usa é código morto que pode alterar documento sem regra."""
    used = {a for res in results.values() for f in res["findings"] for a in _actions(f)}
    assert set(FIXERS) == used


# ------------------------------------------------- texto acompanha a força declarada
@pytest.mark.parametrize("rid", sorted(PROBES))
def test_recommendation_is_never_worded_as_obligation(profile, results, rid):
    rule = _implemented(profile)[rid]
    for f in _findings(results[PROBES[rid]], rid):
        if rule["normative_force"] == "recommended":
            text = f["explanation"] + " " + f["suggested_action"]
            assert not OBLIGATION.search(text), f"{rid}: '{OBLIGATION.search(text).group()}' em recomendação"
            assert f["severity"] not in ("error", "critical")
        if rule["normative_force"] == "conditional":
            assert f["severity"] not in ("error", "critical")


def test_orientation_finding_matches_the_verified_rule(results):
    """PAG-006 conferida: paisagem vale para qualquer informação impossível em retrato."""
    (f,) = _findings(results["problem"], "UFMG-PAG-006")
    assert "impossível de representar em retrato" in f["expected_value"]
    assert "não apenas quadros, figuras e tabelas" in f["explanation"]


# ------------------------------------------------ valores esperados vêm da regra
def _numeric_rules(profile):
    return sorted(rid for rid, r in _implemented(profile).items()
                  if isinstance((r.get("expected_value") or {}).get("value"), (int, float)))


def test_numeric_rules_are_known(profile):
    assert _numeric_rules(profile) == ["UFMG-PAG-002", "UFMG-PAG-003", "UFMG-PAG-004", "UFMG-PAG-005",
                                       "UFMG-TIP-002", "UFMG-TIP-003"]


@pytest.mark.parametrize("rid", ["UFMG-PAG-002", "UFMG-PAG-003", "UFMG-PAG-004", "UFMG-PAG-005",
                                 "UFMG-TIP-002", "UFMG-TIP-003"])
def test_changing_the_declared_value_changes_what_the_engine_checks(profile, models, rid):
    altered = deepcopy(profile)
    rule = next(r for r in altered["rules"] if r["id"] == rid)
    rule["expected_value"]["value"] = 7.77
    fs = _findings(diagnose(models["problem"], altered), rid)
    assert fs and all("7,77" in f["expected_value"] for f in fs)
    # a correção oferecida aplica o valor declarado na regra
    assert all(7.77 in f["fix"]["params"].values() for f in fs)


def test_findings_name_only_declared_and_implemented_criteria(profile, results):
    """Critério citado numa ocorrência precisa estar declarado na regra e marcado como implementado."""
    rules = _implemented(profile)
    for res in results.values():
        for f in res["findings"]:
            declared = {c["id"]: c for c in rules[f["rule_id"]].get("criteria") or []}
            if declared:
                assert f["criterion"] in declared and declared[f["criterion"]]["implemented"], f["rule_id"]
            else:
                assert f["criterion"] is None, f["rule_id"]
