"""O inventário documentado (documentation/INVENTARIO_REGRAS.md) bate com os
arquivos de regra, e regras que compartilham uma verificação não se duplicam."""
import re
from collections import defaultdict
from pathlib import Path

from rules_engine.loader import load_profile

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "documentation" / "INVENTARIO_REGRAS.md"


def _rules():
    return load_profile("UFMG_TCC_GRADUACAO")["rules"]


def _table():
    text = DOC.read_text(encoding="utf-8")
    block = text.split("<!-- inventario:inicio -->")[1].split("<!-- inventario:fim -->")[0]
    rows = {}
    for line in block.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0].startswith("UFMG-"):
            rows[cells[0]] = {"origem": cells[2], "natureza": cells[4]}
    return text, rows


def test_inventory_lists_exactly_the_registered_rules():
    _, rows = _table()
    assert set(rows) == {r["id"] for r in _rules()}


def test_inventory_counts_match_rules():
    text, _ = _table()
    rules = _rules()
    technical = [r for r in rules if r["validation"]["status"] == "auxiliary_check"]
    normative = [r for r in rules if r["validation"]["status"] != "auxiliary_check"]
    assert f"**{len(rules)} regras cadastradas**" in text
    assert f"**{len(normative)} regras normativas**" in text
    assert f"**{len(technical)} verificação técnica**" in text


def test_inventory_nature_matches_validation_status():
    _, rows = _table()
    for r in _rules():
        expected = "técnica" if r["validation"]["status"] == "auxiliary_check" else "normativa"
        assert rows[r["id"]]["natureza"] == expected, r["id"]


def test_rules_added_by_the_review_are_documented():
    _, rows = _table()
    added = {rid for rid, row in rows.items() if row["origem"].startswith("conferência")}
    assert added == {"UFMG-TIP-007", "UFMG-CIT-002", "UFMG-NUM-002"}


def _targets(rule):
    c = rule.get("conditions", {})
    return (frozenset(c.get("paragraph_roles") or ["*"]), frozenset(c.get("regions") or ["*"]),
            frozenset(c.get("heading_levels") or ["*"]))


def test_rules_sharing_a_check_do_not_duplicate_each_other():
    """Duas regras com a mesma verificação precisam diferir nos parâmetros ou
    em alvos que não se sobrepõem; senão gerariam o mesmo achado duas vezes."""
    by_check = defaultdict(list)
    for r in _rules():
        by_check[r["check"]].append(r)
    for check, rules in by_check.items():
        for i, a in enumerate(rules):
            for b in rules[i + 1:]:
                if a.get("params") != b.get("params"):
                    continue
                roles_a, _, _ = _targets(a)
                roles_b, _, _ = _targets(b)
                assert "*" not in roles_a | roles_b and not roles_a & roles_b, (
                    f"{a['id']} e {b['id']} usam {check} sobre os mesmos parágrafos")


def test_rule_ids_follow_the_documented_pattern():
    for r in _rules():
        assert re.fullmatch(r"UFMG-(PAG|TIP|TIT|CIT|NUM|EST|SUM|REF|RES)-\d{3}", r["id"]), r["id"]


def test_verification_record_is_regenerated_from_current_rules():
    """As fichas (VERIFICACAO_HUMANA.md) não podem ficar desatualizadas em relação às regras."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("checklist", ROOT / "scripts" / "verification_checklist.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert (ROOT / "documentation" / "VERIFICACAO_HUMANA.md").read_text(encoding="utf-8") == mod.build(), \
        "rode scripts/verification_checklist.py"
