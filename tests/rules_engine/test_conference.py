"""Conferência normativa (scripts/conference.py): fichas sincronizadas, evidência
aplicada só quando coerente, e nenhuma regra ligada pelo processo."""
import importlib.util
import json
import shutil
from pathlib import Path

import pytest

from rules_engine.loader import load_profile
from rules_engine.verification import execution_gaps

ROOT = Path(__file__).resolve().parents[2]


def _mod():
    spec = importlib.util.spec_from_file_location("conference", ROOT / "scripts" / "conference.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _rules():
    return {r["id"]: r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"]}


def _evidence(rid="UFMG-PAG-002", **over):
    """Evidência FICTÍCIA de teste (não é trecho real da fonte)."""
    e = {"id": rid, "trecho_literal": "(TRECHO FICTÍCIO DE TESTE)", "trecho_conferido": True, "secao": "2.2",
         "pagina_impressa": {"status": "recorded", "value": 8, "note": None},
         "pagina_pdf": {"status": "recorded", "value": 10, "note": None},
         "classificacao": _rules()[rid]["normative_force"], "classificacao_confirmada": True,
         "mudanca_classificacao_autorizada": False, "justificativa_classificacao": "Justificativa de teste.",
         "conferido_por": "Teste", "data": "2026-12-08", "metodo": "Teste automatizado"}
    e.update(over)
    return e


def test_sheets_cover_conferred_and_implemented_rules_and_are_current():
    m = _mod()
    rules = m.conference_rules(load_profile("UFMG_TCC_GRADUACAO")["rules"])
    ids = {r["id"] for r in rules}
    assert len(ids) == 24 and "UFMG-NUM-001" in ids and "UFMG-TIT-004" not in ids
    # estado em 15/12/2026, depois das regras restantes: 21 normativas ativas,
    # TIT-001/002 e EST-002 completas mas desligadas por decisão registrada
    assert len([r for r in rules if r["enabled"]]) == 21
    assert {r["id"] for r in rules if not r["enabled"] and not execution_gaps(r)} == {
        "UFMG-TIT-001", "UFMG-TIT-002", "UFMG-EST-002"}
    assert {r["id"] for r in rules if execution_gaps(r)} == set()
    sheet = m.sheet(rules)
    assert "21 ativa(s)" in sheet and "Nenhuma está ativa" not in sheet
    assert (ROOT / "documentation" / "CONFERENCIA_REGRAS.md").read_text(encoding="utf-8") == m.sheet(rules), \
        "rode scripts/conference.py ficha"
    tpl = json.loads((ROOT / "documentation" / "conferencia" / "evidencias_modelo.json").read_text(encoding="utf-8"))
    assert [e["id"] for e in tpl] == [r["id"] for r in rules]


def test_every_conference_rule_lists_false_positive_risks_and_correction_scope():
    for r in _mod().conference_rules(load_profile("UFMG_TCC_GRADUACAO")["rules"]):
        assert r.get("false_positive_risks") and r.get("correction_scope"), r["id"]
        if r["automation"] == "none":
            assert r["correction_scope"].startswith("Nenhuma"), r["id"]


def test_complete_evidence_completes_the_record_but_never_enables():
    # regra sintética incompleta e desligada: completar o registro não liga,
    # e evidência completa promove o status que estava só localizado
    from copy import deepcopy
    rule = deepcopy(_rules()["UFMG-TIT-001"])
    rule["validation"].update(status="source_located", verified_by=None)
    rule["source"].update(excerpt=None, excerpt_verified=False,
                          page_printed={"status": "pending", "value": None, "note": None},
                          page_pdf={"status": "pending", "value": None, "note": None})
    rule["normative_force_confirmed"] = False
    new, changes = _mod().apply_entry(rule, _evidence("UFMG-TIT-001"))
    assert execution_gaps(new) == [] and new["enabled"] is False
    assert new["validation"]["status"] == "human_verified"
    assert "classificação confirmada" in changes


def test_template_from_current_state_changes_nothing(tmp_path):
    m = _mod()
    rules = m.conference_rules(load_profile("UFMG_TCC_GRADUACAO")["rules"])
    f = tmp_path / "e.json"
    f.write_text(json.dumps(m.template(rules)), encoding="utf-8")
    report, ok = m.apply_file(f, write=False)
    assert ok and len(report) == 24 and all("sem mudança" in line for line in report)


def test_applying_already_registered_evidence_changes_nothing():
    """A evidência do pacote mínimo já está registrada: reaplicar é sem mudança."""
    m = _mod()
    f = ROOT / "documentation" / "conferencia" / "evidencias_pacote_minimo_2026-12-15.json"
    report, ok = m.apply_file(f, write=False)
    assert ok and len(report) == 16 and all("sem mudança" in line for line in report)


def test_classification_change_needs_authorization_and_brings_consequences():
    m = _mod()
    with pytest.raises(ValueError, match="autorizada"):
        m.apply_entry(_rules()["UFMG-PAG-002"], _evidence(classificacao="recommended"))
    new, changes = m.apply_entry(_rules()["UFMG-PAG-002"],
                                 _evidence(classificacao="recommended", mudanca_classificacao_autorizada=True))
    assert new["normative_force"] == "recommended" and new["severity"] == "attention" and new["automation"] == "assisted"
    assert any("consequência" in c for c in changes)


@pytest.mark.parametrize("over,match", [
    ({"trecho_literal": "", "trecho_conferido": True}, "trecho_conferido sem trecho"),
    ({"conferido_por": ""}, "vão juntos"),
    ({"justificativa_classificacao": ""}, "justificativa"),
])
def test_incoherent_entries_are_refused(over, match):
    from copy import deepcopy
    rule = deepcopy(_rules()["UFMG-TIP-006"])
    rule["normative_force_confirmed"] = False  # confirmar sem justificativa é recusado
    with pytest.raises(ValueError, match=match):
        _mod().apply_entry(rule, _evidence("UFMG-TIP-006", **over))


def test_invalid_page_is_refused_and_nothing_is_written(tmp_path):
    m = _mod()
    root = tmp_path / "repo"
    shutil.copytree(ROOT / "rules", root / "rules")
    before = (root / "rules/institutions/ufmg/tcc_graduacao/pagina.json").read_text(encoding="utf-8")
    f = tmp_path / "e.json"
    f.write_text(json.dumps([_evidence(), _evidence("UFMG-PAG-003", pagina_pdf={"status": "recorded", "value": "dez", "note": None})]),
                 encoding="utf-8")
    report, ok = m.apply_file(f, write=True, rules_root=root)
    assert not ok and any("RECUSADA" in line for line in report)
    assert (root / "rules/institutions/ufmg/tcc_graduacao/pagina.json").read_text(encoding="utf-8") == before


def test_written_evidence_round_trips_and_rule_stays_disabled(tmp_path):
    m = _mod()
    root = tmp_path / "repo"
    shutil.copytree(ROOT / "rules", root / "rules")
    f = tmp_path / "e.json"
    f.write_text(json.dumps([_evidence("UFMG-TIT-001")]), encoding="utf-8")
    report, ok = m.apply_file(f, write=True, rules_root=root)
    assert ok and "Nenhuma regra foi ligada nem desligada" in report[-1]
    data = json.loads((root / "rules/institutions/ufmg/tcc_graduacao/titulos.json").read_text(encoding="utf-8"))
    rule = next(r for r in data["rules"] if r["id"] == "UFMG-TIT-001")
    assert rule["enabled"] is False and rule["source"]["excerpt_verified"] is True
    assert rule["source"]["page_printed"]["value"] == 8 and rule["source"]["page_pdf"]["value"] == 10
    assert execution_gaps(rule) == []


def test_remaining_rules_evidence_is_registered_and_idempotent():
    m = _mod()
    f = ROOT / "documentation" / "conferencia" / "evidencias_regras_restantes_2026-12-15.json"
    report, ok = m.apply_file(f, write=False)
    assert ok and len(report) == 8 and all("sem mudança" in line for line in report)
