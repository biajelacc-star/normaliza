"""Carregamento e validação do perfil e das regras (arquivos JSON versionados)."""
from __future__ import annotations

import json
from pathlib import Path

from .verification import (EXECUTABLE_STATUSES, abnt_basis_problems, criteria_problems, execution_gaps, layer_problems,
                           location_problems, open_questions_problems, status_record_gaps)

ROOT = Path(__file__).resolve().parents[2]
PROFILES_DIR = ROOT / "profiles"

REQUIRED_RULE_KEYS = {
    "id", "normative_force", "normative_force_confirmed", "normative_force_basis", "title", "description",
    "check", "expected_value", "severity", "automation", "conditions", "exceptions", "engine_behavior",
    "source", "confidence", "validation", "enabled", "normative_layer", "abnt_basis",
}
SEVERITIES = {"critical", "error", "attention", "suggestion"}
AUTOMATIONS = {"safe", "assisted", "none"}
VALIDATION_STATUSES = {"pending_source_verification", "source_located", "human_verified", "auxiliary_check"}
ENABLED_STATUSES = EXECUTABLE_STATUSES  # compatibilidade
# RULES-003: força normativa da exigência
NORMATIVE_FORCES = {"required", "recommended", "conditional", "informational"}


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
    force = rule["normative_force"]
    if force not in NORMATIVE_FORCES:
        raise RuleConfigError(f"Regra {rule['id']}: normative_force inválida {force}")
    # Recomendação e informação nunca viram erro nem correção automática sem escolha.
    if force in {"recommended", "informational"} and (rule["severity"] in {"error", "critical"} or rule["automation"] == "safe"):
        raise RuleConfigError(f"Regra {rule['id']} ({force}) não pode ser erro nem ter correção 'safe'.")
    # Requisito condicional não é erro sem confirmação da condição.
    if force == "conditional" and rule["severity"] in {"error", "critical"}:
        raise RuleConfigError(f"Regra {rule['id']} (conditional) não pode ter gravidade de erro.")

    # Origem da exigência: camada e correspondência ABNT (critério em verification.py).
    provenance = layer_problems(rule) + abnt_basis_problems(rule)
    if provenance:
        raise RuleConfigError(f"Regra {rule['id']}: origem normativa incoerente: {'; '.join(provenance)}.")
    # Localização da fonte: página impressa e do PDF separadas (critério em verification.py).
    location = location_problems(rule["source"])
    if location:
        raise RuleConfigError(f"Regra {rule['id']}: localização da fonte mal registrada: {'; '.join(location)}.")

    # Critérios internos: normativos separados dos técnicos (critério em verification.py).
    criteria = criteria_problems(rule) + open_questions_problems(rule)
    if criteria:
        raise RuleConfigError(f"Regra {rule['id']}: critérios mal declarados: {'; '.join(criteria)}.")

    # Coerência mínima por status (critério em verification.py, sem cópia local).
    status_gaps = status_record_gaps(rule)
    if status_gaps:
        if status == "auxiliary_check":
            raise RuleConfigError(f"Regra {rule['id']}: auxiliary_check só vale para verificação técnica do NORMALIZA, sem norma.")
        if status == "human_verified":
            raise RuleConfigError(f"Regra {rule['id']} marcada human_verified sem: {'; '.join(status_gaps)}.")
        raise RuleConfigError(f"Regra {rule['id']}: {status} exige a localização da fonte ({'; '.join(status_gaps)}).")
    # Princípio: só regra conferida por pessoa (ou verificação técnica auxiliar),
    # com registro completo, pode estar ativa. Critério único em verification.py,
    # o mesmo que o motor aplica.
    if rule["enabled"]:
        if status not in EXECUTABLE_STATUSES:
            raise RuleConfigError(f"Regra {rule['id']} está ativa com status {status}; só {sorted(EXECUTABLE_STATUSES)} podem ser ativados.")
        gaps = execution_gaps(rule)
        if gaps:
            raise RuleConfigError(f"Regra {rule['id']} não pode ser ativada sem: {'; '.join(gaps)}.")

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
