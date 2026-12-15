"""Pendências documentais (EST-001, TIT-001, EST-002): registradas, sem
mudança de classificação, e leitura automatizada nunca tratada como conferência."""
from copy import deepcopy

import pytest

from rules_engine.loader import RuleConfigError, load_profile, validate_rule


def _rules():
    return {r["id"]: r for r in load_profile("UFMG_TCC_GRADUACAO")["rules"]}


def test_est001_classification_confirmed_and_active_as_informational():
    r = _rules()["UFMG-EST-001"]
    assert (r["normative_force"], r["normative_force_confirmed"], r["validation"]["status"], r["enabled"],
            r["normative_layer"]) == ("informational", True, "human_verified", True, "ufmg_guideline")
    assert any("não é comprovada" in q for q in r["open_questions"])


def test_tit001_scope_unchanged_and_blocked_with_pending_question():
    r = _rules()["UFMG-TIT-001"]
    assert r["conditions"]["regions"] == ["textual", "posttextual"] and r["conditions"]["heading_levels"] == [1]
    # evidência literal registrada em 15/12/2026, mas a regra continua
    # desligada: alcance pendente e divergência texto × modelo
    assert r["enabled"] is False and r["source"]["excerpt"] and r["source"]["excerpt_verified"] is True
    assert r["source"]["page_printed"]["value"] == 8 and r["source"]["page_pdf"]["value"] == 9
    assert any("sem indicativo numérico" in q for q in r["open_questions"])


def test_est002_conferred_but_disabled_by_decision(problem):
    r = _rules()["UFMG-EST-002"]
    assert r["enabled"] is False and r["validation"]["status"] == "human_verified"
    assert "normas vigentes nos cursos" in r["description"]
    (f,) = [f for f in problem["diagnosis"]["findings"] if f["rule_id"] == "UFMG-EST-002"]  # só na simulação
    assert "obrigatória para teses e dissertações" in f["explanation"]
    assert "não aponta ausência como erro" in f["explanation"]


def test_automated_reading_is_never_presented_as_confirmed():
    for rid, r in _rules().items():
        texts = [r["description"], *(r.get("open_questions") or [])]
        texts += [r["source"][k]["note"] or "" for k in ("page_printed", "page_pdf")]
        for t in texts:
            if "leitura automatizada" in t.lower():
                assert "não conferid" in t.lower(), (rid, t)


def test_open_questions_must_be_a_list_of_texts():
    rule = deepcopy(_rules()["UFMG-TIT-001"])
    rule["open_questions"] = "texto solto"
    with pytest.raises(RuleConfigError, match="open_questions"):
        validate_rule(rule)


def test_est001_marker_detection_is_technical_and_does_not_prove_absence(tmp_path):
    import io

    from docx import Document

    from conftest import analyze_simulated

    doc = Document()
    doc.add_paragraph("Texto sem títulos marcados.")
    buf = io.BytesIO()
    doc.save(buf)
    (f,) = [x for x in analyze_simulated("t.docx", buf.getvalue())["diagnosis"]["findings"] if x["rule_id"] == "UFMG-EST-001"]
    assert f["criterion"] == "marcadores" and f["criterion_kind"] == "technical" and f["severity"] == "suggestion"
    assert "não prova que os elementos faltam" in f["explanation"]
    crit = {c["id"]: c for c in _rules()["UFMG-EST-001"]["criteria"]}
    assert crit["presenca_elementos"]["kind"] == "normative" and crit["presenca_elementos"]["implemented"] is False


def test_no_rule_text_attributes_an_abnt_norm_without_verified_evidence():
    """REF-001 citava 'NBR 6023:2025' na descrição; nenhuma regra pode citar NBR fora de abnt_basis conferido."""
    for rid, r in _rules().items():
        if r["abnt_basis"]["status"] == "verified":
            continue
        text = " ".join([r["title"], r["description"], r["engine_behavior"], *r["exceptions"], r["normative_force_basis"]])
        assert "NBR" not in text, rid


def test_title_rules_preserve_the_text_versus_model_divergence():
    for rid in ("UFMG-TIT-001", "UFMG-TIT-002"):
        r = _rules()[rid]
        assert any("representação gráfica" in q and "nenhuma solução normativa" in q for q in r["open_questions"]), rid
        # registro completo não basta: a divergência mantém as duas desligadas
        assert r["enabled"] is False and r["source"]["excerpt_verified"] is True
