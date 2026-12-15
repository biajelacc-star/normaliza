"""Conferência normativa: fichas para aprovação e aplicação das evidências.

    python3 scripts/conference.py ficha
        Gera documentation/CONFERENCIA_REGRAS.md (fichas das regras com conteúdo
        conferido e verificação implementada) e o modelo
        documentation/conferencia/evidencias_modelo.json.

    python3 scripts/conference.py aplicar EVIDENCIAS.json [--gravar]
        Confere as evidências preenchidas e mostra o que mudaria em cada regra.
        Só grava nos arquivos de regra com --gravar. NUNCA liga nem desliga uma
        regra (enabled é preservado como está): ativar é decisão separada, com
        autorização.

Regras de aplicação:
- só campos preenchidos são aplicados (trecho, páginas, seção, conferência);
- evidência igual à já registrada não conta como mudança (idempotente): aplicar
  o modelo gerado a partir do estado atual não muda nada;
- número de página só com status "recorded"; "not_applicable"/"unavailable" exigem nota;
- mudar a classificação exige "mudanca_classificacao_autorizada": true e justificativa;
  as consequências obrigatórias (recomendação não pode ser Erro nem correção segura)
  são aplicadas e listadas;
- cada regra resultante passa pela mesma validação do carregador; se falhar, nada é gravado.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import OrderedDict
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from rules_engine.loader import RuleConfigError, load_profile, validate_rule  # noqa: E402
from rules_engine.verification import execution_gaps, is_implemented  # noqa: E402

PROFILE = "UFMG_TCC_GRADUACAO"
FORCE = {"required": "obrigatória", "recommended": "recomendada", "conditional": "condicional", "informational": "informativa"}
SEV = {"critical": "Crítico", "error": "Erro", "attention": "Atenção", "suggestion": "Sugestão"}
AUTO = {"safe": "segura (pode entrar no lote de seguras)", "assisted": "assistida (só por escolha na ocorrência)", "none": "nenhuma"}
PAGE_LABEL = {"recorded": "", "not_applicable": "não se aplica", "unavailable": "indisponível", "pending": "pendente"}


def conference_rules(rules: list[dict]) -> list[dict]:
    """Regras com conteúdo conferido por pessoa e verificação implementada."""
    return [r for r in rules if r["validation"]["status"] == "human_verified" and is_implemented(r)]


def _page(p: dict) -> str:
    return str(p["value"]) if p["status"] == "recorded" else PAGE_LABEL[p["status"]]


def sheet(rules: list[dict]) -> str:
    active = [r for r in rules if r["enabled"]]
    complete_disabled = [r for r in rules if not r["enabled"] and not execution_gaps(r)]
    incomplete = [r for r in rules if execution_gaps(r)]
    L = [
        "# Conferência normativa: fichas para aprovação",
        "",
        "Gerado por `scripts/conference.py ficha` a partir dos arquivos de regra. Não edite à mão.",
        "",
        f"{len(rules)} regras com conteúdo conferido por pessoa (Diretrizes UFMG, 3. ed., 2025) e verificação "
        f"implementada: {len(active)} ativa(s) ({', '.join(r['id'] for r in active) or 'nenhuma'}), "
        f"{len(complete_disabled)} com registro completo mas desligada(s) "
        f"({', '.join(r['id'] for r in complete_disabled) or 'nenhuma'}) e {len(incomplete)} com registro incompleto "
        f"({', '.join(r['id'] for r in incomplete) or 'nenhuma'}). O estado de cada uma está na ficha dela, abaixo.",
        "",
        "**Como aprovar:** preencha `documentation/conferencia/evidencias_modelo.json` (uma entrada por regra) copiando o trecho "
        "da fonte. Depois rode `python3 scripts/conference.py aplicar documentation/conferencia/evidencias_modelo.json` para ver o "
        "resultado e, se estiver certo, repita com `--gravar`. Aplicar evidência não liga nem desliga regra alguma; "
        "ligar cada uma é uma autorização separada.",
        "",
        "Sobre o trecho literal: registre só a frase que fundamenta a regra, com a citação da fonte, e não páginas inteiras.",
        "",
        "## Quadro",
        "",
        "| ID | Regra | Estado | Classificação atual | Gravidade | Correção | Falta |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rules:
        gaps = execution_gaps(r)
        L.append(f"| {r['id']} | {r['title']} | {'ativa' if r['enabled'] else 'desligada'} | {FORCE[r['normative_force']]}"
                 f"{'' if r['normative_force_confirmed'] else ' (provisória)'} | {SEV[r['severity']]} | {r['automation']} | "
                 f"{len(gaps)} item(ns) |")
    L.append("")
    for r in rules:
        src = r["source"]
        pp, pd = src["page_printed"], src["page_pdf"]
        notes = [n for n in dict.fromkeys([pp.get("note"), pd.get("note")]) if n]
        L += [
            f"## {r['id']} — {r['title']}",
            "",
            f"- **Texto da regra cadastrada:** {r['description']}",
            f"- **Trecho literal da fonte:** {('“' + src['excerpt'] + '”' + (' (conferido)' if src['excerpt_verified'] else ' (não conferido)')) if src.get('excerpt') else '**pendente**: copiar da seção ' + str(src.get('section'))}",
            f"- **Página impressa:** {_page(pp)}",
            f"- **Página do PDF:** {_page(pd)}" + ("".join(f" — Nota: {n}" for n in notes)),
            f"- **Seção:** {src.get('section') or 'não registrada'} — {src.get('document')}, {src.get('edition')}. ed., {src.get('year')}",
            f"- **Classificação proposta:** {FORCE[r['normative_force']]}"
            f" ({'confirmada' if r['normative_force_confirmed'] else 'provisória, confirmar'})",
            f"- **Justificativa:** {r['normative_force_basis']}",
            f"- **Comportamento esperado no sistema:** {r['engine_behavior']} Gravidade: {SEV[r['severity']]}.",
            "- **Riscos de falso positivo:**",
            *[f"  - {x}" for x in r.get("false_positive_risks") or ["não levantados"]],
            f"- **Correção permitida:** {r.get('correction_scope') or AUTO[r['automation']]}",
        ]
        if r.get("open_questions"):
            L += ["- **Pendências registradas:**", *[f"  - {q}" for q in r["open_questions"]]]
        gaps = execution_gaps(r)
        if r["enabled"]:
            state = "ativa, com registro completo" if not gaps else "ativa, mas com registro incompleto: " + "; ".join(gaps)
        elif gaps:
            state = "desligada; falta para poder ativar: " + "; ".join(gaps)
        else:
            state = ("desligada, com registro completo; ativação depende de autorização separada"
                     + (" e da resolução das pendências registradas acima" if r.get("open_questions") else ""))
        L += [f"- **Estado:** {state}.", ""]
    return "\n".join(L)


def template(rules: list[dict]) -> list[dict]:
    out = []
    for r in rules:
        src = r["source"]
        out.append(OrderedDict(
            id=r["id"],
            titulo=r["title"],
            trecho_literal=src.get("excerpt") or "",
            trecho_conferido=bool(src.get("excerpt_verified")),
            secao=src.get("section") or "",
            pagina_impressa=dict(src["page_printed"]),
            pagina_pdf=dict(src["page_pdf"]),
            classificacao=r["normative_force"],
            classificacao_confirmada=bool(r["normative_force_confirmed"]),
            mudanca_classificacao_autorizada=False,
            justificativa_classificacao=r.get("normative_force_basis") or "",
            conferido_por=r["validation"].get("verified_by") or "",
            data=r["validation"].get("last_verified_at") or "",
            metodo=r["validation"].get("method") or "",
        ))
    return out


def apply_entry(rule: dict, e: dict) -> tuple[dict, list[str]]:
    """Regra nova com a evidência aplicada e a lista de mudanças. Levanta ValueError se a entrada for incoerente."""
    new, changes = deepcopy(rule), []
    src, val = new["source"], new["validation"]
    if e.get("trecho_literal", "").strip():
        if e["trecho_literal"].strip() != (src.get("excerpt") or "").strip():
            src["excerpt"] = e["trecho_literal"].strip()
            changes.append("trecho literal registrado")
        if e.get("trecho_conferido") is True and src.get("excerpt_verified") is not True:
            src["excerpt_verified"] = True
            changes.append("trecho marcado como conferido literalmente")
    elif e.get("trecho_conferido"):
        raise ValueError("trecho_conferido sem trecho_literal")
    if e.get("secao", "").strip() and e["secao"].strip() != src.get("section"):
        src["section"] = e["secao"].strip()
        changes.append(f"seção = {src['section']}")
    for key, field in (("pagina_impressa", "page_printed"), ("pagina_pdf", "page_pdf")):
        page = e.get(key)
        if page and page.get("status") and page["status"] != "pending":
            new_page = {"status": page["status"], "value": page.get("value"), "note": page.get("note")}
            if new_page != src[field]:
                src[field] = new_page
                changes.append(f"{key} = {_page(src[field])}")
    # Identificação da fonte e camada: necessárias quando a regra ainda não as
    # tinha registradas (ex.: SUM-001, cuja origem era indeterminada). Campos
    # opcionais, no mesmo arquivo de evidências.
    for key, field in (("instituicao", "institution"), ("documento", "document"),
                       ("edicao", "edition"), ("ano", "year")):
        if e.get(key) not in (None, "") and e[key] != src.get(field):
            src[field] = e[key]
            changes.append(f"fonte.{field} registrado")
    if e.get("camada_normativa") and e["camada_normativa"] != new.get("normative_layer"):
        new["normative_layer"] = e["camada_normativa"]
        changes.append(f"camada normativa = {new['normative_layer']}")
    force = e.get("classificacao") or new["normative_force"]
    if force != new["normative_force"]:
        if not e.get("mudanca_classificacao_autorizada") or not e.get("justificativa_classificacao", "").strip():
            raise ValueError("mudar a classificação exige mudanca_classificacao_autorizada=true e justificativa")
        changes.append(f"classificação {new['normative_force']} → {force}")
        new["normative_force"] = force
        if force in ("recommended", "informational", "conditional") and new["severity"] in ("error", "critical"):
            new["severity"] = "attention"
            changes.append("consequência: gravidade Erro → Atenção")
        if force in ("recommended", "informational") and new["automation"] == "safe":
            new["automation"] = "assisted"
            changes.append("consequência: correção segura → assistida")
    if e.get("classificacao_confirmada") is True and not new["normative_force_confirmed"]:
        if not e.get("justificativa_classificacao", "").strip():
            raise ValueError("confirmar a classificação exige justificativa_classificacao")
        new["normative_force_confirmed"] = True
        changes.append("classificação confirmada")
    if e.get("justificativa_classificacao", "").strip() and \
            e["justificativa_classificacao"].strip() != (new.get("normative_force_basis") or "").strip():
        new["normative_force_basis"] = e["justificativa_classificacao"].strip()
        changes.append("justificativa da classificação atualizada")
    if any(e.get(k, "").strip() for k in ("conferido_por", "data", "metodo")):
        if not all(e.get(k, "").strip() for k in ("conferido_por", "data", "metodo")):
            raise ValueError("conferido_por, data e metodo vão juntos")
        recorded = (e["conferido_por"].strip(), e["data"].strip(), e["metodo"].strip())
        if recorded != (val.get("verified_by"), val.get("last_verified_at"), val.get("method")):
            val.update(verified_by=recorded[0], last_verified_at=recorded[1], method=recorded[2])
            changes.append(f"conferência registrada: {val['verified_by']}, {val['last_verified_at']}")
    # Evidência completa promove o status: sem isto, regra que estava
    # source_located ou pending continuaria bloqueada mesmo com trecho,
    # páginas, classificação e conferência registrados (falha corrigida em
    # 2026-12-15). Promover não liga a regra.
    pages_ok = all((src.get(k) or {}).get("status") in ("recorded", "not_applicable", "unavailable")
                   for k in ("page_printed", "page_pdf"))
    if (val.get("status") != "human_verified" and src.get("excerpt") and src.get("excerpt_verified") is True
            and src.get("section") and pages_ok and new.get("normative_force_confirmed") is True
            and val.get("verified_by") and val.get("last_verified_at") and val.get("method")):
        val["status"] = "human_verified"
        val["scope"] = "conteúdo e trecho literal conferidos"
        changes.append("status de validação promovido a human_verified (evidência completa)")
    new["enabled"] = rule["enabled"]  # nunca liga
    return new, changes


def apply_file(evidence_path: Path, write: bool, rules_root: Path = ROOT) -> tuple[list[str], bool]:
    profile = load_profile(PROFILE)
    by_id = {r["id"]: r for r in profile["rules"]}
    entries = json.loads(evidence_path.read_text(encoding="utf-8"))
    report, ok, updated = [], True, {}
    for e in entries:
        rid = e.get("id")
        if rid not in by_id:
            report.append(f"{rid}: regra inexistente")
            ok = False
            continue
        try:
            new, changes = apply_entry(by_id[rid], e)
            clean = {k: v for k, v in new.items() if k not in ("category", "category_label", "rule_file")}
            validate_rule(clean)
        except (ValueError, RuleConfigError) as exc:
            report.append(f"{rid}: RECUSADA — {exc}")
            ok = False
            continue
        if changes:
            updated[rid] = (by_id[rid]["rule_file"], clean)
        gaps = execution_gaps(clean)
        if gaps:
            state = f"ainda falta: {'; '.join(gaps)}"
        elif clean["enabled"]:
            state = "registro completo; regra ativa"
        else:
            state = "registro completo; regra desligada, ativação depende de autorização"
        report.append(f"{rid}: {', '.join(changes) or 'sem mudança'}. {state}.")
    if write and ok and updated:
        files: dict[str, list] = {}
        for rid, (rel, clean) in updated.items():
            files.setdefault(rel, []).append(clean)
        for rel, rules in files.items():
            path = rules_root / rel
            data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=OrderedDict)
            repl = {r["id"]: r for r in rules}
            data["rules"] = [repl.get(r["id"], r) for r in data["rules"]]
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        report.append(f"Gravado em {len(files)} arquivo(s). Nenhuma regra foi ligada nem desligada.")
    elif write and not ok:
        report.append("Nada foi gravado: corrija as entradas recusadas.")
    return report, ok


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ficha")
    a = sub.add_parser("aplicar")
    a.add_argument("evidencias")
    a.add_argument("--gravar", action="store_true")
    args = ap.parse_args(argv)
    rules = conference_rules(load_profile(PROFILE)["rules"])
    if args.cmd == "ficha":
        (ROOT / "documentation" / "CONFERENCIA_REGRAS.md").write_text(sheet(rules), encoding="utf-8")
        out = ROOT / "documentation" / "conferencia" / "evidencias_modelo.json"
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps(template(rules), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{len(rules)} fichas geradas")
        return 0
    report, ok = apply_file(Path(args.evidencias), args.gravar)
    print("\n".join(report))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
