"""Gera documentation/VERIFICACAO_HUMANA.md, o registro de conferência das regras.

Uso: python3 scripts/verification_checklist.py
Lê os arquivos de regra e não altera nenhum deles. Ativar uma regra continua
sendo uma edição revisável no JSON, recusada pelo carregador se o registro
estiver incompleto.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from rules_engine.loader import load_profile  # noqa: E402
from rules_engine.verification import execution_gaps, is_implemented  # noqa: E402

FORCE = {"required": "obrigatória", "recommended": "recomendada", "conditional": "condicional", "informational": "informativa"}
STATUS = {
    "human_verified": "conteúdo conferido por pessoa",
    "source_located": "fonte só localizada (leitura automatizada)",
    "pending_source_verification": "hipótese; fonte não localizada",
    "auxiliary_check": "verificação técnica, sem norma",
}


LAYER = {
    "abnt_requirement": "exigência expressa em norma ABNT",
    "ufmg_guideline": "orientação institucional das Diretrizes UFMG",
    "course_unit_specific": "instrução específica do curso, da unidade ou do orientador",
    "normaliza_technical": "verificação técnica do NORMALIZA",
    "undetermined": "não determinada (pesquisa documental pendente)",
}


def _abnt(basis: dict) -> str:
    if basis["status"] == "verified":
        return (f"{basis['norm']}:{basis['edition']}, seção {basis['section']}, página impressa {_page(basis['page_printed'])}, "
                f"página do PDF {_page(basis['page_pdf'])} (conferida por {basis['verified_by']} em {basis['verified_at']})")
    if basis["status"] == "not_applicable":
        return "não se aplica"
    return "não estabelecida. " + (basis.get("note") or "Pendente de conferência.")


PAGE_STATUS = {"recorded": "", "not_applicable": "não se aplica", "unavailable": "indisponível", "pending": "pendente"}


def _page(page: dict | None) -> str:
    if not page:
        return "pendente"
    if page["status"] == "recorded":
        return str(page["value"])
    return PAGE_STATUS[page["status"]] + (f" ({page['note']})" if page.get("note") else "")


def _location(src: dict) -> tuple[str, str]:
    """(texto da localização, situação)."""
    pp, pd = src.get("page_printed") or {}, src.get("page_pdf") or {}
    pages = f"página impressa: {_page_short(pp)}; página do PDF: {_page_short(pd)}"
    notes = [n for n in dict.fromkeys([pp.get("note"), pd.get("note")]) if n]
    text = (f"{src.get('institution') or 'fonte não determinada'} — {src.get('document') or '—'}"
            + (f", {src['edition']}. ed., {src['year']}" if src.get("edition") else "")
            + f"; seção {src.get('section') or 'não registrada'}; {pages}"
            + (f"; local: {src['locator']}" if src.get("locator") else "")
            + ("".join(f" Nota: {n}" for n in notes)))
    resolved = all(p.get("status") in ("recorded", "not_applicable", "unavailable") for p in (pp, pd))
    if src.get("institution") == "NORMALIZA":
        state = "não se aplica (verificação técnica)"
    elif resolved and src.get("section"):
        state = "completa"
    elif src.get("section") or src.get("locator") or notes:
        state = "parcial: falta determinar as páginas" + ("" if src.get("section") else " e a seção")
    else:
        state = "não localizada"
    return text, state


def _page_short(page: dict) -> str:
    if not page:
        return "pendente"
    return str(page["value"]) if page["status"] == "recorded" else PAGE_STATUS[page["status"]]


def _stages(r: dict) -> dict:
    src, val = r["source"], r["validation"]
    implemented = is_implemented(r)
    crit = r.get("criteria") or []
    impl = "implementada" if implemented else "**não implementada** (bloqueia a ativação)"
    if crit:
        impl += "; critérios: " + "; ".join(
            f"{c['id']} ({'normativo' if c['kind'] == 'normative' else 'técnico'}, {'implementado' if c['implemented'] else 'não implementado'})"
            for c in crit)
    loc_text, loc_state = _location(src)
    if src.get("excerpt"):
        literal = f"“{src['excerpt']}” — " + ("conferido literalmente" if src.get("excerpt_verified") else "não conferido literalmente")
    else:
        literal = "**pendente**: copiar da fonte"
    force = FORCE[r["normative_force"]] + (" (confirmada)" if r["normative_force_confirmed"] else " (provisória, confirmar)")
    if val["status"] == "human_verified":
        approval = f"conteúdo conferido por {val.get('verified_by')} em {val.get('last_verified_at')}; classificação {force}"
    else:
        approval = f"{STATUS[val['status']]}; classificação {force}"
    gaps = execution_gaps(r)
    if gaps:
        activation = ("ativa" if r["enabled"] else "desligada") + "; para poder ativar falta: " + "; ".join(gaps)
    elif r["enabled"]:
        activation = "ativa; registro completo"
    else:
        activation = "desligada; registro completo (ativação depende de autorização e das pendências registradas)"
    return {"impl": impl, "loc_text": loc_text, "loc_state": loc_state, "literal": literal, "approval": approval,
            "activation": activation, "implemented": implemented, "gaps": gaps}


def _fmt_rule(r: dict) -> list[str]:
    s = _stages(r)
    lines = [
        f"### {r['id']} — {r['title']}",
        "",
        f"**O que verifica:** {r['description']}",
        "",
        f"1. **Validação técnica da implementação:** {s['impl']}. Testes: {', '.join(r['validation'].get('tests') or []) or '—'}.",
        f"2. **Localização da fonte ({s['loc_state']}):** {s['loc_text']}",
        f"3. **Conferência literal:** {s['literal']}",
        f"4. **Aprovação humana:** {s['approval']}. {r['normative_force_basis']}",
        f"5. **Autorização para ativação:** {s['activation']}.",
        "",
        f"- **Camada:** {LAYER[r['normative_layer']]}",
        f"- **Correspondência com norma ABNT:** {_abnt(r['abnt_basis'])}",
        "- **Exceções e observações:** " + (" ".join(r["exceptions"]) if r["exceptions"] else "—"),
        f"- **Comportamento do motor:** {r['engine_behavior']} Gravidade: {r['severity']}; correção: {r['automation']}.",
    ]
    if r.get("open_questions"):
        lines.append("- **Pendências documentais:**")
        lines += [f"  - {q}" for q in r["open_questions"]]
    return lines + [""]


OUTPUT = ROOT / "documentation" / "VERIFICACAO_HUMANA.md"


def build() -> str:
    rules = load_profile("UFMG_TCC_GRADUACAO")["rules"]
    groups = {
        "Conteúdo conferido por pessoa (registro completo ou incompleto, conforme cada ficha)": [r for r in rules if r["validation"]["status"] == "human_verified"],
        "Fonte só localizada por leitura automatizada; falta a conferência": [r for r in rules if r["validation"]["status"] == "source_located"],
        "Origem não determinada; dependem de pesquisa documental": [r for r in rules if r["validation"]["status"] == "pending_source_verification"],
        "Verificações técnicas (rodam hoje, sem força normativa)": [r for r in rules if r["validation"]["status"] == "auxiliary_check"],
    }
    normative = [r for r in rules if r["validation"]["status"] != "auxiliary_check"]
    L = [
        "# Registro de conferência das regras — perfil UFMG_TCC_GRADUACAO",
        "",
        "Gerado por `scripts/verification_checklist.py` a partir dos arquivos de regra. Não edite à mão.",
        "",
        f"{len(rules)} regras: {len(normative)} normativas e {len(rules) - len(normative)} técnica(s). "
        f"{sum(r['enabled'] for r in rules)} ativa(s) e {sum(not r['enabled'] for r in rules)} desligada(s). "
        f"Ativas: {', '.join(r['id'] for r in rules if r['enabled']) or 'nenhuma'}.",
        "",
        "Cada ficha separa cinco etapas, que não se confundem:",
        "",
        "1. **Validação técnica da implementação:** a verificação existe no motor e tem testes. Não diz nada sobre a fonte.",
        "2. **Localização da fonte:** publicação, seção, página impressa e página do PDF, em campos separados.",
        "3. **Conferência literal:** o trecho exato copiado da fonte e confirmado.",
        "4. **Aprovação humana:** quem conferiu, quando, como, e a classificação confirmada.",
        "5. **Autorização para ativação:** decisão separada, só possível com as quatro anteriores completas.",
        "",
        "A conferência de 08/12/2026 (Bianca, PDF oficial, 3. ed., 2025, seção 2.2) registrou \"página 8\" sem dizer se é "
        "a impressa ou a do PDF. Em 15/12/2026 a evidência literal da seção 2.2 foi registrada para 16 regras "
        "(PAG-001 a 006, TIP-001 a 005, TIT-001 a 003, CIT-001 e CIT-002), com página impressa 8 e página do PDF 9; "
        "dessas, TIT-001 e TIT-002 continuam desligadas pela divergência registrada entre texto e modelo. Nas demais "
        "regras as páginas seguem pendentes, com qualquer número antigo só na nota.",
        "",
        "## Quadro geral",
        "",
        "| Regra | Implementação | Localização | Conferência literal | Aprovação humana | Ativação |",
        "|---|---|---|---|---|---|",
    ]
    for r in rules:
        s = _stages(r)
        L.append(f"| {r['id']} | {'sim' if s['implemented'] else 'não'} | {s['loc_state']} | "
                 f"{'não se aplica' if r['validation']['status'] == 'auxiliary_check' else ('conferida' if r['source'].get('excerpt_verified') else 'pendente')} | "
                 f"{'conteúdo conferido' if r['validation']['status'] == 'human_verified' else ('técnica' if r['validation']['status'] == 'auxiliary_check' else 'pendente')} | "
                 f"{'ativa' if r['enabled'] else 'desligada'} |")
    L.append("")
    for title, items in groups.items():
        if items:
            L += [f"## {title} ({len(items)})", ""]
            for r in items:
                L += _fmt_rule(r)
    return "\n".join(L)


def main() -> None:
    OUTPUT.write_text(build(), encoding="utf-8")
    print("registro gerado em", OUTPUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
