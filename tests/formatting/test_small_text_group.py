"""Grupo "fonte 10 ou 11 e espaçamento simples": quatro regras separadas.

CIT-001 (citações longas), TIP-006 (notas de rodapé), TIP-007 (legendas e
fontes) e NUM-002 (paginação) têm aprovação, implementação, verificação e
ativação independentes. Funções técnicas podem ser compartilhadas, mas os
alvos, as condições e os resultados não se misturam."""
from copy import deepcopy

import pytest

import rules_engine.checks as checks
from conftest import simulated_verified_profile
from document_analyzer.structure import analyze
from document_processor.ooxml import DocxPackage
from rules_engine.engine import diagnose
from rules_engine.loader import load_profile
from rules_engine.verification import is_implemented

GROUP = {
    "UFMG-CIT-001": ("long_quote.small_text", {"long_quote"}),
    "UFMG-TIP-006": ("footnotes.format", None),  # notas ficam fora do corpo, em footnotes.xml
    "UFMG-TIP-007": ("small_text.captions", {"caption", "source_note"}),
    "UFMG-NUM-002": ("pagination.number_size", None),
}


def _rules():
    return {r["id"]: r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"]}


@pytest.fixture(scope="module")
def model(problem_bytes):
    return analyze(DocxPackage.from_bytes(problem_bytes))


def _only(rid):
    profile = simulated_verified_profile()
    for r in profile["rules"]:
        r["enabled"] = r["enabled"] and r["id"] == rid
    return profile


def test_four_separate_identifiers_with_their_own_check_names():
    rules = _rules()
    assert {rid: rules[rid]["check"] for rid in GROUP} == {rid: c for rid, (c, _) in GROUP.items()}
    assert len({rules[rid]["check"] for rid in GROUP}) == 4


def test_each_rule_keeps_its_own_record():
    """Força, validação e ativação são campos de cada regra, não do grupo."""
    rules = _rules()
    # ativação independente: CIT-001 foi conferida e ligada; as outras três
    # seguem desligadas, sem trecho literal nem páginas registradas
    assert {rid: rules[rid]["enabled"] for rid in GROUP} == {
        "UFMG-CIT-001": True, "UFMG-TIP-006": False, "UFMG-TIP-007": False, "UFMG-NUM-002": False}
    for rid in GROUP:
        r = rules[rid]
        assert "normative_force" in r and "validation" in r


def test_implementation_status_per_rule():
    rules = _rules()
    assert {rid: is_implemented(rules[rid]) for rid in GROUP} == {
        "UFMG-CIT-001": True, "UFMG-TIP-006": True, "UFMG-TIP-007": True, "UFMG-NUM-002": True}
    assert checks.CHECKS["footnotes.format"] is checks.check_footnotes  # função própria
    # CIT-001 e TIP-007 compartilham a função técnica, com nomes de verificação distintos
    assert checks.CHECKS["long_quote.small_text"] is checks.CHECKS["small_text.captions"] is checks.check_small_text


def test_shared_function_does_not_mix_targets():
    rules = _rules()
    assert set(rules["UFMG-CIT-001"]["conditions"]["paragraph_roles"]) == GROUP["UFMG-CIT-001"][1]
    assert set(rules["UFMG-TIP-007"]["conditions"]["paragraph_roles"]) == GROUP["UFMG-TIP-007"][1]
    assert not GROUP["UFMG-CIT-001"][1] & GROUP["UFMG-TIP-007"][1]


@pytest.mark.parametrize("rid,roles", [("UFMG-CIT-001", {"long_quote"}), ("UFMG-TIP-007", {"caption", "source_note"})])
def test_each_rule_reports_only_its_own_paragraphs(model, rid, roles):
    by_index = {p.index: p.role for p in model.paragraphs}
    res = diagnose(model, _only(rid))
    fs = [f for f in res["findings"] if f["rule_id"] == rid]
    assert fs
    assert {by_index[p["index"]] for f in fs for p in f["location"]["paragraphs"]} <= roles
    assert {f["rule_id"] for f in res["findings"]} == {rid}  # ligar uma não ativa as outras


def test_footnote_rule_reports_only_footnotes(model):
    res = diagnose(model, _only("UFMG-TIP-006"))
    fs = [f for f in res["findings"] if f["rule_id"] == "UFMG-TIP-006"]
    assert fs and all(set(f["location"]) == {"footnotes"} for f in fs)


def test_pagination_size_stays_blocked_in_the_real_profile(model):
    """Implementada agora, mas sem trecho literal nem páginas: continua sem executar."""
    from rules_engine.loader import load_profile as lp
    profile = lp("UFMG_TCC_GRADUACAO")
    res = diagnose(model, profile)
    result = next(r for r in res["rule_results"] if r["rule_id"] == "UFMG-NUM-002")
    assert result["status"] == "disabled" and result["implemented"] is True
    assert not [f for f in res["findings"] if f["rule_id"] == "UFMG-NUM-002"]


def test_pagination_size_reports_only_page_numbers():
    from layout_builder import build_layout_doc
    m = analyze(DocxPackage.from_bytes(build_layout_doc(number_zone="footer", number_size=12)))
    res = diagnose(m, _only("UFMG-NUM-002"))
    (f,) = [f for f in res["findings"] if f["rule_id"] == "UFMG-NUM-002"]
    assert set(f["location"]) == {"headers"} and "12 pt" in f["detected_value"]
    assert {x["rule_id"] for x in res["findings"]} == {"UFMG-NUM-002"}


@pytest.mark.parametrize("rid", ["UFMG-CIT-001", "UFMG-TIP-006", "UFMG-TIP-007"])
def test_declared_spacing_is_read_from_each_rule(model, rid):
    """Mudar a entrelinha declarada numa regra muda só a verificação dela."""
    profile = _only(rid)
    rule = next(r for r in profile["rules"] if r["id"] == rid)
    base = len([f for f in diagnose(model, profile)["findings"] if f["rule_id"] == rid])
    altered = deepcopy(profile)
    next(r for r in altered["rules"] if r["id"] == rid)["expected_value"]["line_spacing"] = 7.0
    fs = [f for f in diagnose(model, altered)["findings"] if f["rule_id"] == rid]
    assert fs and len(fs) >= base
    assert rule["expected_value"]["line_spacing"] == 1.0
    for f in fs:
        for o in f.get("fix_options") or []:
            assert o["fix"]["params"]["line_spacing"] == 7.0
