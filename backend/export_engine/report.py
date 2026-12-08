"""Relatório de conformidade em Markdown (legível e versionável)."""
from __future__ import annotations

CONF_LABEL = {"high": "alta", "medium": "média", "low": "baixa"}
SEV_LABEL = {"critical": "Crítico", "error": "Erro", "attention": "Atenção", "suggestion": "Sugestão"}
STATUS_LABEL = {
    "conform": "Conforme", "nonconform": "Com ocorrências", "unverifiable": "Não verificável automaticamente",
    "not_applicable": "Não se aplica", "disabled": "Não aplicada (aguarda conferência humana da fonte)", "not_implemented": "Não implementada",
}
VALIDATION_LABEL = {
    "source_located": "fonte localizada, ainda sem conferência humana",
    "human_verified": "conferida por pessoa",
    "pending_source_verification": "fonte pendente",
    "auxiliary_check": "verificação técnica auxiliar",
}


def _loc(loc: dict) -> str:
    if "sections" in loc:
        return "seções " + ", ".join(map(str, loc["sections"]))
    if "paragraphs" in loc:
        items = loc["paragraphs"]
        head = "; ".join(f"§{p['index']} \"{p['excerpt']}\"" for p in items[:5])
        more = f" (+{len(items) - 5})" if len(items) > 5 else ""
        return f"{len(items)} parágrafo(s): {head}{more}"
    if "footnotes" in loc:
        return f"{len(loc['footnotes'])} nota(s) de rodapé"
    if "headers" in loc:
        return "cabeçalho(s): " + ", ".join(loc["headers"])
    return "documento inteiro"


def build_markdown(meta: dict, structure: dict, diagnosis: dict, revision: dict | None = None) -> str:
    s = diagnosis["summary"]
    L = []
    L.append("# NORMALIZA — Relatório de revisão técnica\n")
    L.append(f"**Arquivo:** {meta['filename']}  ")
    L.append(f"**Perfil:** {diagnosis['profile_id']} (v{diagnosis['profile_version']})  ")
    L.append(f"**Gerado em:** {diagnosis['generated_at']}  ")
    L.append(f"**SHA-256 do original:** `{meta['sha256']}`\n")
    L.append("> Este relatório é uma revisão técnica assistida. Não equivale a aprovação pela universidade, pelo curso ou pelo orientador.\n")
    for n in diagnosis.get("notices", []):
        L.append(f"> **Atenção:** {n['text']}\n")

    L.append("## Resumo\n")
    L.append("| Indicador | Quantidade |\n|---|---|")
    rows = [
        ("Regras no perfil", s["rules_total"]), ("Regras avaliadas", s["rules_evaluated"]),
        ("Regras conformes", s["rules_conform"]), ("Regras com ocorrências", s["rules_nonconform"]),
        ("Regras não verificáveis automaticamente", s["rules_unverifiable"]),
        ("Regras não aplicáveis", s["rules_not_applicable"]), ("Regras não aplicadas (aguardam conferência humana)", s["rules_disabled"]),
        ("Erros", s["findings_by_severity"]["error"]), ("Atenções", s["findings_by_severity"]["attention"]),
        ("Sugestões", s["findings_by_severity"]["suggestion"]), ("Ocorrências com correção automática", s["auto_fixable"]),
    ]
    L += [f"| {a} | {b} |" for a, b in rows]
    L.append(f"\n_{s['note']}_\n")

    inv = structure["inventory"]
    L.append("## Estrutura identificada\n")
    L.append(
        f"{inv['paragraphs']} parágrafos, {inv['tables']} tabelas, {inv['images']} imagens, {inv['footnotes']} notas de rodapé, "
        f"{inv['hyperlinks']} hyperlinks, {inv['fields']} campos, {inv['sections']} seções, {inv['headers']} cabeçalhos.\n"
    )
    lm = structure["landmarks"]
    L.append(f"Marcos: INTRODUÇÃO {'§' + str(lm['introducao']) if lm['introducao'] is not None else 'não encontrada'}; "
             f"REFERÊNCIAS {'§' + str(lm['referencias']) if lm['referencias'] is not None else 'não encontradas'}.\n")

    L.append("## Ocorrências\n")
    if not diagnosis["findings"]:
        L.append("Nenhuma ocorrência nas regras ativas.\n")
    for f in diagnosis["findings"]:
        L.append(f"### {f['id']} · {SEV_LABEL[f['severity']]} · {f['rule_id']} — {f['rule_title']}\n")
        L.append(f"- **Encontrado:** {f['detected_value']}")
        L.append(f"- **Esperado:** {f['expected_value']}")
        L.append(f"- **Onde:** {_loc(f['location'])}")
        L.append(f"- **Explicação:** {f['explanation']}")
        L.append(f"- **Fonte:** {f['source_label']} ({VALIDATION_LABEL.get(f['validation_status'], f['validation_status'])})")
        if f.get("source_excerpt"):
            L.append(f"- **Trecho da fonte:** \u201c{f['source_excerpt']}\u201d")
        if f.get("engine_behavior"):
            L.append(f"- **Como o sistema verifica:** {f['engine_behavior']}")
        if f.get("scope_label"):
            L.append(f"- **Abrangência:** {f['scope_label']}; exigência {f.get('normative_force_label', '')}")
        if f.get("abnt_label"):
            L.append(f"- **Norma ABNT:** {f['abnt_label']}")
        L.append(f"- **Confiança:** {CONF_LABEL.get(f['confidence'], f['confidence'])}")
        L.append(f"- **Ação sugerida:** {f['suggested_action']}")
        if f.get("fix_options"):
            L.append("- **Correção:** escolha necessária entre " + "; ".join(o["label"] for o in f["fix_options"]) + "\n")
        else:
            L.append(f"- **Correção automática:** {'sim (' + f['automation'] + ')' if f['fix'] else 'não, ação manual'}\n")

    L.append("## Situação de cada regra\n")
    L.append("| Regra | Título | Situação | Validação da fonte |\n|---|---|---|---|")
    for r in diagnosis["rule_results"]:
        L.append(f"| {r['rule_id']} | {r['title']} | {STATUS_LABEL.get(r['status'], r['status'])} | {VALIDATION_LABEL.get(r['validation_status'], r['validation_status'])} |")
    L.append("")

    if revision:
        L.append("## Correções aplicadas\n")
        for c in revision["changelog"]:
            L.append(f"- **{c['finding_id']}** ({c['rule_id']}): {c['before']} → {c['after']} · {len(c['targets'])} alvo(s) · fonte: {c['source']}")
            for sk in c.get("skipped", []):
                L.append(f"  - ⚠ não aplicada ao §{sk['paragraph']}: {sk['reason']}")
        pend = [f for f in diagnosis["findings"] if f["id"] not in {c["finding_id"] for c in revision["changelog"]}]
        L.append("\n## Pendências não resolvidas\n")
        L += [f"- {f['id']} · {SEV_LABEL[f['severity']]} · {f['rule_title']}: {f['suggested_action']}" for f in pend] or ["Nenhuma."]
        L.append("\n## Integridade da cópia corrigida\n")
        for c in revision["integrity"]["checks"]:
            L.append(f"- {'✔' if c['ok'] else '✘'} {c['name']}{(' — ' + c['detail']) if c['detail'] else ''}")
        rd = revision.get("render")
        if rd:
            if rd.get("ok") is None:
                L.append(f"- ⚠ {rd.get('note', 'PDF não conferido.')}")
            for c in rd.get("checks", []):
                L.append(f"- {'✔' if c['ok'] else '✘'} {c['name']}{(' — ' + c['detail']) if c['detail'] else ''}")
            if rd.get("ok") and not rd.get("network_isolated"):
                L.append("- ⚠ Renderização sem isolamento de rede neste servidor.")
        L.append("")
    return "\n".join(L)
