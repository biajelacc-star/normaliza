from conftest import findings


def test_letter_paper_flagged_only_for_portrait_sections(problem):
    (f,) = findings(problem, "UFMG-PAG-001")
    assert f["severity"] == "error"
    assert f["location"]["sections"] == [1, 3]  # seção 2 é paisagem
    assert f["fix"]["params"]["sections"] == [0, 2]


def test_each_margin_reported_with_expected_value(problem):
    expected = {"UFMG-PAG-002": "3 cm", "UFMG-PAG-003": "3 cm", "UFMG-PAG-004": "2 cm", "UFMG-PAG-005": "2 cm"}
    for rule_id, exp in expected.items():
        (f,) = findings(problem, rule_id)
        assert f["detected_value"] == "2,5 cm"
        assert f["expected_value"] == exp
        assert f["automation"] == "safe"
        assert "seção 2.2" in f["source_label"]


def test_landscape_is_attention_without_fix(problem):
    (f,) = findings(problem, "UFMG-PAG-006")
    assert f["severity"] == "attention"
    assert f["fix"] is None
    assert f["location"]["sections"] == [2]


def test_conforming_document_has_no_page_findings(conform):
    for rule_id in ("UFMG-PAG-001", "UFMG-PAG-002", "UFMG-PAG-003", "UFMG-PAG-004", "UFMG-PAG-005", "UFMG-PAG-006", "UFMG-PAG-007"):
        assert findings(conform, rule_id) == []
