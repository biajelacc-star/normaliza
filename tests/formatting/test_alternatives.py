"""Quando a fonte prevê alternativas válidas, o NORMALIZA não impõe uma só.

Vale para TIP-001 (Arial ou Times New Roman) e para o grupo de fonte menor
(10 ou 11): a ocorrência traz uma opção por alternativa, nenhuma correção
única, e a correção é recusada sem escolha."""
import pytest

from conftest import analyze_simulated, findings
from correction_engine.apply import CorrectionRejected, apply_corrections
from rules_engine.loader import load_profile


def _rules():
    return {r["id"]: r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"]}


def _alternatives(rule):
    exp = rule.get("expected_value") or {}
    for key in ("allowed", "sizes_pt"):
        if isinstance(exp.get(key), list) and len(exp[key]) > 1:
            return exp[key]
    return None


def test_no_rule_declares_a_default_among_alternatives():
    """Campos como default_fix escolhiam uma alternativa no lugar do usuário."""
    for r in _rules().values():
        exp = r.get("expected_value") or {}
        assert not [k for k in exp if k.startswith("default_fix")], r["id"]


def test_every_rule_with_alternatives_offers_all_of_them_as_choices(problem):
    seen = 0
    for rid, rule in _rules().items():
        alts = _alternatives(rule)
        if not alts:
            continue
        for f in findings(problem, rid):
            if rule["automation"] == "none":
                assert not f["fix"] and not f["fix_options"], rid
                continue
            seen += 1
            assert f["fix"] is None, f"{rid} impõe uma única correção"
            values = [o["fix"]["params"].get("font", o["fix"]["params"].get("size_pt")) for o in f["fix_options"]]
            assert sorted(map(str, values)) == sorted(map(str, alts)), rid
    assert seen >= 3  # TIP-001, TIP-007 e CIT-001 têm ocorrência no TCC de teste


@pytest.mark.parametrize("rid", ["UFMG-TIP-001", "UFMG-TIP-007", "UFMG-CIT-001"])
def test_correction_without_choice_is_refused(problem, problem_bytes, rid):
    f = findings(problem, rid)[0]
    with pytest.raises(CorrectionRejected, match="escolha uma"):
        apply_corrections(problem_bytes, problem["diagnosis"], [f["id"]])


@pytest.mark.parametrize("option,font", [("arial", "Arial"), ("times_new_roman", "Times New Roman")])
def test_both_fonts_are_applied_as_chosen_and_then_accepted(problem, problem_bytes, option, font):
    (f,) = findings(problem, "UFMG-TIP-001")
    out = apply_corrections(problem_bytes, problem["diagnosis"], [f["id"]], choices={f["id"]: option})
    assert out["integrity"]["ok"]
    from document_analyzer.structure import analyze
    from document_processor.ooxml import DocxPackage
    model = analyze(DocxPackage.from_bytes(out["revised_bytes"]))
    targets = {p["index"] for p in f["location"]["paragraphs"]}
    fonts = {r.font for p in model.paragraphs if p.index in targets for r in p.runs}
    assert fonts == {font}
    # A fonte escolhida, qualquer das duas, é aceita na nova análise.
    assert findings(analyze_simulated("r.docx", out["revised_bytes"]), "UFMG-TIP-001") == []


@pytest.mark.parametrize("option", ["tamanho_10", "tamanho_11"])
def test_both_small_sizes_are_accepted_after_correction(problem, problem_bytes, option):
    fs = findings(problem, "UFMG-CIT-001") + findings(problem, "UFMG-TIP-007")
    out = apply_corrections(problem_bytes, problem["diagnosis"], [f["id"] for f in fs],
                            choices={f["id"]: option for f in fs})
    assert out["integrity"]["ok"]
    again = analyze_simulated("r.docx", out["revised_bytes"])
    assert findings(again, "UFMG-CIT-001") == [] and findings(again, "UFMG-TIP-007") == []

