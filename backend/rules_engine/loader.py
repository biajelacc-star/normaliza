"""Carregamento e validação do perfil e das regras (arquivos JSON versionados)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILES_DIR = ROOT / "profiles"

REQUIRED_RULE_KEYS = {
    "id", "title", "description", "check", "expected_value", "severity", "automation",
    "conditions", "exceptions", "source", "confidence", "validation", "enabled",
}
SEVERITIES = {"critical", "error", "attention", "suggestion"}
AUTOMATIONS = {"safe", "assisted", "none"}
VALIDATION_STATUSES = {"pending_source_verification", "source_located", "human_verified", "auxiliary_check"}


class RuleConfigError(Exception):
    pass


def validate_rule(rule: dict) -> None:
    missing = REQUIRED_RULE_KEYS - rule.keys()
    if missing:
        raise RuleConfigError(f"Regra {rule.get('id')} sem campos: {sorted(missing)}")
    if rule["severity"] not in SEVERITIES:
        raise RuleConfigError(f"Regra {rule['id']}: severidade inválida {rule['severity']}")
    if rule["automation"] not in AUTOMATIONS:
        raise RuleConfigError(f"Regra {rule['id']}: automação inválida {rule['automation']}")
    status = rule["validation"].get("status")
    if status not in VALIDATION_STATUSES:
        raise RuleConfigError(f"Regra {rule['id']}: status de validação inválido {status}")
    # Princípio: regra sem fonte localizada não pode estar ativa.
    if rule["enabled"] and status == "pending_source_verification":
        raise RuleConfigError(f"Regra {rule['id']} está ativa sem fonte verificada.")
    if rule["enabled"] and status != "auxiliary_check" and not rule["source"].get("location"):
        raise RuleConfigError(f"Regra {rule['id']} está ativa sem localização da fonte.")


def list_profiles() -> list[dict]:
    out = []
    for path in sorted(PROFILES_DIR.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        out.append({k: data[k] for k in ("id", "name", "version", "institution", "level", "document_type", "normalization_style")})
    return out


def load_profile(profile_id: str) -> dict:
    for path in PROFILES_DIR.glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data["id"] == profile_id:
            rules = []
            ids = set()
            for rel in data["rule_files"]:
                block = json.loads((ROOT / rel).read_text(encoding="utf-8"))
                for rule in block["rules"]:
                    validate_rule(rule)
                    if rule["id"] in ids:
                        raise RuleConfigError(f"ID de regra duplicado: {rule['id']}")
                    ids.add(rule["id"])
                    rule = dict(rule, category=block["category"], category_label=block["category_label"], rule_file=rel)
                    rules.append(rule)
            data = dict(data, rules=rules)
            return data
    raise RuleConfigError(f"Perfil não encontrado: {profile_id}")
