"""Execução do diagnóstico: aplica as regras ativas do perfil ao modelo do documento."""
from __future__ import annotations

from datetime import datetime, timezone

from document_analyzer.structure import DocumentModel

from .checks import CHECKS
from .verification import execution_gaps, implementation_gap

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
    if src.get("section"):
        parts.append(f"seção {src['section']}")
    parts += page_labels(src)
    if src.get("locator"):
        parts.append(src["locator"])
    return "; ".join(parts) or "fonte ainda não localizada"


def public_source(src: dict) -> dict:
    """Fonte para API, tela e relatório, sem o trecho literal.

    O trecho literal fica só na evidência interna (arquivos de regra e
    documentação de conferência), porque a licença das Diretrizes proíbe uso
    comercial. Para o usuário vão a descrição parafraseada da regra e a
    referência a seção e página."""
    return {k: v for k, v in src.items() if k not in ("excerpt", "excerpt_verified")}


PAGE_KIND = {"page_printed": "página impressa", "page_pdf": "página do PDF"}


def page_labels(src: dict) -> list[str]:
    """Só mostra página registrada, sempre dizendo se é a impressa ou a do PDF."""
    out = []
    for key, kind in PAGE_KIND.items():
        page = src.get(key) or {}
        if page.get("status") == "recorded":
            out.append(f"{kind} {page['value']}")
        elif page.get("status") == "not_applicable":
            out.append(f"{kind}: não se aplica")
    if not any((src.get(k) or {}).get("status") == "recorded" for k in PAGE_KIND):
        out.append("página ainda não registrada")
    return out


# Eixo "de onde vem a exigência" (separado da força normativa).
LAYER_LABELS = {
    "abnt_requirement": "Exigência expressa em norma ABNT",
    "ufmg_guideline": "Diretrizes gerais da UFMG (não substituem regras do curso, da unidade ou do orientador)",
    "course_unit_specific": "Instrução específica do curso, da unidade ou do orientador",
    "normaliza_technical": "Verificação técnica do NORMALIZA (não normativa)",
    "undetermined": "Origem normativa ainda não determinada",
}
TECHNICAL_CRITERION_LABEL = "Critério técnico do NORMALIZA (não é exigência da fonte)"
FORCE_LABELS = {"required": "obrigatória", "recommended": "recomendada", "conditional": "condicional", "informational": "informativa"}


def scope_label(rule: dict) -> str:
    return LAYER_LABELS.get(rule.get("normative_layer"), LAYER_LABELS["undetermined"])


def abnt_label(rule: dict) -> str:
    """Só cita norma ABNT quando a correspondência foi conferida."""
    basis = rule.get("abnt_basis") or {}
    status = basis.get("status")
    if status == "verified":
        where = "; ".join([f"seção {basis['section']}"] + page_labels(basis))
        return (f"Corresponde a {basis['norm']}:{basis['edition']} ({where}), "
                f"conferido por {basis['verified_by']} em {basis['verified_at']}")
    if status == "not_applicable":
        return "Não se aplica (verificação técnica)"
    return "Correspondência com norma ABNT não estabelecida (pendente de conferência)"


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
        # Critério único (verification.py), o mesmo do carregador; vale também
        # para perfis montados em memória, que não passam pelo carregador.
        gaps = execution_gaps(rule)
        if not rule.get("enabled") or gaps:
            missing_impl = implementation_gap(rule)
            if missing_impl:
                reason = ("Verificação não implementada no motor: a regra está cadastrada, mas não pode ser executada "
                          "nem ligada. Bloqueada até a implementação ser feita e testada.")
                rule_results.append({**base, "status": "disabled", "implemented": False, "reason": reason})
                continue
            if validation_status == "source_located":
                reason = "Regra ainda não validada por conferência humana; fonte apenas localizada."
            elif validation_status == "human_verified" and gaps:
                reason = "Conteúdo conferido por pessoa, mas o registro está incompleto: falta " + "; ".join(gaps) + "."
            elif validation_status == "auxiliary_check" and gaps:
                reason = "Bloqueada: " + "; ".join(gaps) + "."
            elif validation_status == "human_verified" and not gaps:
                reason = ("Evidência completa e conferida, mas a regra segue desligada por decisão registrada "
                          "(divergência, alcance ou aviso que não vira ocorrência). Não aplicada.")
            else:
                reason = "Regra desativada ou sem validação suficiente; não aplicada."
            rule_results.append({**base, "status": "disabled", "implemented": True, "reason": reason})
            continue
        fn = CHECKS.get(rule["check"])
        if fn is None:
            # Defesa extra: inalcançável enquanto execution_gaps exigir a implementação.
            rule_results.append({**base, "status": "not_implemented", "implemented": False})
            continue
        raw = fn(rule, model)
        base["implemented"] = True
        if raw and all(r.get("not_applicable") for r in raw):
            rule_results.append({**base, "status": "not_applicable"})
            continue
        if not raw:
            rule_results.append({**base, "status": "conform"})
            continue
        unverifiable_only = all(r.get("unverifiable") for r in raw)
        rule_results.append({**base, "status": "unverifiable" if unverifiable_only else "nonconform", "occurrences": len(raw)})
        criteria = {c["id"]: c for c in rule.get("criteria") or []}
        for r in raw:
            criterion = criteria.get(r.get("criterion"))
            technical = bool(criterion and criterion["kind"] == "technical")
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
                "source": public_source(rule["source"]),
                "source_label": source_label(rule["source"]),
                "validation_status": rule["validation"]["status"],
                "suggested_action": r["suggested_action"],
                "automation": rule["automation"] if (r.get("fix") or r.get("fix_options")) else "none",
                "fix": r.get("fix"),
                "fix_options": r.get("fix_options"),
                "normative_force": rule["normative_force"],
                "normative_force_label": "não normativa (critério técnico)" if technical else FORCE_LABELS[rule["normative_force"]],
                "scope_label": TECHNICAL_CRITERION_LABEL if technical else scope_label(rule),
                "criterion": r.get("criterion"),
                "criterion_kind": criterion["kind"] if criterion else None,
                "normative_layer": rule.get("normative_layer", "undetermined"),
                "abnt_label": abnt_label(rule),
                "rule_description": rule.get("description"),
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
        "rules_not_implemented": sum(1 for r in rule_results if r.get("implemented") is False),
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
            "text": f"{summary['rules_disabled']} regra(s) não foram aplicadas, por conferência, decisão ou implementação pendente"
                    + (f" (em {summary['rules_not_implemented']}, falta implementar a verificação)" if summary["rules_not_implemented"] else "")
                    + ". O motivo de cada uma está na lista de verificações. "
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
