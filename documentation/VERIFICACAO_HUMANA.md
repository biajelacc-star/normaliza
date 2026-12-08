# Conferência humana das regras — perfil UFMG_TCC_GRADUACAO

Gerado por `scripts/verification_checklist.py`. Nenhuma regra normativa roda antes desta conferência.

## Como conferir uma regra

1. Abra a fonte indicada (PDF das Diretrizes UFMG, 3. ed., 2025, ou a norma ABNT) na página/seção da coluna *Onde*.
2. Compare com *Valor no sistema*. Se divergir, corrija `expected_value` no JSON antes de ativar.
3. No arquivo da coluna *Arquivo*, altere a regra:
   - `"validation": {"status": "human_verified", "last_verified_at": "AAAA-MM-DD", "method": "Conferido por <nome> no PDF, p. X", ...}`
   - `"source": {..., "location": "<página e seção exatas>"}`
   - `"enabled": true`
4. Rode `scripts/run_tests.sh`. O carregador recusa ativação sem data, método ou localização.

| ☐ | Regra | Título | Força | Valor no sistema | Fonte | Onde | Arquivo |
|---|---|---|---|---|---|---|---|
| ☐ | UFMG-PAG-001 | Tamanho do papel | obrigatória | `{"width_cm": 21.0, "height_cm": 29.7, "tolerance_cm": 0.1, "label": "A4 (21 × 29,7 cm)"}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/pagina.json` |
| ☐ | UFMG-PAG-002 | Margem superior | obrigatória | `{"value": 3.0, "unit": "cm", "tolerance_cm": 0.05}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/pagina.json` |
| ☐ | UFMG-PAG-003 | Margem esquerda | obrigatória | `{"value": 3.0, "unit": "cm", "tolerance_cm": 0.05}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/pagina.json` |
| ☐ | UFMG-PAG-004 | Margem inferior | obrigatória | `{"value": 2.0, "unit": "cm", "tolerance_cm": 0.05}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/pagina.json` |
| ☐ | UFMG-PAG-005 | Margem direita | obrigatória | `{"value": 2.0, "unit": "cm", "tolerance_cm": 0.05}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/pagina.json` |
| ☐ | UFMG-PAG-006 | Orientação | condicional | `{"default": "portrait", "allowed_exception": "landscape para ilustrações e tabelas"}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/pagina.json` |
| ☐ | UFMG-TIP-001 | Família tipográfica do texto | recomendada | `{"allowed": ["Arial", "Times New Roman"], "default_fix": "Times New Roman"}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 ("sugere-se") | `rules/institutions/ufmg/tcc_graduacao/tipografia.json` |
| ☐ | UFMG-TIP-002 | Tamanho da fonte do texto | obrigatória | `{"value": 12, "unit": "pt"}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/tipografia.json` |
| ☐ | UFMG-TIP-003 | Entrelinha do texto | obrigatória | `{"value": 1.5, "unit": "multiple"}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/tipografia.json` |
| ☐ | UFMG-TIP-004 | Alinhamento do texto | obrigatória | `{"value": "both", "label": "justificado"}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/tipografia.json` |
| ☐ | UFMG-TIP-005 | Separação de parágrafos | obrigatória | `{"first_line_indent_cm": 1.25, "space_between_cm": 1.5, "tolerance_cm": 0.05}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/tipografia.json` |
| ☐ | UFMG-TIP-006 | Notas de rodapé | obrigatória | `{"sizes_pt": [10, 11], "line_spacing": 1.0}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/tipografia.json` |
| ☐ | UFMG-TIT-001 | Títulos de seções primárias | obrigatória | `{"size_pt": 12, "bold": true, "caps": true, "indent_cm": 0}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/titulos.json` |
| ☐ | UFMG-TIT-002 | Títulos de seções secundárias e seguintes | obrigatória | `{"size_pt": 12, "bold": false, "indent_cm": 0}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/titulos.json` |
| ☐ | UFMG-TIT-003 | Caixa das seções secundárias | obrigatória | `{"case": "sentence"}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/titulos.json` |
| ☐ | UFMG-TIT-004 | Seções primárias em nova página | obrigatória | `{"page_break_before": true}` | ABNT — ABNT NBR 14724 | — | `rules/institutions/ufmg/tcc_graduacao/titulos.json` |
| ☐ | UFMG-CIT-001 | Formatação de citação longa | condicional | `{"left_indent_cm": 4.0, "sizes_pt": [10, 11], "line_spacing": 1.0, "tolerance_cm": 0.05, "default_fix_size_pt": 10}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/citacoes.json` |
| ☐ | UFMG-NUM-001 | Número de página automático | obrigatória | `{"field": "PAGE", "position": "header", "alignment": "right", "format": "decimal"}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção 2.2, p. 8 | `rules/institutions/ufmg/tcc_graduacao/paginacao.json` |
| ☐ | UFMG-EST-001 | Partes textual e pós-textual identificáveis | informativa | `{"landmarks": ["INTRODUÇÃO", "REFERÊNCIAS"]}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | seção sobre estrutura do trabalho | `rules/institutions/ufmg/tcc_graduacao/estrutura.json` |
| ☐ | UFMG-EST-002 | Ficha catalográfica em TCC | condicional | `{"required": "depende do curso"}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | p. 10 | `rules/institutions/ufmg/tcc_graduacao/estrutura.json` |
| ☐ | UFMG-SUM-001 | Sumário automático e correspondente aos títulos | obrigatória | `—` | ABNT — ABNT NBR 6027 | — | `rules/institutions/ufmg/tcc_graduacao/estrutura.json` |
| ☐ | UFMG-REF-001 | Apresentação da lista de referências | obrigatória | `{"alignment": "left", "line_spacing": 1.0}` | UFMG — Diretrizes para normalização de trabalhos acadêmicos | p. 29 | `rules/institutions/ufmg/tcc_graduacao/referencias.json` |

## Observações

- `UFMG-TIP-001` é recomendação ("sugere-se"): mesmo conferida, continua como Atenção.
- `UFMG-TIT-004` (NBR 14724:2024, norma protegida) e `UFMG-SUM-001` (Diretrizes p. 26 / NBR 6027:2012) estão como hipótese (`pending_source_verification`) e ainda sem verificação implementada nesta branch. A implementação existe na branch pausada `wip/fase3-etapa2` e só deve voltar depois da estabilização.
- Valores lidos por leitura automatizada podem ter erro; é exatamente isso que esta conferência existe para pegar.
