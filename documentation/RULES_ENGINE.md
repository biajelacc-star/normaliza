# Motor de regras

## Onde ficam as regras

- Perfil: `profiles/ufmg_tcc_graduacao.json` (camadas, notas, lista de arquivos de regras).
- Regras: `rules/institutions/ufmg/tcc_graduacao/*.json`, uma categoria por arquivo.
- Implementação das verificações: `backend/rules_engine/checks.py`, uma função por valor de `check`.

Os valores esperados (3 cm, 12 pt, 1,5…) vivem no JSON. O código só sabe *como* medir.

## Esquema de uma regra

| Campo | Uso |
|---|---|
| `id` | Identificador único (`UFMG-PAG-002`). |
| `title`, `description` | Texto original do NORMALIZA, não copiado das normas. |
| `check`, `params` | Qual verificação executar e com quais parâmetros. |
| `expected_value` | Valor ou condição esperada. |
| `severity` | `critical`, `error`, `attention`, `suggestion`. |
| `automation` | `safe` (determinística), `assisted` (aplicável com revisão), `none` (manual). |
| `conditions` | Tipos de documento, papéis e regiões de parágrafo, níveis de título. |
| `exceptions` | Exceções conhecidas, exibidas ao usuário. |
| `source` | Instituição, documento, edição, ano, norma de base, localização (página/seção). |
| `confidence` | `high`, `medium`, `low`. |
| `validation.status` | `pending_source_verification`, `source_located`, `human_verified`, `auxiliary_check`. |
| `validation.method`, `last_verified_at`, `tests` | Como e quando a fonte foi conferida; testes associados. |
| `enabled` | Só pode ser `true` com fonte localizada (o carregador recusa o contrário). |

## Garantias do carregador

`loader.validate_rule()` recusa: campos ausentes, severidade ou automação inválidas, regra ativa com `pending_source_verification`, regra ativa (não auxiliar) sem `source.location`, IDs duplicados. Há teste que tenta ativar `UFMG-TIT-004` e espera recusa.

## Estados de validação usados hoje

- `source_located`: fonte e página encontradas por leitura automatizada do PDF oficial das Diretrizes UFMG (3. ed., 2025), com duas consultas concordantes em 08/12/2026. **Falta conferência humana página a página**; a interface mostra “conferência humana recomendada”. Quem conferir deve mudar para `human_verified` e preencher `method`.
- `source_located` com fonte secundária: `UFMG-TIT-004` (seções primárias em nova página). A NBR 14724:2024 é protegida e não foi lida na íntegra; a exigência foi confirmada num guia institucional (UFAPE, 2025) que transcreve a atualização de 2024. Por isso fica como Atenção até conferência na norma.
- `pending_source_verification`: as três regras da extensão `UFMG_EBA_DESIGN_MODA` (desativada).
- `auxiliary_check`: `UFMG-PAG-007`, verificação técnica sem pretensão normativa.

## Regras ativas (v0.2)

| ID | Verifica | Gravidade | Correção |
|---|---|---|---|
| PAG-001 | Papel A4 (seções em retrato) | Erro | segura |
| PAG-002…005 | Margens 3/3/2/2 cm | Erro | segura |
| PAG-006 | Seções em paisagem | Atenção | manual |
| PAG-007 | Seções com configuração distinta | Atenção | manual |
| TIP-001 | Arial ou Times New Roman (sugestão nas Diretrizes) | Atenção | assistida |
| TIP-002 | Corpo 12 pt | Erro | segura |
| TIP-003 | Entrelinha 1,5 | Erro | segura |
| TIP-004 | Justificado | Erro | segura |
| TIP-005 | Recuo 1,25 cm ou 1,5 cm entre parágrafos | Erro | assistida |
| TIP-006 | Notas de rodapé 10/11 pt, simples | Erro | segura |
| TIT-001 | Primárias: 12 pt, caixa alta, negrito, sem recuo | Erro | assistida |
| TIT-002 | Secundárias: 12 pt, sem negrito, sem recuo | Erro | assistida |
| TIT-003 | Secundárias só com inicial maiúscula | Atenção | manual |
| TIT-004 | Seção primária em nova página (NBR 14724:2024) | Atenção | assistida |
| CIT-001 | Citação longa: recuo 4 cm, 10/11 pt, simples | Atenção | assistida |
| NUM-001 | Campo PAGE no cabeçalho, à direita | Atenção | manual |
| EST-001 | Marcos INTRODUÇÃO e REFERÊNCIAS | Atenção | manual |
| EST-002 | Ficha catalográfica depende do curso | Atenção | manual |
| EST-003 | Natureza do trabalho: recuo 8 cm, 10 pt, simples, justificado (p. 14) | Atenção | assistida |
| SUM-001 | Sumário presente, automático e igual aos títulos (p. 26) | Atenção / Sugestão | manual |
| REF-001 | Referências à esquerda, espaço simples | Erro | segura |

## Papéis de parágrafo

`heading`, `body`, `list_item`, `long_quote`, `caption`, `source_note`, `reference`, `toc`, `nature_note`, `table_cell`, `textbox`, `pretextual`, `posttextual`, `image_holder`, `empty`. A região (`pretextual`, `textual`, `posttextual`) é delimitada pelos títulos INTRODUÇÃO e REFERÊNCIAS. Sem esses marcos, as regras de corpo rodam a partir do primeiro título de nível 1 e as ocorrências saem com confiança `low`.

## Como adicionar uma regra

1. Localize a fonte e anote página/seção.
2. Acrescente a regra ao JSON da categoria com `enabled: false` e `pending_source_verification`.
3. Implemente a verificação em `checks.py` (e a correção em `correction_engine/fixes.py`, se houver).
4. Escreva testes com documento que viola e documento que cumpre.
5. Só então mude para `source_located` ou `human_verified` e `enabled: true`.

## Camadas e conflitos

O perfil declara as camadas ABNT → instituição → curso → trabalho. Nesta versão estão ativas a camada ABNT (só TIT-004, onde a UFMG é omissa) e a institucional; não há conflito entre elas. A extensão de curso `profiles/extensions/ufmg_eba_design_moda.json` existe desativada, com as perguntas a levar ao colegiado. Quando houver regra de curso ou de professor, a decisão de projeto é: nunca escolher em silêncio; exibir as fontes em conflito e pedir decisão do usuário.
