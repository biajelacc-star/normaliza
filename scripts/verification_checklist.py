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


def _fmt_rule(r: dict) -> list[str]:
    src, val = r["source"], r["validation"]
    force = FORCE[r["normative_force"]] + (" (confirmada)" if r["normative_force_confirmed"] else " (provisória, confirmar)")
    if src.get("excerpt"):
        excerpt = f"“{src['excerpt']}”" + (" — conferido literalmente" if src.get("excerpt_verified") else " — não conferido literalmente")
    else:
        excerpt = "**pendente**: colar do PDF"
    where = f"seção {src.get('section') or 'não registrada'}; " + "; ".join(
        f"{kind}: {_page(src.get(key))}" for key, kind in (("page_printed", "página impressa"), ("page_pdf", "página do PDF"))
    ) + (f"; local: {src['locator']}" if src.get("locator") else "")
    who = f"{val.get('verified_by')} em {val.get('last_verified_at')}" if val.get("verified_by") else "—"
    return [
        f"### {r['id']} — {r['title']}",
        "",
        f"- **Pode rodar hoje:** {'sim' if r['enabled'] else 'não'}",
        f"- **Trecho exato da fonte:** {excerpt}",
        f"- **Onde:** {src.get('institution') or 'fonte não determinada'} — {src.get('document') or '—'}, {where}",
        f"- **Camada:** {LAYER[r['normative_layer']]}",
        f"- **Correspondência com norma ABNT:** {_abnt(r['abnt_basis'])}",
        f"- **Classificação:** {force}. {r['normative_force_basis']}",
        f"- **Validação humana:** {STATUS[val['status']]}; conferido por: {who}",
        f"- **O que se espera:** {r['description']}",
        "- **Exceções e observações:** " + (" ".join(r["exceptions"]) if r["exceptions"] else "—"),
        f"- **Comportamento do motor:** {r['engine_behavior']} Gravidade: {r['severity']}; correção: {r['automation']}.",
        "",
    ]


def main() -> None:
    rules = load_profile("UFMG_TCC_GRADUACAO")["rules"]
    groups = {
        "Conteúdo conferido; falta o trecho literal e, em alguns casos, a classificação": [r for r in rules if r["validation"]["status"] == "human_verified"],
        "Fonte só localizada; falta a conferência": [r for r in rules if r["validation"]["status"] == "source_located"],
        "Hipóteses": [r for r in rules if r["validation"]["status"] == "pending_source_verification"],
        "Verificações técnicas (rodam hoje, sem força normativa)": [r for r in rules if r["validation"]["status"] == "auxiliary_check"],
    }
    L = [
        "# Registro de conferência das regras — perfil UFMG_TCC_GRADUACAO",
        "",
        "Gerado por `scripts/verification_checklist.py` a partir dos arquivos de regra.",
        "",
        "Uma regra normativa só roda quando o registro está completo: trecho literal conferido, página e seção, "
        "classificação confirmada, quem conferiu e quando. O carregador e o motor recusam qualquer regra incompleta.",
        "",
        "Conferência de 08/12/2026 (Bianca, PDF oficial, 3. ed., 2025, seção 2.2, p. 8): conteúdo conferido, com os "
        "ajustes registrados em cada regra. Os trechos literais ainda não foram colados.",
        "",
        "## Para completar",
        "",
        "1. Colar o texto da seção 2.2 (p. 8) copiado do PDF. Cada regra recebe o trecho correspondente, e você confirma.",
        "2. Confirmar as classificações marcadas como provisórias.",
        "3. Conferir as regras das outras páginas (p. 10, p. 29, estrutura) e a numeração de página (não mencionada na conferência).",
        "",
    ]
    for title, items in groups.items():
        if items:
            L += [f"## {title} ({len(items)})", ""]
            for r in items:
                L += _fmt_rule(r)
    (ROOT / "documentation" / "VERIFICACAO_HUMANA.md").write_text("\n".join(L), encoding="utf-8")
    print(f"{len(rules)} regras no registro")


if __name__ == "__main__":
    main()
