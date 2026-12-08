from conftest import findings


def test_reference_layout_flagged(problem):
    (f,) = findings(problem, "UFMG-REF-001")
    assert f["affected_count"] == 2
    assert "justificado" in f["detected_value"]
    assert all(p["excerpt"].startswith(("BARTHES", "SOUZA")) for p in f["location"]["paragraphs"])


def test_reference_layout_conform(conform):
    assert findings(conform, "UFMG-REF-001") == []
