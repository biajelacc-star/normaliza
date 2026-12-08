"""A extensão de curso existe, mas não pode entrar em vigor sem fonte."""
import json

from rules_engine.loader import PROFILES_DIR, ROOT, list_profiles, validate_rule


def test_design_moda_extension_is_disabled_and_not_listed():
    ext = json.loads((PROFILES_DIR / "extensions" / "ufmg_eba_design_moda.json").read_text(encoding="utf-8"))
    assert ext["enabled"] is False and ext["extends"] == "UFMG_TCC_GRADUACAO"
    assert "UFMG_EBA_DESIGN_MODA" not in {p["id"] for p in list_profiles()}
    for rel in ext["rule_files"]:
        for rule in json.loads((ROOT / rel).read_text(encoding="utf-8"))["rules"]:
            validate_rule(rule)
            assert rule["enabled"] is False
            assert rule["validation"]["status"] == "pending_source_verification"
