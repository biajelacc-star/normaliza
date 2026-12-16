from conftest import findings


def test_primary_heading_issues(problem):
    fs = findings(problem, "UFMG-TIT-001")
    by_text = {p["excerpt"]: f["detected_value"] for f in fs for p in f["location"]["paragraphs"]}
    assert "sem caixa alta" in by_text["1 Introdução"]
    # o tamanho do título não foi confirmado na conferência: não é exigido
    assert all("tamanho" not in v for v in by_text.values())


def test_pretextual_titles_not_evaluated(problem):
    texts = [p["excerpt"] for f in findings(problem, "UFMG-TIT-001") for p in f["location"]["paragraphs"]]
    assert "RESUMO" not in texts
    # sem indicativo numérico fica fora de TIT-001, mesmo pós-textual
    assert not any("REFER" in t.upper() for t in texts)


def test_secondary_heading_bold_flagged_and_case_only_signalled(problem):
    (f,) = findings(problem, "UFMG-TIT-002")
    assert "em negrito" in f["detected_value"]
    # divergência Figura 1 versus texto: atenção, nunca erro, sem correção
    assert f["severity"] == "attention" and f["fix"] is None
    assert "Figura 1" in f["explanation"]
    (case,) = findings(problem, "UFMG-TIT-003")
    assert case["fix"] is None and case["severity"] == "attention"


def test_disabled_rule_never_produces_findings(problem):
    assert findings(problem, "UFMG-TIT-004") == []
    status = {r["rule_id"]: r["status"] for r in problem["diagnosis"]["rule_results"]}
    assert status["UFMG-TIT-004"] == "disabled"


def test_conforming_headings(conform):
    for rid in ("UFMG-TIT-001", "UFMG-TIT-002", "UFMG-TIT-003"):
        assert findings(conform, rid) == []
