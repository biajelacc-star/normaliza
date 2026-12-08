"""Regras sem conferência humana não podem produzir achados normativos."""
from rules_engine.engine import diagnose


def test_source_located_rule_is_not_executed():
    profile = {
        "id": "TEST_PROFILE",
        "version": "test",
        "rules": [{
            "id": "TEST-RULE",
            "title": "Regra ainda não conferida",
            "category_label": "Teste",
            "validation": {"status": "source_located"},
            "enabled": True,
            "check": "page.size",
            "severity": "error",
            "confidence": "high",
            "source": {"institution": "Teste", "document": "Fonte", "location": "p. 1"},
            "automation": "safe",
        }],
    }

    result = diagnose(model=None, profile=profile)

    assert result["findings"] == []
    assert result["rule_results"][0]["status"] == "disabled"
    assert "conferência humana" in result["rule_results"][0]["reason"]
    assert result["summary"]["rules_disabled"] == 1
