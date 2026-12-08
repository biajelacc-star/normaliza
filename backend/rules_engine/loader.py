"""Carregamento e validação do perfil e das regras (arquivos JSON versionados)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILES_DIR = ROOT / "profiles"

REQUIRED_RULE_KEYS = {
    "id", "normative_force", "normative_force_confirmed", "normative_force_basis", "title", "description",
    "check", "expected_value", "severity", "automation", "conditions", "exceptions", "engine_behavior",
    "source", "confidence", "validation", "enabled",
}
SEVERITIES = {"critical", "error", "attention", "suggestion"}
AUTOMATIONS = {"safe", "assisted", "none"}
VALIDATION_STATUSES = {"pending_source_verification", "source_located", "human_verified", "auxiliary_check"}
ENABLED_STATUSES = {"human_verified", "auxiliary_check"}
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
    src = rule["source"] or {}
    validation = rule["validation"]

    # auxiliary_check é só para verificações técnicas do próprio NORMALIZA,
    # nunca para afirmações ABNT/institucionais.
    if status == "auxiliary_check" and (src.get("institution") != "NORMALIZA" or src.get("norm")):
        raise RuleConfigError(f"Regra {rule['id']}: auxiliary_check só vale para verificação técnica do NORMALIZA, sem norma.")
    # Conferência humana exige localização precisa, data e registro de como foi feita.
    if status == "human_verified":
        missing = [k for k, v in (("source.location", src.get("location")), ("validation.last_verified_at", validation.get("last_verified_at")), ("validation.method", validation.get("method"))) if not v]
        if missing:
            raise RuleConfigError(f"Regra {rule['id']} marcada human_verified sem: {', '.join(missing)}.")
    if status == "source_located" and not src.get("location"):
        raise RuleConfigError(f"Regra {rule['id']}: source_located exige a localização da fonte.")
    # Princípio: só regra conferida por pessoa (ou verificação técnica auxiliar) pode estar ativa.
    if rule["enabled"] and status not in ENABLED_STATUSES:
        raise RuleConfigError(f"Regra {rule['id']} está ativa com status {status}; só {sorted(ENABLED_STATUSES)} podem ser ativados.")
    # Registro completo da conferência para ativar regra normativa:
    # trecho literal conferido, página e seção, classificação confirmada e quem conferiu.
    if rule["enabled"] and status == "human_verified":
        gaps = []
        if not (src.get("excerpt") or "").strip():
            gaps.append("trecho literal da fonte (source.excerpt)")
        if src.get("excerpt_verified") is not True:
            gaps.append("conferência literal do trecho (source.excerpt_verified)")
        if not src.get("page") or not src.get("section"):
            gaps.append("página e seção (source.page, source.section)")
        if rule["normative_force_confirmed"] is not True:
            gaps.append("classificação normativa confirmada (normative_force_confirmed)")
        if not validation.get("verified_by"):
            gaps.append("quem conferiu (validation.verified_by)")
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
