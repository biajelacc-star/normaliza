"""Gera documentation/VERIFICACAO_HUMANA.md a partir dos arquivos de regra.

Uso: python3 scripts/verification_checklist.py
A lista serve para a conferência humana de cada fonte. O script não altera
nenhuma regra: ativar continua sendo uma edição manual e revisável no JSON.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from rules_engine.loader import load_profile  # noqa: E402

FORCE = {"required": "obrigatória", "recommended": "recomendada", "conditional": "condicional", "informational": "informativa"}


def main() -> None:
    profile = load_profile("UFMG_TCC_GRADUACAO")
    rows = [r for r in profile["rules"] if r["validation"]["status"] != "auxiliary_check"]
    L = [
        "# Conferência humana das regras — perfil UFMG_TCC_GRADUACAO",
        "",
        "Gerado por `scripts/verification_checklist.py`. Nenhuma regra normativa roda antes desta conferência.",
        "",
        "## Como conferir uma regra",
        "",
        "1. Abra a fonte indicada (PDF das Diretrizes UFMG, 3. ed., 2025, ou a norma ABNT) na página/seção da coluna *Onde*.",
        "2. Compare com *Valor no sistema*. Se divergir, corrija `expected_value` no JSON antes de ativar.",
        "3. No arquivo da coluna *Arquivo*, altere a regra:",
        "   - `\"validation\": {\"status\": \"human_verified\", \"last_verified_at\": \"AAAA-MM-DD\", \"method\": \"Conferido por <nome> no PDF, p. X\", ...}`",
        "   - `\"source\": {..., \"location\": \"<página e seção exatas>\"}`",
        "   - `\"enabled\": true`",
        "4. Rode `scripts/run_tests.sh`. O carregador recusa ativação sem data, método ou localização.",
        "",
        "| ☐ | Regra | Título | Força | Valor no sistema | Fonte | Onde | Arquivo |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        src = r["source"]
        doc = f"{src.get('institution')} — {src.get('document')}"
        val = json.dumps(r["expected_value"], ensure_ascii=False) if r["expected_value"] is not None else "—"
        L.append(
            f"| ☐ | {r['id']} | {r['title']} | {FORCE[r['normative_force']]} | `{val}` | {doc} | {src.get('location') or '—'} | `{r['rule_file']}` |"
        )
    L += [
        "",
        "## Observações",
        "",
        "- `UFMG-TIP-001` é recomendação (\"sugere-se\"): mesmo conferida, continua como Atenção.",
        "- `UFMG-TIT-004` (NBR 14724:2024, norma protegida) e `UFMG-SUM-001` (Diretrizes p. 26 / NBR 6027:2012) estão como hipótese (`pending_source_verification`) e ainda sem verificação implementada nesta branch. A implementação existe na branch pausada `wip/fase3-etapa2` e só deve voltar depois da estabilização.",
        "- Valores lidos por leitura automatizada podem ter erro; é exatamente isso que esta conferência existe para pegar.",
    ]
    (ROOT / "documentation" / "VERIFICACAO_HUMANA.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(rows)} regras na lista")


if __name__ == "__main__":
    main()
