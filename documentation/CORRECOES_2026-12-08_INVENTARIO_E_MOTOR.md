# Correções de 08/12/2026: inventário, motor e origem das regras

**Branch:** `fix/inventario-e-coerencia-motor`, criada a partir de `audit/review-findings-and-safety-gate` (`5643506`). Não foi enviada ao GitHub nem integrada à `main`.

**Restrições cumpridas:**
- nenhuma regra normativa foi ligada;
- nenhuma classificação mudou (força normativa, confirmação, gravidade, automação, status de validação);
- nenhuma regra foi excluída ou renomeada;
- nenhum trecho, página ou associação normativa foi acrescentado.

A comparação com `5643506`, campo a campo, mostra que só mudaram `abnt_basis`, `normative_layer`, `source` (retirada de `norm` e, em TIT-004 e SUM-001, da instituição presumida), `description`, `engine_behavior` e `expected_value` (retirada dos padrões `default_fix*`).

## Comparação geral

| Item | Antes (`5643506`) | Depois |
|---|---|---|
| Regras cadastradas | 26 (documentação dizia 22 normativas e 18 conferidas) | 26: 25 normativas e 1 técnica; documentação corrigida (19 conferidas) e conferida por teste |
| Regras ligadas | só PAG-007 (técnica) | só PAG-007 (técnica) |
| Ligar regra sem verificação no motor | aceito pelo carregador; o motor marcava `not_implemented` | recusado pelo carregador e bloqueado pelo motor, pelo critério único |
| Norma ABNT nas regras | 25 regras com `source.norm` atribuída sem conferência | nenhuma; correspondência registrada como "não estabelecida" |
| Origem da exigência | só a instituição da fonte | camada própria (ABNT, UFMG, curso/unidade, técnica, não determinada), separada da força |
| TIP-001 (Arial ou Times) | impunha a fonte predominante ou Times New Roman | as duas fontes são opções, e o usuário escolhe |
| Fonte menor (10 ou 11) | impunha 10 pt | 10 e 11 são opções, e o usuário escolhe |
| Textos das ocorrências | PAG-006 restringia paisagem; TIP-004 dizia "deve" | acompanham a regra conferida e a força declarada |
| Testes (sem interface) | 255 | 392 |
| Teste de interface (Playwright) | passa | passa |

## 1. Inventário: 22 ou 25 regras

**Problema.** O README e as fichas falavam em 22 regras normativas, mas o perfil tem 25, mais uma técnica. O RULES_ENGINE dizia 18 regras conferidas, mas são 19.

**Evidência.** O histórico do Git mostra 23 regras na v0.1 (`5de5d81`): 22 normativas e PAG-007. O commit da conferência (`26c2cfb`) acrescentou três. Entre esses dois pontos, nenhuma regra foi excluída ou renomeada.

**Origem das três regras novas.** Todas vêm do ponto 4 da conferência.

| Regra | O que é | Duplica? |
|---|---|---|
| CIT-002 | Subdivisão de CIT-001. O recuo de 4 cm é recomendação, então não pode dividir a força normativa com fonte e espaçamento. | Não. Mesmo alvo, outro aspecto. |
| TIP-007 | Cobertura nova: legendas e fontes de ilustrações e tabelas. | Não. Usa a mesma função de CIT-001, mas sobre outros parágrafos. |
| NUM-002 | Cobertura nova: tamanho do número de página. | Não. NUM-001 verifica o campo e o alinhamento. |

**Correção aplicada.**
- `documentation/INVENTARIO_REGRAS.md` traz a tabela das 26 regras, a origem de cada uma e o histórico de versões.
- README e RULES_ENGINE foram corrigidos.

**Testes** (`tests/rules_engine/test_inventory.py`):
- a tabela tem exatamente as regras do perfil;
- as contagens batem;
- as três regras novas estão marcadas;
- duas regras com a mesma verificação não podem olhar os mesmos parágrafos.

**Decisão pendente.** O grupo "fonte 10 ou 11 e espaçamento simples" está em quatro regras (CIT-001, TIP-006, TIP-007, NUM-002). As alternativas estão no inventário: manter quatro regras ou juntar numa só. Nada foi mudado.

## 2. Regra cadastrada, carregada e executada (TIT-004, SUM-001, NUM-002)

**Problema.** O carregador aceitava `enabled: true` numa regra com registro completo, mesmo quando a verificação declarada em `check` não existia no motor.

**Evidência.** `CHECKS`, em `backend/rules_engine/checks.py`, não tem `title.primary_new_page` (TIT-004), `toc.consistency` (SUM-001) nem `pagination.number_size` (NUM-002). O motor tinha um ramo `not_implemented` que só registrava a falta.

**O que cada regra deveria verificar:**

| Regra | O que deveria verificar | Implementação | Fonte |
|---|---|---|---|
| TIT-004 | Cada título de seção primária começa em nova página (quebra de página ou de seção antes do título). | Ausente. | Não localizada: pista de pesquisa, origem não determinada. |
| SUM-001 | O sumário é um campo automático (TOC) e suas entradas correspondem aos títulos do documento. | Ausente. | Não localizada: pista de pesquisa, origem não determinada. |
| NUM-002 | O número de página (campo PAGE nos cabeçalhos) está em fonte 10 ou 11. | Ausente. | Conteúdo conferido por Bianca (Diretrizes, seção 2.2, p. 8); falta o trecho literal. |

**Correção aplicada.** É a mais segura porque usa um critério só, não uma lista paralela.
- O critério único `verification.execution_gaps` passa a exigir que a verificação exista em `CHECKS`, o mesmo registro que o motor usa.
- O carregador recusa ligar a regra; o motor a bloqueia mesmo num perfil montado em memória.
- A regra continua podendo ser cadastrada e carregada desligada.
- O motivo aparece no diagnóstico ("Verificação não implementada no motor…").
- O resumo conta `rules_not_implemented`.
- `rules_engine/inventory.py` mostra, para cada regra, os estágios cadastrada, carregada, implementada, executável e executada.

Nenhuma verificação foi criada para essas três regras.

**Testes:**
- `tests/rules_engine/test_implementation_gate.py`:
  - exatamente essas três estão sem verificação, e a ficha delas diz isso;
  - o carregador recusa ligá-las, mesmo com registro completo;
  - o motor as bloqueia num perfil em memória;
  - tirar uma verificação do motor bloqueia a regra nos dois fluxos;
  - um nome de verificação inventado é bloqueado;
  - os estágios são encaixados (executada ⊂ executável ⊂ implementada);
  - mesmo com conferência simulada para tudo, as três não rodam.
- `test_verification_contract.py`: a exigência de implementação entrou no contrato, e o registro consultado é o mesmo objeto do motor.
- Sabotagem: retirar a exigência de `execution_gaps` gera 11 falhas na suíte.

**Proposta para implementar depois (não aplicada).** Cada verificação nova entra com a sonda de violação em `test_declared_vs_executed.py`, que hoje exige sonda para toda regra implementada. Para NUM-002, a proposta é ler o tamanho dos trechos do campo PAGE nos cabeçalhos, com opções 10 e 11. TIT-004 e SUM-001 só depois de a fonte ser localizada.

## 3. Associações entre UFMG e ABNT

**Problema.** Todas as regras normativas tinham `source.norm` ("ABNT NBR 14724:2024", "6024:2012", "10520:2023", "6023:2025", "6027:2012"), exibida ao usuário como "base". As associações foram feitas pelo NORMALIZA, sem conferência na norma. TIT-004 e SUM-001 também tinham "ABNT" como instituição da fonte, sem a fonte localizada.

**Evidência:**
- antes, os arquivos de regra tinham `source.norm` em 25 regras;
- `engine.source_label` acrescentava "base: …" a cada ocorrência;
- nenhum registro tinha trecho ou localização na norma.

**Correção aplicada.** São dois eixos separados.

| Eixo | Campo | Valores |
|---|---|---|
| De onde vem a exigência | `normative_layer` | `abnt_requirement` (exigência expressa em norma ABNT), `ufmg_guideline` (orientação ou adaptação institucional da UFMG), `course_unit_specific` (curso, unidade ou orientador), `normaliza_technical` (técnica), `undetermined` (não determinada) |
| Quanto ela obriga | `normative_force` (já existia) | `required` (obrigatória), `recommended` (recomendação), `conditional` (exigência condicional), `informational` (informação complementar) |

`abnt_basis` registra a correspondência com a ABNT. Só com `status: verified` e evidência completa (norma, localização, trecho conferido) a norma pode ser citada. Sem evidência, fica `not_established`, com a pendência escrita.

**Estado registrado** (sem interpretação: só retira o que não tinha evidência):
- 23 regras com fonte UFMG estão em `ufmg_guideline`, com correspondência ABNT não estabelecida;
- PAG-007 está em `normaliza_technical`;
- TIT-004 e SUM-001 estão com origem não determinada; a descrição virou pista de pesquisa explícita.

**Regras novas do carregador.** Ele recusa:
- `source.norm`;
- norma sem evidência;
- correspondência "conferida" incompleta;
- exigência ABNT com fonte UFMG;
- instrução de curso com fonte UFMG ou ABNT;
- origem não determinada em regra localizada ou conferida;
- regra normativa disfarçada de técnica.

O motor bloqueia origem não determinada ou incoerente pelo critério único.

**O que o usuário vê.** Ocorrências, relatório e interface mostram a camada e a linha "Norma ABNT: correspondência não estabelecida (pendente de conferência)". O aviso de abrangência do perfil deixou de dizer que aplica normas ABNT.

**Testes:**
- `tests/rules_engine/test_normative_layers.py`, 20 casos:
  - estado do perfil;
  - cada recusa do carregador;
  - bloqueio no motor;
  - controle positivo com dados fictícios;
  - nenhuma ocorrência ou relatório cita NBR sem conferência.
- Contrato atualizado: as camadas, os status e a evidência exigida têm cópia independente.

**Pendência.** Para cada regra, conferir se a norma ABNT tem a mesma exigência. Só então registrar `abnt_basis` como `verified`, com trecho e localização.

## 4. TIP-001 e outras alternativas impostas

**Problema:**
- TIP-001 corrigia para a fonte predominante ou, sem ela, para Times New Roman (`default_fix`);
- CIT-001 e TIP-007, que aceitam 10 ou 11, corrigiam para 10 (`default_fix_size_pt`).

**Correção aplicada:**
- cada alternativa virou uma opção (`fix_options`), e a correção é recusada sem escolha;
- a ordem das fontes só informa qual já predomina;
- `default_fix*` saiu das regras;
- o corretor `format_long_quote` foi removido: nenhuma verificação o usava desde a divisão de CIT-001, e ele aplicava recuo e tamanho sem escolha.

**Testes** (`tests/formatting/test_alternatives.py`):
- nenhuma regra declara padrão entre alternativas;
- toda regra com alternativas oferece todas;
- correção sem escolha é recusada;
- Arial e Times New Roman, 10 e 11, são aplicados como escolhidos e aceitos na nova análise.

## 5. Regra declarada e regra executada

**Testes novos** (`tests/rules_engine/test_declared_vs_executed.py`):
- toda regra implementada tem uma sonda (um documento que a viola), e o motor precisa acusar a ocorrência;
- o documento conforme não gera ocorrência;
- a automação declarada é a oferecida;
- todo corretor é alcançável;
- recomendação nunca é redigida como obrigação nem vira erro;
- mudar o valor esperado na regra muda a verificação e a correção.

**Problemas encontrados e corrigidos por esses testes:**
- **PAG-006:** a ocorrência restringia paisagem a "ilustrações e tabelas", contra a conferência ("qualquer informação impossível de representar em retrato").
- **TIP-004:** recomendação redigida como "O texto principal deve ser justificado".
- **TIP-002, TIP-003, TIP-004, CIT-002:** valores e força estavam fixos no texto do código; agora vêm da regra.
- **TIP-002:** mostrava "12 pt" com ponto decimal quando o valor não era inteiro.

**Sabotagens conferidas antes do commit:**
- recolocar "deve" no texto de uma recomendação: 1 falha;
- tirar a exigência de origem do critério único: 7 falhas;
- TIP-001 voltar a impor uma fonte: 4 falhas;
- acrescentar um corretor órfão: 1 falha;
- tirar a exigência de implementação: 11 falhas.

## Testes executados

- `python3 -m pytest tests --ignore=tests/e2e`: **392 passaram**, 0 falhas (antes: 255).
- `NORMALIZA_E2E=1 python3 -m pytest tests/e2e`: **1 passou**.
- `npx tsc --noEmit` no frontend: sem erros.

## Pendências que exigem decisão de Bianca

1. **Grupo de fonte menor:** manter as quatro regras ou juntar numa só (ver inventário).
2. **Página impressa ou do PDF:** o campo `source.page` (hoje 8) não diz qual é.
   - Opção A: dois campos (`page_printed` e `page_pdf`), ambos exigidos para executar.
   - Opção B: só a página impressa, com nota quando diferir do PDF.
   - Mudar isso altera o contrato do registro.
3. **NUM-001 e SUM-001 misturam exigência normativa com critério técnico** (campo automático, sumário gerado por campo).
   - Opção A: separar a parte técnica em verificação auxiliar.
   - Opção B: manter junto, marcando o critério técnico na ficha.
4. **EST-001 (marcos INTRODUÇÃO e REFERÊNCIAS)** funciona como verificação técnica, mas está registrada como normativa com localização vaga.
   - Opção A: reclassificar como técnica (`normaliza_technical` e `auxiliary_check`).
   - Opção B: manter normativa até a fonte ser localizada.
   - Reclassificar muda a classificação e só será feito com sua autorização.
5. **TIT-001:** confirmar na fonte se a regra das seções primárias vale também para títulos pré e pós-textuais sem indicativo numérico.
6. **EST-002:** o texto da ocorrência afirma o que as Diretrizes dizem sobre ficha catalográfica (p. 10), com base numa leitura automatizada ainda não conferida. A regra está desligada. Revisar o texto quando o trecho for conferido.
7. **Correspondência com a ABNT,** regra por regra, só com trecho e localização na norma.
