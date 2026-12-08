# Análise de impacto: página impressa e página do PDF no contrato de validação

Escrita antes da mudança, conforme pedido por Bianca em 08/12/2026.

## Situação atual (ambígua)

| Campo | Onde é usado | Problema |
|---|---|---|
| `source.page` | Exigido para executar (`HUMAN_RECORD`); 20 regras têm `8`, as outras nenhum valor | Não diz se é a página impressa ou a do PDF. |
| `source.location` | Exigido para executar; mínimo de `human_verified` e de `source_located`; mostrado nas ocorrências | Texto livre que repete a página ambígua ("seção 2.2, p. 8", "p. 10", "p. 29"), ou é vago ("seção sobre estrutura do trabalho"). |
| `abnt_basis.location` | Evidência da correspondência ABNT | Também não distingue página impressa e do PDF, nem seção. |

A conferência de 08/12/2026 registrou "seção 2.2, página 8", sem dizer qual página. As páginas 10 e 29 (EST-002, REF-001) vieram de leitura automatizada. **Nenhum desses números pode ser atribuído à página impressa ou à do PDF sem nova conferência.**

## Proposta

Campos novos em `source`, substituindo `page` e `location`. Os campos antigos deixam de existir, e o carregador recusa quem os usar.

| Campo | Conteúdo |
|---|---|
| `section` | Seção ou subseção (ex.: "2.2"). |
| `page_printed` | `{status, value, note}`: página impressa na folha. |
| `page_pdf` | `{status, value, note}`: posição da página no arquivo PDF. |
| `locator` | Descrição livre do local, **sem número de página** (o carregador recusa "p. 8" ou "página 8" aqui, para não recriar a ambiguidade). |

`status` de cada página:
- `recorded`: número registrado; `value` obrigatório;
- `not_applicable`: a fonte não tem esse tipo de paginação (ex.: sem paginação impressa); `note` obrigatória;
- `unavailable`: procurado e não obtido; `note` obrigatória;
- `pending`: ainda não determinado; `value` vazio.

Fora de `recorded`, `value` precisa estar vazio: o sistema nunca guarda número estimado.

## Regra de execução (critério único em `verification.py`)

Para uma regra normativa executar, além do que já é exigido:
- publicação identificada: `document` (título completo), `edition` e `year`;
- `section` preenchida;
- cada página **determinada**: `recorded`, `not_applicable` ou `unavailable`. `pending` bloqueia;
- localização suficiente para conferência humana: a seção e ao menos uma página registrada, ou, quando as duas páginas não se aplicam, `locator` preenchido.

A falta da página impressa **não bloqueia** quando ela está marcada como `not_applicable` ou `unavailable`, com justificativa.

Mínimos sem execução:
- `human_verified` exige `section`, data e método;
- `source_located` exige algum local: seção, `locator` ou uma página com valor ou nota.

## Migração dos dados (sem inventar)

| Regras | Antes | Depois |
|---|---|---|
| 19 conferidas + NUM-001 | `page: 8`, `location: "seção 2.2, p. 8"` | `section: "2.2"`; as duas páginas `pending`, com nota dizendo que a conferência registrou "p. 8" sem indicar qual |
| EST-002, REF-001 | `location: "p. 10"` / `"p. 29"` | as duas páginas `pending`, com nota sobre a leitura automatizada; sem seção |
| EST-001 | `location: "seção sobre estrutura do trabalho"` | `locator` com o mesmo texto; páginas `pending` |
| TIT-004, SUM-001 | sem local | páginas `pending`; sem seção |
| PAG-007 (técnica) | sem local | páginas `not_applicable` ("verificação técnica, sem fonte documental") |

Efeito: nenhuma regra ganha condição de executar. As regras já estavam bloqueadas, sem trecho literal, e passam a ficar bloqueadas também pela página `pending`.

## Arquivos afetados

- **Regras:** os 7 arquivos JSON (campos `source`).
- **`verification.py`:** `HUMAN_RECORD`, mínimos, validação estrutural das páginas, `ABNT_VERIFIED_RECORD`.
- **`loader.py`:** chama a validação estrutural compartilhada; recusa campos antigos.
- **`engine.py`:**
  - `source_label` mostra seção, página impressa e página do PDF separadas e omite as `pending`;
  - `abnt_label` usa os mesmos campos.
- **`scripts/verification_checklist.py` e `VERIFICACAO_HUMANA.md`:** fichas com as duas páginas.
- **Testes:** as funções de "registro completo" de `conftest.py` e de `test_verification_contract.py`, `test_record_parity.py`, `test_loader_coherence.py`, `test_implementation_gate.py`, `test_normative_layers.py` e `test_reviewed_rules.py`. O contrato independente (`REQUIRED_FOR_EXECUTION`) muda de propósito, com esta análise como justificativa.
- **Fora do escopo, sem mudança:** frontend, que só mostra `source_label`; relatório Markdown, idem; API.

## Correspondência ABNT (pendência 7), no mesmo estilo

`abnt_basis` passa a exigir, para `verified`:
- `norm` e `edition`;
- `section`;
- `page_printed` determinada;
- `page_pdf` registrada;
- `excerpt` e `excerpt_verified`;
- `verified_by` e `verified_at`.

Todas as regras continuam `not_established`.
