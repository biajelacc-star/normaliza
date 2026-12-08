from conftest import findings


def test_long_quote_detected_by_indent_and_flagged(problem):
    (f,) = findings(problem, "UFMG-CIT-001")
    assert f["severity"] == "attention"
    assert "recuo 3 cm" in f["detected_value"]
    assert "tamanho 12" in f["detected_value"]
    assert f["fix"]["params"]["left_cm"] == 4.0


def test_long_quote_excluded_from_body_rules(problem):
    quote_idx = findings(problem, "UFMG-CIT-001")[0]["location"]["paragraphs"][0]["index"]
    for rid in ("UFMG-TIP-002", "UFMG-TIP-003", "UFMG-TIP-005"):
        for f in findings(problem, rid):
            assert quote_idx not in [p["index"] for p in f["location"]["paragraphs"]]


def test_conforming_quote(conform):
    assert findings(conform, "UFMG-CIT-001") == []
