# Motor de regras

## Onde ficam as regras

- Perfil: `profiles/ufmg_tcc_graduacao.json` (camadas, aviso de abrangência, lista de arquivos de regras).
- Regras: `rules/institutions/ufmg/tcc_graduacao/*.json`, uma categoria por arquivo.
- Verificações: `backend/rules_engine/checks.py`, uma função por valor de `check`.
- Correções: `backend/correction_engine/fixes.py`.

Os valores esperados (3 cm, 12 pt, 1,5…) vivem no JSON. O código só sabe *como* medir.

## Esquema de uma regra

| Campo | Uso |
|---|---|
| `id` | Identificador único (`UFMG-PAG-002`). |
| `normative_force` | `required`, `recommended`, `conditional` ou `informational` (RULES-003). |
| `title`, `description` | Texto original do NORMALIZA, não copiado das normas. |
| `check`, `params` | Qual verificação executar e com quais parâmetros. |
| `expected_value` | Valor ou condição esperada; alternativas válidas ficam aqui (ex.: recuo **ou** espaço). |
| `severity` | `critical`, `error`, `attention`, `suggestion`. |
| `automation` | `safe`, `assisted` ou `none`. |
| `conditions`, `exceptions` | Onde a regra se aplica e exceções conhecidas. |
| `source` | Instituição, documento, edição, ano, norma de base, localização (página/seção). |
| `confidence` | `high`, `medium`, `low`. |
| `validation` | `status`, `last_verified_at`, `method`, `tests`. |
| `enabled` | Só `true` com `human_verified` (ou `auxiliary_check` para verificação técnica). |

## Trava de validação (REGRA-001 e REGRA-002)

Duas camadas, independentes:

1. **Carregador** (`loader.validate_rule`) recusa o perfil se:
   - uma regra ativa não estiver em `human_verified` ou `auxiliary_check`;
   - `human_verified` vier sem `source.location`, `validation.last_verified_at` ou `validation.method`;
   - `auxiliary_check` tiver norma ou fonte que não seja o próprio NORMALIZA;
   - `source_located` vier sem localização;
   - `recommended`/`informational` forem `error`/`critical` ou tiverem correção `safe`;
   - `conditional` for `error`/`critical`;
   - houver campos ausentes, valores inválidos ou IDs repetidos.
2. **Motor** (`engine.diagnose`) só executa `human_verified` e `auxiliary_check`, mesmo que receba um perfil montado em memória. As demais aparecem como "não aplicada (aguarda conferência humana da fonte)".

Quando há regras travadas, o diagnóstico traz o aviso: *a ausência de ocorrências nessas regras não significa conformidade*.

## Estado atual das regras (08/12/2026)

- **Nenhuma regra normativa está ativa.** As 20 regras `source_located` tiveram a fonte encontrada por leitura automatizada do PDF oficial das Diretrizes UFMG, mas ainda não foram conferidas por uma pessoa. Estão com `enabled: false`.
- `UFMG-TIT-004` e `UFMG-SUM-001` são hipóteses (`pending_source_verification`).
- Só `UFMG-PAG-007` roda: verificação técnica (`auxiliary_check`) de seções com configuração distinta, sem pretensão normativa.
- A lista para conferência fica em `documentation/VERIFICACAO_HUMANA.md`, gerada por `scripts/verification_checklist.py`.

## Regras do perfil

| ID | Verifica | Força | Gravidade | Correção |
|---|---|---|---|---|
| PAG-001 | Papel A4 (seções em retrato) | obrigatória | Erro | segura |
| PAG-002…005 | Margens 3/3/2/2 cm | obrigatória | Erro | segura |
| PAG-006 | Seções em paisagem | condicional | Atenção | manual |
| PAG-007 | Seções com configuração distinta | informativa | Atenção | manual (técnica, ativa) |
| TIP-001 | Arial ou Times New Roman ("sugere-se") | recomendada | Atenção | assistida |
| TIP-002 | Corpo 12 pt | obrigatória | Erro | segura |
| TIP-003 | Entrelinha 1,5 | obrigatória | Erro | segura |
| TIP-004 | Justificado | obrigatória | Erro | segura |
| TIP-005 | Recuo 1,25 cm **ou** 1,5 cm entre parágrafos | obrigatória | Erro | escolha do usuário entre as duas formas |
| TIP-006 | Notas de rodapé 10/11 pt, simples | obrigatória | Erro | manual |
| TIT-001 | Primárias: 12 pt, caixa alta, negrito, sem recuo | obrigatória | Erro | assistida |
| TIT-002 | Secundárias: 12 pt, sem negrito, sem recuo | obrigatória | Erro | assistida |
| TIT-003 | Secundárias só com inicial maiúscula | obrigatória | Atenção | manual |
| TIT-004 | Seção primária em nova página (hipótese) | obrigatória | Atenção | — |
| CIT-001 | Citação longa: recuo 4 cm, 10/11 pt, simples | condicional | Atenção | assistida |
| NUM-001 | Campo PAGE no cabeçalho, à direita | obrigatória | Atenção | manual |
| EST-001 | Marcos INTRODUÇÃO e REFERÊNCIAS | informativa | Atenção | manual |
| EST-002 | Ficha catalográfica depende do curso | condicional | Atenção | manual |
| SUM-001 | Sumário (hipótese) | obrigatória | Atenção | — |
| REF-001 | Referências à esquerda, espaço simples | obrigatória | Erro | segura |

## Alternativas válidas (`fix_options`)

Quando a norma aceita mais de uma forma, a ocorrência não traz `fix`, e sim `fix_options`. A correção só é aplicada com a escolha explícita (`choices` na API, `--escolha ID=opcao` na linha de comando, botões na interface). O histórico registra a opção.

## Abrangência (PROFILE-001)

Cada ocorrência informa `scope_label` (Diretrizes gerais da UFMG, ABNT ou verificação técnica) e `normative_force_label`. O perfil traz `scope_notice`, exibido em todo diagnóstico: as Diretrizes gerais não cobrem exigências do curso, da unidade ou do orientador.

## Testes de lógica com conferência simulada

Para testar verificações e correções sem ativar regras, `tests/conftest.py` monta em memória uma cópia do perfil com as regras `source_located` marcadas como `human_verified` e ID terminado em `__SIMULACAO_DE_TESTE`. Os arquivos não mudam. Há testes que confirmam que o perfil real não gera ocorrência normativa.

## Como ativar uma regra

1. Conferir a fonte na página indicada (`documentation/VERIFICACAO_HUMANA.md`).
2. Corrigir o valor esperado, se divergir.
3. Mudar para `human_verified` com localização exata, data e método; `enabled: true`.
4. Rodar `scripts/run_tests.sh`.

## Camadas e conflitos

O perfil declara ABNT → instituição → curso → trabalho. Hoje nenhuma camada normativa está ativa, então não há conflito. Quando houver, a regra de projeto continua: nunca escolher em silêncio; mostrar as fontes e pedir decisão.
