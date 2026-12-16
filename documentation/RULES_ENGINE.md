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
| `source` | Instituição, documento (título completo), edição, ano, `section`, `page_printed` e `page_pdf` (`{status, value, note}`), `locator` (sem número de página), trecho literal. |
| `normative_layer`, `abnt_basis` | Origem da exigência e correspondência com a ABNT, só com evidência. |
| `criteria` (opcional) | Critérios internos `normative` ou `technical`, com base e se estão implementados (NUM-001, SUM-001). |
| `open_questions` (opcional) | Pendências documentais mostradas nas fichas. |
| `false_positive_risks`, `correction_scope` (opcionais) | Riscos conhecidos de falso positivo e o que a correção faz; aparecem em `CONFERENCIA_REGRAS.md`. |
| `confidence` | `high`, `medium`, `low`. |
| `validation` | `status`, `last_verified_at`, `method`, `tests`. |
| `enabled` | Só `true` com `human_verified` (ou `auxiliary_check` para verificação técnica). |

## Trava de validação (REGRA-001 e REGRA-002)

Duas camadas, independentes:

1. **Carregador** (`loader.validate_rule`) recusa o perfil se:
   - uma regra ativa não estiver em `human_verified` ou `auxiliary_check`;
   - `human_verified` vier sem `source.section`, `validation.last_verified_at` ou `validation.method`;
   - `auxiliary_check` tiver norma ou fonte que não seja o próprio NORMALIZA;
   - `source_located` vier sem nenhum local (seção, `locator` ou página com número ou nota);
   - houver campos antigos (`source.page`, `source.location`, `source.norm`), página com número fora do status `recorded`, `not_applicable`/`unavailable` sem justificativa, ou `locator` com número de página;
   - `recommended`/`informational` forem `error`/`critical` ou tiverem correção `safe`;
   - `conditional` for `error`/`critical`;
   - houver campos ausentes, valores inválidos ou IDs repetidos.
2. **Motor** (`engine.diagnose`) só executa `human_verified` e `auxiliary_check`, mesmo que receba um perfil montado em memória. As demais aparecem como "não aplicada (aguarda conferência humana da fonte)".

Quando há regras travadas, o diagnóstico traz o aviso: *a ausência de ocorrências nessas regras não significa conformidade*.

## Registro de conferência exigido para ativar

| Campo | Onde fica |
|---|---|
| Trecho exato da fonte | `source.excerpt` + `source.excerpt_verified: true` |
| Publicação | `source.document` (título completo), `source.edition`, `source.year` |
| Seção ou subseção | `source.section` |
| Página impressa | `source.page_printed`: `recorded`, `not_applicable` ou `unavailable` (com justificativa); `pending` bloqueia |
| Página do PDF | `source.page_pdf`: idem |
| Localização suficiente | seção e ao menos uma página registrada; se nenhuma paginação se aplica, `locator` |
| Classificação (obrigatória, recomendada, condicional) | `normative_force` + `normative_force_confirmed: true` + `normative_force_basis` |
| Validação humana | `validation.status: human_verified`, `verified_by`, `last_verified_at`, `method` |
| Exceções e observações | `exceptions` |
| Comportamento esperado do motor | `engine_behavior` |

Página impressa e página do PDF nunca são confundidas nem estimadas: só `recorded` tem número, e a falta justificada de uma delas não bloqueia (`tests/rules_engine/test_source_pages.py`). A análise que precedeu a mudança está em `documentation/ANALISE_IMPACTO_CONTRATO_PAGINAS.md`.

O critério está numa função única, `rules_engine/verification.py` (`execution_gaps`), usada pelo carregador (recusa `enabled: true` com lacunas) e pelo motor (não executa regra desligada ou com lacunas, inclusive em perfis montados em memória). Os dois não podem divergir: `tests/rules_engine/test_record_parity.py` remove cada item do registro, um por vez, e confirma que o carregador recusa e o motor bloqueia, sem ocorrência nem correção. Também bloqueia regra normativa marcada como `auxiliary_check`.

Proteção contra regressão (`tests/rules_engine/test_verification_contract.py`): o teste guarda uma cópia independente da lista de exigências, do mínimo para `human_verified` e dos status executáveis; remover, renomear ou afrouxar um item quebra o teste. Também confirma que carregador e motor usam o mesmo objeto de função, que uma exigência nova acrescentada só em `verification.py` passa a valer nos dois fluxos, e que nenhum dos dois testa campos do registro por conta própria. Quatro sabotagens deliberadas (remover a exigência de método, afrouxar a conferência literal, recolocar cópia local no motor, embrulhar a função) foram detectadas pela suíte antes do commit. O registro legível de cada regra está em `documentation/VERIFICACAO_HUMANA.md`.

## Estado atual das regras (08/12/2026)

- **Inventário:** 27 regras cadastradas, 26 normativas e 1 técnica, 25 ativas em 16/12/2026. Origem e histórico de cada uma: `documentation/INVENTARIO_REGRAS.md`.
- **Conferência de Bianca (seção 2.2; "página 8" sem indicar se impressa ou do PDF, por isso as duas páginas estão pendentes):** 19 regras com conteúdo conferido (`human_verified`, `verified_by: Bianca`), já com os ajustes dela:
  - retrato é o padrão; paisagem pode ser usada para qualquer informação impossível de representar em retrato;
  - fonte Arial ou Times New Roman, tamanho 12, entrelinha 1,5 e justificado são **sugestões** (`recommended`, confirmadas): nunca geram Erro nem correção automática sem escolha;
  - separação de parágrafos: espaço de 1,5 cm **ou** recuo de 1,25 cm à esquerda, sem impor "primeira linha"; o motor aceita as duas leituras do recuo e o usuário escolhe na correção;
  - fonte 10 ou 11 e espaço simples para citações longas, notas, paginação, legendas e fontes de ilustrações/tabelas (regras TIP-006, TIP-007, CIT-001, NUM-002); recuo de 4 cm da citação longa é **recomendação** (CIT-002);
  - títulos: primária em caixa alta, negrito, sem recuo; secundária a quinária com só a primeira letra maiúscula, sem negrito, sem recuo; o tamanho do título não é exigido porque não foi confirmado.
- **Ainda desligadas:** falta colar o trecho literal de cada regra e confirmar as classificações provisórias.
- **Só localizadas (leitura automatizada não conferida):** NUM-001 (numeração, não mencionada na conferência), EST-001, EST-002 ("página 10"), REF-001 ("página 29"); os números ficam só em nota.
- **Hipóteses:** TIT-004, SUM-001.
- **Roda hoje:** só PAG-007, verificação técnica sem força normativa.

## Origem da exigência e correspondência com a ABNT

Cada regra tem dois eixos separados:
- `normative_force`: obrigatória, recomendada, condicional ou informativa;
- `normative_layer`: de onde vem a exigência. Os valores são `abnt_requirement` (norma ABNT), `ufmg_guideline` (Diretrizes UFMG), `course_unit_specific` (curso, unidade ou orientador), `normaliza_technical` (verificação técnica) e `undetermined` (origem não determinada).

`abnt_basis` só cita norma ABNT com `status: verified` e evidência completa: norma e edição, seção, página impressa (quando houver), página do PDF, trecho literal confirmado, quem conferiu e quando. Evidência parcial sem `verified` é recusada. Sem isso fica `not_established`, e nada é mostrado como "base". O carregador recusa `source.norm`, norma sem evidência e camada incoerente com a fonte. O motor não executa regra com origem não determinada.

## Regra cadastrada, carregada, implementada e executada

Uma regra pode estar cadastrada e carregada (desligada) sem que sua verificação exista no motor. O critério único (`execution_gaps`) exige que `check` exista em `CHECKS`. Sem isso, o carregador recusa `enabled: true` e o motor bloqueia a regra. `rules_engine/inventory.py` mostra os estágios de cada regra. Hoje só TIT-004 não tem verificação (NUM-002 e os critérios técnicos de SUM-001 foram implementados em `3110ca5`; SUM-001 continua bloqueada por origem não determinada). `tests/rules_engine/test_declared_vs_executed.py` exige uma sonda de violação para cada regra implementada. Detalhes em `documentation/CORRECOES_2026-12-08_INVENTARIO_E_MOTOR.md`.

## Alternativas válidas (`fix_options`)

Quando a norma aceita mais de uma forma, a ocorrência não traz `fix`, e sim `fix_options`. É o caso da separação de parágrafos, da fonte (Arial ou Times New Roman) e do tamanho da fonte menor (10 ou 11). Nenhuma regra declara padrão entre alternativas. A correção só é aplicada com a escolha explícita (`choices` na API, `--escolha ID=opcao` na linha de comando, botões na interface). O histórico registra a opção.

## Abrangência (PROFILE-001)

Cada ocorrência informa `scope_label` (Diretrizes gerais da UFMG, ABNT ou verificação técnica) e `normative_force_label`. O perfil traz `scope_notice`, exibido em todo diagnóstico: as Diretrizes gerais não cobrem exigências do curso, da unidade ou do orientador.

## Testes de lógica com conferência simulada

Para testar verificações e correções sem ativar regras, `tests/conftest.py` monta em memória uma cópia do perfil com as regras `source_located` marcadas como `human_verified` e ID terminado em `__SIMULACAO_DE_TESTE`. Os arquivos não mudam. Há testes que confirmam que o perfil real não gera ocorrência normativa.

## Como ativar uma regra

1. Conferir a fonte na página indicada (`documentation/VERIFICACAO_HUMANA.md`).
2. Corrigir o valor esperado, se divergir.
3. Registrar seção, página impressa e página do PDF (ou a justificativa de cada uma não se aplicar), trecho literal, quem conferiu, data e método; `human_verified`; `enabled: true` só com autorização.
4. Rodar `scripts/run_tests.sh`.

## Conferência e aprovação

`scripts/conference.py ficha` gera `CONFERENCIA_REGRAS.md` e o modelo `conferencia/evidencias_modelo.json`. `scripts/conference.py aplicar ARQUIVO [--gravar]` grava as evidências preenchidas por pessoa depois de validar cada regra pelo carregador. Esse comando nunca liga uma regra.

## Fichas de verificação

`documentation/VERIFICACAO_HUMANA.md` é gerado por `scripts/verification_checklist.py`, e um teste falha se estiver desatualizado. Cada ficha separa cinco etapas:
1. validação técnica da implementação;
2. localização da fonte;
3. conferência literal;
4. aprovação humana;
5. autorização para ativação.

Corrigir a estrutura técnica de uma regra não a marca como conferida.

## Critérios técnicos dentro de regras normativas

Quando uma regra mistura exigência da fonte e técnica do NORMALIZA (NUM-001, SUM-001), `criteria` declara cada parte. A ocorrência técnica sai rotulada como "Critério técnico do NORMALIZA (não é exigência da fonte)", com força "não normativa" e gravidade de sugestão. Usar campo automático (PAGE, TOC) nunca é apresentado como obrigação (`tests/rules_engine/test_criteria.py`).

## Camadas e conflitos

O perfil declara ABNT → instituição → curso → trabalho. Hoje nenhuma camada normativa está ativa, então não há conflito. Quando houver, a regra de projeto continua: nunca escolher em silêncio; mostrar as fontes e pedir decisão.
