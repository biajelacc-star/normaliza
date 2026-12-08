from conftest import findings


def test_primary_heading_issues(problem):
    fs = findings(problem, "UFMG-TIT-001")
    by_text = {p["excerpt"]: f["detected_value"] for f in fs for p in f["location"]["paragraphs"]}
    assert "sem caixa alta" in by_text["1 Introdução"]
    assert "tamanho 14" in by_text["REFERÊNCIAS"]


def test_pretextual_titles_not_evaluated(problem):
    texts = [p["excerpt"] for f in findings(problem, "UFMG-TIT-001") for p in f["location"]["paragraphs"]]
    assert "RESUMO" not in texts


def test_secondary_heading_bold_flagged_and_case_only_signalled(problem):
    (f,) = findings(problem, "UFMG-TIT-002")
    assert "em negrito" in f["detected_value"]
    (case,) = findings(problem, "UFMG-TIT-003")
    assert case["fix"] is None and case["severity"] == "attention"


def test_disabled_rule_never_produces_findings(problem):
    from copy import deepcopy

    from document_analyzer.structure import analyze
    from document_processor.ooxml import DocxPackage
    from rules_engine.engine import diagnose
    from rules_engine.loader import load_profile

    profile = deepcopy(load_profile("UFMG_TCC_GRADUACAO"))
    rule = next(r for r in profile["rules"] if r["id"] == "UFMG-TIT-004")
    rule["enabled"] = False
    rule["validation"]["status"] = "pending_source_verification"
    from conftest import build_problem_tcc

    res = diagnose(analyze(DocxPackage.from_bytes(build_problem_tcc())), profile)
    assert not [f for f in res["findings"] if f["rule_id"] == "UFMG-TIT-004"]
    assert {r["rule_id"]: r["status"] for r in res["rule_results"]}["UFMG-TIT-004"] == "disabled"


def test_conforming_headings(conform):
    for rid in ("UFMG-TIT-001", "UFMG-TIT-002", "UFMG-TIT-003"):
        assert findings(conform, rid) == []
