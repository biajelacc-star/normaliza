"""NUM-001 e SUM-001: exigência normativa separada de critério técnico.

Usar campo automático (PAGE, TOC) nunca é apresentado como obrigação da
fonte; as ocorrências técnicas são identificadas como tais e só sugerem."""
import io
import re
from copy import deepcopy

import pytest
from docx import Document

from conftest import simulated_verified_profile
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from rules_engine.engine import TECHNICAL_CRITERION_LABEL, diagnose
from rules_engine.loader import RuleConfigError, load_profile, validate_rule

FIELD_AS_OBLIGATION = re.compile(r"\b(deve|devem|obrigat\w*|exige|exigem)\b[^.]*\b(campo|automátic\w*|TOC|PAGE)\b", re.IGNORECASE)


def _rules():
    return {r["id"]: r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"]}


def _doc(header_text=None) -> bytes:
    doc = Document()
    if header_text is not None:
        doc.sections[0].header.paragraphs[0].text = header_text
    doc.add_paragraph("INTRODUÇÃO")
    doc.add_paragraph("Texto do trabalho.")
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _num001(data: bytes):
    res = diagnose(analyze(DocxPackage.from_bytes(data)), simulated_verified_profile())
    return [f for f in res["findings"] if f["rule_id"] == "UFMG-NUM-001"]


# --------------------------------------------------------------- declaração
def test_num001_and_sum001_declare_normative_and_technical_criteria_apart():
    rules = _rules()
    kinds = {rid: {c["id"]: c["kind"] for c in rules[rid]["criteria"]} for rid in ("UFMG-NUM-001", "UFMG-SUM-001")}
    assert kinds["UFMG-NUM-001"] == {"exibicao": "normative", "posicao": "normative", "algarismos": "normative",
                                     "campo_automatico": "technical"}
    assert kinds["UFMG-SUM-001"] == {"correspondencia": "normative", "comparacao_entradas": "technical",
                                     "campo_toc": "technical"}


def test_no_rule_text_turns_an_automatic_field_into_an_obligation():
    for rid, r in _rules().items():
        text = " ".join([r["title"], r["description"], r["engine_behavior"], *r["exceptions"],
                         *[c["description"] for c in r.get("criteria") or []]])
        assert not FIELD_AS_OBLIGATION.search(text), (rid, FIELD_AS_OBLIGATION.search(text).group())
    assert "automático" not in _rules()["UFMG-NUM-001"]["title"].lower()
    assert "automático" not in _rules()["UFMG-SUM-001"]["title"].lower()


def test_technical_criteria_say_they_are_not_source_requirements():
    for r in _rules().values():
        for c in r.get("criteria") or []:
            if c["kind"] == "technical":
                assert "técnico" in c["basis"].lower()
            else:
                assert "confirm" in c["basis"].lower() or "conferid" in c["basis"].lower()


@pytest.mark.parametrize("change,match", [
    (lambda c: c[0].update(kind="obrigatorio"), "kind inválido"),
    (lambda c: c[3].update(basis="Exigência da fonte."), "critério técnico precisa dizer"),
    (lambda c: c[1].update(id="exibicao"), "id repetido"),
    (lambda c: c[2].pop("implemented"), "implemented"),
])
def test_loader_refuses_badly_declared_criteria(change, match):
    rule = deepcopy(_rules()["UFMG-NUM-001"])
    change(rule["criteria"])
    with pytest.raises(RuleConfigError, match=match):
        validate_rule(rule)


# ----------------------------------------------------------------- execução
def test_every_num001_finding_names_an_implemented_declared_criterion(problem):
    declared = {c["id"]: c for c in _rules()["UFMG-NUM-001"]["criteria"]}
    fs = [f for f in problem["diagnosis"]["findings"] if f["rule_id"] == "UFMG-NUM-001"]
    assert fs
    for f in fs:
        assert f["criterion"] in declared and declared[f["criterion"]]["implemented"]
        assert f["criterion_kind"] == declared[f["criterion"]]["kind"]


def test_typed_page_number_is_only_a_technical_suggestion():
    fs = _num001(_doc(header_text="7"))
    tech = [f for f in fs if f["criterion"] == "campo_automatico"]
    assert len(tech) == 1
    f = tech[0]
    assert f["criterion_kind"] == "technical" and f["severity"] == "suggestion"
    assert f["scope_label"] == TECHNICAL_CRITERION_LABEL and f["normative_force_label"].startswith("não normativa")
    assert "não exigência da fonte" in f["explanation"]
    # há número visível: nenhuma ocorrência normativa de ausência
    assert not [x for x in fs if x["criterion"] == "exibicao" and not x["unverifiable"]]


def test_missing_page_number_is_the_normative_criterion():
    fs = _num001(_doc())
    absent = [f for f in fs if f["criterion"] == "exibicao" and not f["unverifiable"]]
    assert len(absent) == 1 and absent[0]["criterion_kind"] == "normative"
    assert absent[0]["scope_label"] != TECHNICAL_CRITERION_LABEL
    assert not [f for f in fs if f["criterion"] == "campo_automatico"]


def test_misaligned_page_number_is_the_position_criterion(problem):
    fs = [f for f in problem["diagnosis"]["findings"] if f["rule_id"] == "UFMG-NUM-001" and f["criterion"] == "posicao"]
    assert fs and fs[0]["expected_value"] == "canto superior direito"


def test_declared_alignment_is_read_from_the_rule(problem_bytes):
    profile = simulated_verified_profile()
    rule = next(r for r in profile["rules"] if r["id"] == "UFMG-NUM-001")
    rule["expected_value"]["alignment"] = "center"  # o TCC de teste tem número centralizado
    res = diagnose(analyze(DocxPackage.from_bytes(problem_bytes)), profile)
    assert not [f for f in res["findings"] if f["rule_id"] == "UFMG-NUM-001" and f["criterion"] == "posicao"]


def test_unimplemented_criteria_produce_no_finding_and_are_disclosed():
    """Algarismos arábicos (NUM-001) e os critérios de SUM-001 ainda não são verificados."""
    num = _rules()["UFMG-NUM-001"]
    assert not next(c for c in num["criteria"] if c["id"] == "algarismos")["implemented"]
    assert "algarismos arábicos ainda não são verificados" in num["engine_behavior"]
    assert not any(c["implemented"] for c in _rules()["UFMG-SUM-001"]["criteria"])
