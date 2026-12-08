from conftest import findings


def test_long_quote_small_text_flagged(problem):
    (f,) = findings(problem, "UFMG-CIT-001")
    assert f["severity"] == "attention"
    assert "tamanho 12" in f["detected_value"] and "entrelinha" in f["detected_value"]
    assert "recuo" not in f["detected_value"]  # recuo é a regra CIT-002
    assert f["fix"] is None
    assert {o["id"]: o["fix"]["params"]["size_pt"] for o in f["fix_options"]} == {"tamanho_10": 10, "tamanho_11": 11}
    assert all(o["fix"]["action"] == "format_small_text" for o in f["fix_options"])


def test_long_quote_indent_is_a_recommendation(problem):
    (f,) = findings(problem, "UFMG-CIT-002")
    assert f["severity"] == "attention" and f["normative_force"] == "recommended"
    assert f["detected_value"] == "recuo 3 cm"
    assert f["fix"] == {"action": "set_left_indent", "params": {"paragraphs": [p["index"] for p in f["location"]["paragraphs"]], "value_cm": 4.0}}


def test_long_quote_excluded_from_body_rules(problem):
    quote_idx = findings(problem, "UFMG-CIT-001")[0]["location"]["paragraphs"][0]["index"]
    for rid in ("UFMG-TIP-002", "UFMG-TIP-003", "UFMG-TIP-005"):
        for f in findings(problem, rid):
            assert quote_idx not in [p["index"] for p in f["location"]["paragraphs"]]


def test_conforming_quote(conform):
    assert findings(conform, "UFMG-CIT-001") == []
    assert findings(conform, "UFMG-CIT-002") == []
