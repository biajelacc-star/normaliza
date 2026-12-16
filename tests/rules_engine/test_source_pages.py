"""Página impressa e página do PDF: registradas separadamente, nunca estimadas,
e a falta justificada de uma delas não bloqueia a regra indevidamente."""
from copy import deepcopy

import pytest

from conftest import test_pages
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from rules_engine.engine import diagnose, source_label
from rules_engine.loader import RuleConfigError, load_profile, validate_rule
from rules_engine.verification import execution_gaps

PROFILE = "UFMG_TCC_GRADUACAO"
TARGET = "UFMG-PAG-002"


def _rules():
    return {r["id"]: r for r in load_profile(PROFILE)["rules"]}


def _complete(**pages):
    rule = deepcopy(_rules()[TARGET])
    rule["validation"].update(status="human_verified", verified_by="Bianca", last_verified_at="2026-12-08",
                              method="Conferido no PDF oficial (teste)")
    rule["source"].update(excerpt="(trecho literal de teste)", excerpt_verified=True, section="2.2", **test_pages())
    rule["source"].update(pages)
    rule["normative_force_confirmed"] = True
    rule["enabled"] = True
    return rule


def _page(status, value=None, note=None):
    return {"status": status, "value": value, "note": note}


@pytest.fixture(scope="module")
def model(problem_bytes):
    return analyze(DocxPackage.from_bytes(problem_bytes))


def _executes(model, rule):
    profile = deepcopy(load_profile(PROFILE))
    profile["rules"] = [dict(r, enabled=False) for r in profile["rules"] if r["id"] != TARGET] + [rule]
    return any(f["rule_id"] == TARGET for f in diagnose(model, profile)["findings"])


# ------------------------------------------------------- estado do perfil real
def test_no_rule_keeps_the_old_ambiguous_fields():
    for rid, r in _rules().items():
        assert not {"page", "location", "norm"} & set(r["source"]), rid
        assert {"section", "page_printed", "page_pdf", "locator"} <= set(r["source"]), rid


def test_page_numbers_only_where_evidence_was_recorded():
    """Página registrada nas 26 regras com evidência literal conferida, cada
    uma na sua seção; TIT-004 pendente e PAG-007 técnica, sem número inventado."""
    pages = {rid: (8, 9) for rid in _rules()}
    pages.update({"UFMG-EST-001": (10, 11), "UFMG-EST-002": (10, 11),
                  "UFMG-SUM-001": (26, 27), "UFMG-REF-001": (29, 30), "UFMG-CIT-003": (7, 8), "UFMG-RES-001": (22, 23)})
    for rid, r in _rules().items():
        if rid in ("UFMG-TIT-004", "UFMG-PAG-007"):
            for key in ("page_printed", "page_pdf"):
                assert r["source"][key]["status"] in ("pending", "not_applicable"), rid
                assert r["source"][key]["value"] is None, rid
        else:
            printed, pdf = pages[rid]
            assert r["source"]["page_printed"]["status"] == "recorded"
            assert r["source"]["page_printed"]["value"] == printed, rid
            assert r["source"]["page_pdf"]["status"] == "recorded"
            assert r["source"]["page_pdf"]["value"] == pdf, rid


def test_conferred_pages_resolved_the_old_ambiguity():
    rules = _rules()
    assert rules["UFMG-EST-002"]["source"]["page_printed"]["value"] == 10
    assert rules["UFMG-EST-002"]["source"]["page_pdf"]["value"] == 11
    assert rules["UFMG-REF-001"]["source"]["page_printed"]["value"] == 29
    assert rules["UFMG-REF-001"]["source"]["page_pdf"]["value"] == 30


# ------------------------------- ausência justificada não bloqueia (cenário 6)
@pytest.mark.parametrize("printed", [_page("not_applicable", note="fonte sem paginação impressa"),
                                     _page("unavailable", note="paginação impressa ilegível no exemplar")])
def test_missing_printed_page_with_reason_does_not_block(model, printed):
    rule = _complete(page_printed=printed)
    validate_rule(rule)
    assert execution_gaps(rule) == []
    assert _executes(model, rule)


def test_source_without_any_pagination_needs_section_and_locator(model):
    rule = _complete(page_printed=_page("not_applicable", note="página web"),
                     page_pdf=_page("not_applicable", note="não é PDF"), locator=None)
    with pytest.raises(RuleConfigError, match="localização suficiente"):
        validate_rule(rule)
    assert not _executes(model, rule)
    rule["source"]["locator"] = "terceiro parágrafo do item sobre margens"
    validate_rule(rule)
    assert _executes(model, rule)


@pytest.mark.parametrize("status", ["not_applicable", "unavailable"])
def test_unrecorded_page_needs_a_reason(status):
    with pytest.raises(RuleConfigError, match="justificativa"):
        validate_rule(_complete(page_printed=_page(status)))


def test_pending_page_blocks_execution(model):
    rule = _complete(page_pdf=_page("pending"))
    with pytest.raises(RuleConfigError, match="página do PDF determinada"):
        validate_rule(rule)
    assert not _executes(model, rule)


# ------------------------------------------------------- nunca estimar números
@pytest.mark.parametrize("page", [_page("pending", 8), _page("unavailable", 8, "estimada"), _page("recorded", None),
                                  _page("recorded", "8a"), _page("recorded", 0), _page("recorded", True)])
def test_number_only_with_recorded_status_and_valid(page):
    rule = deepcopy(_rules()[TARGET])
    rule["source"]["page_printed"] = page
    with pytest.raises(RuleConfigError):
        validate_rule(rule)


def test_roman_numeral_printed_page_is_accepted():
    validate_rule(_complete(page_printed=_page("recorded", "xii")))


@pytest.mark.parametrize("text", ["seção 2.2, p. 8", "página 8", "pág. 8", "pp. 8-9"])
def test_locator_cannot_hide_a_page_number(text):
    rule = deepcopy(_rules()[TARGET])
    rule["source"]["locator"] = text
    with pytest.raises(RuleConfigError, match="locator"):
        validate_rule(rule)


@pytest.mark.parametrize("legacy", ["page", "location"])
def test_old_fields_are_refused(legacy):
    rule = deepcopy(_rules()[TARGET])
    rule["source"][legacy] = 8 if legacy == "page" else "seção 2.2, p. 8"
    with pytest.raises(RuleConfigError, match=f"source.{legacy}"):
        validate_rule(rule)


# ------------------------------------------ impressa e PDF não se confundem (cenário 7)
def test_label_names_each_kind_of_page():
    src = _complete(page_printed=_page("recorded", 8), page_pdf=_page("recorded", 10))["source"]
    label = source_label(src)
    assert "página impressa 8" in label and "página do PDF 10" in label
    swapped = source_label(_complete(page_printed=_page("recorded", 10), page_pdf=_page("recorded", 8))["source"])
    assert swapped != label and "página impressa 10" in swapped and "página do PDF 8" in swapped


def test_label_never_shows_a_pending_page_as_number():
    # página pendente sintética: o rótulo não inventa número
    src = deepcopy(_rules()["UFMG-TIP-006"]["source"])
    src["page_printed"] = {"status": "pending", "value": None, "note": None}
    src["page_pdf"] = {"status": "pending", "value": None, "note": None}
    label = source_label(src)
    assert "8" not in label.replace("2025", "") and "página ainda não registrada" in label


def test_label_says_when_printed_page_does_not_apply():
    src = _complete(page_printed=_page("not_applicable", note="sem paginação impressa"))["source"]
    assert "página impressa: não se aplica" in source_label(src)
