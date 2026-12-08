"""Execução do diagnóstico: aplica as regras ativas do perfil ao modelo do documento."""
from __future__ import annotations

from datetime import datetime, timezone

from document_analyzer.structure import DocumentModel

from .checks import CHECKS

SEVERITY_ORDER = {"critical": 0, "error": 1, "attention": 2, "suggestion": 3}


def source_label(src: dict) -> str:
    parts = []
    if src.get("institution") and src.get("document"):
        doc = src["document"]
        if src.get("edition"):
            doc += f", {src['edition']}. ed."
        if src.get("year"):
            doc += f", {src['year']}"
        parts.append(f"{src['institution']} — {doc}")
    if src.get("location"):
        parts.append(src["location"])
    if src.get("norm"):
        parts.append(f"base: {src['norm']}")
    return "; ".join(parts)


SCOPE_LABELS = {
    "UFMG": "Diretrizes gerais da UFMG (não substituem regras do curso, da unidade ou do orientador)",
    "ABNT": "Norma ABNT",
    "NORMALIZA": "Verificação técnica do NORMALIZA (não normativa)",
}
FORCE_LABELS = {"required": "obrigatória", "recommended": "recomendada", "conditional": "condicional", "informational": "informativa"}


def scope_label(src: dict) -> str:
    return SCOPE_LABELS.get(src.get("institution"), f"Fonte: {src.get('institution') or 'não informada'}")


def verification_gaps(rule: dict) -> list[str]:
    """O que falta no registro de conferência para uma regra human_verified rodar.
    Mesmo critério do carregador; repetido aqui porque o motor pode receber
    perfis montados em memória."""
    src, val = rule.get("source") or {}, rule.get("validation") or {}
    gaps = []
    if not (src.get("excerpt") or "").strip() or src.get("excerpt_verified") is not True:
        gaps.append("trecho literal conferido")
    if not src.get("page") or not src.get("section"):
        gaps.append("página e seção")
    if rule.get("normative_force_confirmed") is not True:
        gaps.append("classificação normativa confirmada")
    if not val.get("verified_by"):
        gaps.append("quem conferiu")
    return gaps


def diagnose(model: DocumentModel, profile: dict) -> dict:
    findings = []
    rule_results = []
    for rule in profile["rules"]:
        base = {"rule_id": rule["id"], "title": rule["title"], "category_label": rule["category_label"], "validation_status": rule["validation"]["status"]}
        validation_status = rule["validation"]["status"]
        # "source_located" significa que a fonte foi encontrada, não que a regra
        # foi conferida por uma pessoa. Somente regras human_verified podem gerar
        # não conformidades ou correções normativas. auxiliary_check é reservado
        # a verificações técnicas próprias do NORMALIZA, não a afirmações ABNT.
        record_gaps = verification_gaps(rule) if validation_status == "human_verified" else []
        if not rule["enabled"] or validation_status not in {"human_verified", "auxiliary_check"} or record_gaps:
            if validation_status == "source_located":
                reason = "Regra ainda não validada por conferência humana; fonte apenas localizada."
            elif record_gaps:
                reason = "Conteúdo conferido por pessoa, mas o registro está incompleto: falta " + "; ".join(record_gaps) + "."
            else:
                reason = "Regra desativada ou sem validação suficiente; não aplicada."
            rule_results.append({**base, "status": "disabled", "reason": reason})
            continue
        fn = CHECKS.get(rule["check"])
        if fn is None:
            rule_results.append({**base, "status": "not_implemented"})
            continue
        raw = fn(rule, model)
        if raw and all(r.get("not_applicable") for r in raw):
            rule_results.append({**base, "status": "not_applicable"})
            continue
        if not raw:
            rule_results.append({**base, "status": "conform"})
            continue
        unverifiable_only = all(r.get("unverifiable") for r in raw)
        rule_results.append({**base, "status": "unverifiable" if unverifiable_only else "nonconform", "occurrences": len(raw)})
        for r in raw:
            findings.append({
                "rule_id": rule["id"],
                "rule_title": rule["title"],
                "category": rule["category"],
                "category_label": rule["category_label"],
                "severity": r.get("severity", rule["severity"]),
                "confidence": r.get("confidence") or rule["confidence"],
                "location": r["locations"],
                "affected_count": _count(r["locations"]),
                "detected_value": r["detected"],
                "expected_value": r["expected"],
                "explanation": r["explanation"],
                "source": rule["source"],
                "source_label": source_label(rule["source"]),
                "validation_status": rule["validation"]["status"],
                "suggested_action": r["suggested_action"],
                "automation": rule["automation"] if (r.get("fix") or r.get("fix_options")) else "none",
                "fix": r.get("fix"),
                "fix_options": r.get("fix_options"),
                "normative_force": rule["normative_force"],
                "normative_force_label": FORCE_LABELS[rule["normative_force"]],
                "scope_label": scope_label(rule["source"]),
                "source_excerpt": rule["source"].get("excerpt"),
                "engine_behavior": rule.get("engine_behavior"),
                "unverifiable": bool(r.get("unverifiable")),
                "status": "pending",
            })
    findings.sort(key=lambda f: (SEVERITY_ORDER[f["severity"]], f["rule_id"]))
    for i, f in enumerate(findings, 1):
        f["id"] = f"finding_{i:04d}"

    by_sev = {k: 0 for k in SEVERITY_ORDER}
    for f in findings:
        if not f["unverifiable"]:
            by_sev[f["severity"]] += 1
    statuses = [r["status"] for r in rule_results]
    summary = {
        "rules_total": len(rule_results),
        "rules_evaluated": sum(s in ("conform", "nonconform", "unverifiable") for s in statuses),
        "rules_conform": statuses.count("conform"),
        "rules_nonconform": statuses.count("nonconform"),
        "rules_unverifiable": statuses.count("unverifiable"),
        "rules_not_applicable": statuses.count("not_applicable"),
        "rules_disabled": statuses.count("disabled"),
        "findings_by_severity": by_sev,
        "findings_unverifiable": sum(f["unverifiable"] for f in findings),
        "auto_fixable": sum(1 for f in findings if f["fix"] or f["fix_options"]),
        "note": "Contagens de regras, não nota de aprovação. Regras desativadas e itens não verificáveis não entram como conformidade.",
    }
    notices = []
    if profile.get("scope_notice"):
        notices.append({"kind": "scope", "text": profile["scope_notice"]})
    if summary["rules_disabled"]:
        notices.append({
            "kind": "verification",
            "text": f"{summary['rules_disabled']} regra(s) aguardam conferência humana da fonte e não foram aplicadas. "
                    "A ausência de ocorrências nessas regras não significa conformidade.",
        })
    return {
        "notices": notices,
        "profile_id": profile["id"],
        "profile_version": profile["version"],
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": summary,
        "rule_results": rule_results,
        "findings": findings,
    }


def _count(loc: dict) -> int:
    for key in ("paragraphs", "sections", "footnotes", "headers"):
        if key in loc:
            return len(loc[key])
    return 1
