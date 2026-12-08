from conftest import findings


def test_centered_page_field_flagged(problem):
    fs = findings(problem, "UFMG-NUM-001")
    assert any("centralizado" in f["detected_value"] for f in fs)
    assert all(f["fix"] is None for f in fs)


def test_start_page_is_declared_unverifiable(conform):
    fs = findings(conform, "UFMG-NUM-001")
    assert len(fs) == 1 and fs[0]["unverifiable"]
    status = {r["rule_id"]: r["status"] for r in conform["diagnosis"]["rule_results"]}
    assert status["UFMG-NUM-001"] == "unverifiable"
