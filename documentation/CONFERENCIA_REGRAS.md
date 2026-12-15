# Conferência normativa: fichas para aprovação

Gerado por `scripts/conference.py ficha` a partir dos arquivos de regra. Não edite à mão.

19 regras com conteúdo conferido por pessoa (Diretrizes UFMG, 3. ed., 2025, seção 2.2) e verificação implementada: 14 ativa(s) (UFMG-PAG-001, UFMG-PAG-002, UFMG-PAG-003, UFMG-PAG-004, UFMG-PAG-005, UFMG-PAG-006, UFMG-TIP-001, UFMG-TIP-002, UFMG-TIP-003, UFMG-TIP-004, UFMG-TIP-005, UFMG-TIT-003, UFMG-CIT-001, UFMG-CIT-002), 2 com registro completo mas desligada(s) (UFMG-TIT-001, UFMG-TIT-002) e 3 com registro incompleto (UFMG-TIP-006, UFMG-TIP-007, UFMG-NUM-002). O estado de cada uma está na ficha dela, abaixo.

**Como aprovar:** preencha `documentation/conferencia/evidencias_modelo.json` (uma entrada por regra) copiando o trecho da fonte. Depois rode `python3 scripts/conference.py aplicar documentation/conferencia/evidencias_modelo.json` para ver o resultado e, se estiver certo, repita com `--gravar`. Aplicar evidência não liga nem desliga regra alguma; ligar cada uma é uma autorização separada.

Sobre o trecho literal: registre só a frase que fundamenta a regra, com a citação da fonte, e não páginas inteiras.

## Quadro

| ID | Regra | Estado | Classificação atual | Gravidade | Correção | Falta |
|---|---|---|---|---|---|---|
| UFMG-PAG-001 | Papel A4 | ativa | obrigatória | Erro | safe | 0 item(ns) |
| UFMG-PAG-002 | Margem superior | ativa | obrigatória | Erro | safe | 0 item(ns) |
| UFMG-PAG-003 | Margem esquerda | ativa | obrigatória | Erro | safe | 0 item(ns) |
| UFMG-PAG-004 | Margem inferior | ativa | obrigatória | Erro | safe | 0 item(ns) |
| UFMG-PAG-005 | Margem direita | ativa | obrigatória | Erro | safe | 0 item(ns) |
| UFMG-PAG-006 | Orientação da página | ativa | condicional | Atenção | none | 0 item(ns) |
| UFMG-TIP-001 | Família tipográfica do texto | ativa | recomendada | Atenção | assisted | 0 item(ns) |
| UFMG-TIP-002 | Tamanho da fonte do texto | ativa | recomendada | Atenção | assisted | 0 item(ns) |
| UFMG-TIP-003 | Entrelinha do texto | ativa | recomendada | Atenção | assisted | 0 item(ns) |
| UFMG-TIP-004 | Alinhamento do texto | ativa | recomendada | Atenção | assisted | 0 item(ns) |
| UFMG-TIP-005 | Separação de parágrafos | ativa | obrigatória | Erro | assisted | 0 item(ns) |
| UFMG-TIP-006 | Notas de rodapé: fonte menor e espaço simples | desligada | obrigatória (provisória) | Erro | none | 6 item(ns) |
| UFMG-TIP-007 | Legendas e fontes de ilustrações e tabelas: fonte menor e espaço simples | desligada | obrigatória (provisória) | Erro | assisted | 6 item(ns) |
| UFMG-TIT-001 | Títulos de seções primárias | desligada | obrigatória | Erro | assisted | 0 item(ns) |
| UFMG-TIT-002 | Títulos de seções secundárias a quinárias: sem negrito e sem recuo | desligada | obrigatória | Erro | assisted | 0 item(ns) |
| UFMG-TIT-003 | Títulos de seções secundárias a quinárias: só a primeira letra maiúscula | ativa | obrigatória | Atenção | none | 0 item(ns) |
| UFMG-CIT-001 | Citação longa: fonte menor e espaço simples | ativa | condicional | Atenção | assisted | 0 item(ns) |
| UFMG-CIT-002 | Citação longa: recuo de 4 cm (recomendação) | ativa | recomendada | Atenção | assisted | 0 item(ns) |
| UFMG-NUM-002 | Número de página: fonte menor | desligada | obrigatória (provisória) | Erro | none | 6 item(ns) |

## UFMG-PAG-001 — Papel A4

- **Texto da regra cadastrada:** Papel A4, com orientação retrato como padrão.
- **Trecho literal da fonte:** “Formato: A4 na posição retrato.” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho da seção 2.2 em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Mede o tamanho do papel das seções em retrato (tolerância 0,1 cm). Divergência gera ocorrência; a correção define A4 só com autorização. Seções em paisagem ficam de fora. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Seções em paisagem não são avaliadas (podem ter papel diferente sem aviso).
  - Capa em seção com papel diferente é apontada.
- **Correção permitida:** Segura: define papel A4 (21 × 29,7 cm) nas seções em retrato indicadas; não muda texto nem orientação.
- **Estado:** ativa, com registro completo.

## UFMG-PAG-002 — Margem superior

- **Texto da regra cadastrada:** Margem superior de 3 cm.
- **Trecho literal da fonte:** “Margem: margens superior e esquerda 3 cm, e margens inferior e direita 2 cm;” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho da seção 2.2 em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Mede a margem superior de cada seção em retrato. Diferença acima de 0,05 cm gera ocorrência; a correção ajusta só a margem da seção e só com autorização. Seções em paisagem não são alteradas. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Seções da capa ou da parte pré-textual com margens próprias são avaliadas como qualquer seção em retrato.
  - Documentos com margens espelhadas ou medianiz (gutter) podem ter a margem esquerda medida de outro jeito.
  - Por ser 'safe', entra no botão 'Selecionar todas as correções seguras'; conferir as seções listadas antes.
- **Correção permitida:** Segura: altera a margem superior das seções em retrato indicadas para 3 cm.
- **Estado:** ativa, com registro completo.

## UFMG-PAG-003 — Margem esquerda

- **Texto da regra cadastrada:** Margem esquerda de 3 cm.
- **Trecho literal da fonte:** “Margem: margens superior e esquerda 3 cm, e margens inferior e direita 2 cm;” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho da seção 2.2 em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Mede a margem esquerda de cada seção em retrato. Diferença acima de 0,05 cm gera ocorrência; a correção ajusta só a margem da seção e só com autorização. Seções em paisagem não são alteradas. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Seções da capa ou da parte pré-textual com margens próprias são avaliadas como qualquer seção em retrato.
  - Documentos com margens espelhadas ou medianiz (gutter) podem ter a margem esquerda medida de outro jeito.
  - Por ser 'safe', entra no botão 'Selecionar todas as correções seguras'; conferir as seções listadas antes.
- **Correção permitida:** Segura: altera a margem esquerda das seções em retrato indicadas para 3 cm.
- **Estado:** ativa, com registro completo.

## UFMG-PAG-004 — Margem inferior

- **Texto da regra cadastrada:** Margem inferior de 2 cm.
- **Trecho literal da fonte:** “Margem: margens superior e esquerda 3 cm, e margens inferior e direita 2 cm;” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho da seção 2.2 em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Mede a margem inferior de cada seção em retrato. Diferença acima de 0,05 cm gera ocorrência; a correção ajusta só a margem da seção e só com autorização. Seções em paisagem não são alteradas. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Seções da capa ou da parte pré-textual com margens próprias são avaliadas como qualquer seção em retrato.
  - Documentos com margens espelhadas ou medianiz (gutter) podem ter a margem esquerda medida de outro jeito.
  - Por ser 'safe', entra no botão 'Selecionar todas as correções seguras'; conferir as seções listadas antes.
- **Correção permitida:** Segura: altera a margem inferior das seções em retrato indicadas para 2 cm.
- **Estado:** ativa, com registro completo.

## UFMG-PAG-005 — Margem direita

- **Texto da regra cadastrada:** Margem direita de 2 cm.
- **Trecho literal da fonte:** “Margem: margens superior e esquerda 3 cm, e margens inferior e direita 2 cm;” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho da seção 2.2 em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Mede a margem direita de cada seção em retrato. Diferença acima de 0,05 cm gera ocorrência; a correção ajusta só a margem da seção e só com autorização. Seções em paisagem não são alteradas. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Seções da capa ou da parte pré-textual com margens próprias são avaliadas como qualquer seção em retrato.
  - Documentos com margens espelhadas ou medianiz (gutter) podem ter a margem esquerda medida de outro jeito.
  - Por ser 'safe', entra no botão 'Selecionar todas as correções seguras'; conferir as seções listadas antes.
- **Correção permitida:** Segura: altera a margem direita das seções em retrato indicadas para 2 cm.
- **Estado:** ativa, com registro completo.

## UFMG-PAG-006 — Orientação da página

- **Texto da regra cadastrada:** Retrato é o padrão. A orientação paisagem pode ser usada para qualquer informação impossível de representar em retrato, não apenas quadros, figuras e tabelas.
- **Trecho literal da fonte:** “A opção paisagem poderá ser utilizada para apresentação de quadros, figuras, tabelas e/ou qualquer outra informação impossível de ser representada na posição retrato;” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** condicional (confirmada)
- **Justificativa:** Enunciado direto condicionado ao caso descrito no trecho, sem sugere-se ou recomenda-se para este item.
- **Comportamento esperado no sistema:** Lista as seções em paisagem como Atenção e pede ao usuário que confirme a necessidade. Nunca altera a orientação. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Toda seção em paisagem gera Atenção, inclusive as legítimas: o sistema pede confirmação, não julga o conteúdo.
- **Correção permitida:** Nenhuma: o sistema nunca altera a orientação.
- **Estado:** ativa, com registro completo.

## UFMG-TIP-001 — Família tipográfica do texto

- **Texto da regra cadastrada:** As Diretrizes sugerem Arial ou Times New Roman para o texto.
- **Trecho literal da fonte:** “sugere-se a fonte Arial ou Times New Roman no tamanho 12” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** recomendada (confirmada)
- **Justificativa:** O próprio trecho usa sugere-se ou recomenda-se.
- **Comportamento esperado no sistema:** Sugestão: fonte diferente de Arial ou Times New Roman no texto principal aparece como Atenção, nunca como Erro. A correção oferece as duas fontes como opções e só é feita se o usuário escolher uma delas; o sistema não escolhe. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Trechos em outra fonte por necessidade (código, símbolos, idioma com outro alfabeto) são apontados.
  - Legendas ou citações não reconhecidas como tais são tratadas como texto principal.
- **Correção permitida:** Assistida, por escolha: aplica Arial ou Times New Roman, conforme a opção escolhida, às letras dos parágrafos indicados.
- **Estado:** ativa, com registro completo.

## UFMG-TIP-002 — Tamanho da fonte do texto

- **Texto da regra cadastrada:** As Diretrizes sugerem tamanho 12 para o texto.
- **Trecho literal da fonte:** “sugere-se a fonte Arial ou Times New Roman no tamanho 12” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** recomendada (confirmada)
- **Justificativa:** O próprio trecho usa sugere-se ou recomenda-se.
- **Comportamento esperado no sistema:** Sugestão: tamanho diferente de 12 no texto principal aparece como Atenção, nunca como Erro. Correção só com escolha do usuário. Não se aplica aos elementos de fonte menor. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Citações longas sem estilo e com recuo menor que 3 cm, ou legendas fora do padrão 'Figura 1', são lidas como texto principal e apontadas por terem fonte menor.
  - Tamanho herdado de estilo de tema pode diferir do mostrado na tela em documentos do Google Docs (não validado).
- **Correção permitida:** Assistida: aplica tamanho 12 às letras dos parágrafos indicados.
- **Estado:** ativa, com registro completo.

## UFMG-TIP-003 — Entrelinha do texto

- **Texto da regra cadastrada:** As Diretrizes sugerem entrelinha 1,5 para o texto.
- **Trecho literal da fonte:** “espaçamento entre linhas de 1,5 e alinhamento justificado.” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** recomendada (confirmada)
- **Justificativa:** O próprio trecho usa sugere-se ou recomenda-se.
- **Comportamento esperado no sistema:** Sugestão: entrelinha diferente de 1,5 no texto principal aparece como Atenção, nunca como Erro. Correção só com escolha do usuário. Não se aplica aos elementos de espaçamento simples. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Entrelinha 'exatamente 18 pt' é apontada mesmo parecendo 1,5 na tela.
  - Citações longas e legendas não reconhecidas são apontadas.
- **Correção permitida:** Assistida: define entrelinha 1,5 nos parágrafos indicados.
- **Estado:** ativa, com registro completo.

## UFMG-TIP-004 — Alinhamento do texto

- **Texto da regra cadastrada:** As Diretrizes sugerem alinhamento justificado para o texto.
- **Trecho literal da fonte:** “espaçamento entre linhas de 1,5 e alinhamento justificado.” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** recomendada (confirmada)
- **Justificativa:** O próprio trecho usa sugere-se ou recomenda-se.
- **Comportamento esperado no sistema:** Sugestão: alinhamento diferente de justificado no texto principal aparece como Atenção, nunca como Erro. Correção só com escolha do usuário. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Linhas curtas centralizadas de propósito dentro do texto (fórmula digitada, epígrafe não reconhecida) são apontadas.
- **Correção permitida:** Assistida: justifica os parágrafos indicados.
- **Estado:** ativa, com registro completo.

## UFMG-TIP-005 — Separação de parágrafos

- **Texto da regra cadastrada:** Parágrafos separados por espaço de 1,5 cm entre eles ou por recuo de 1,25 cm à esquerda, sem linha de divisão. As Diretrizes não dizem se o recuo é só da primeira linha.
- **Trecho literal da fonte:** “Para a separação entre parágrafos, utilizar um espaço de 1,5 centímetros entre os parágrafos ou empregar recuo de 1,25 cm à esquerda sem a linha de divisão entre eles.” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho da seção 2.2 em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Considera conforme o parágrafo com espaço de 1,5 cm, recuo de 1,25 cm na primeira linha ou recuo esquerdo de 1,25 cm. Fora disso, gera ocorrência sem correção automática: o usuário escolhe uma das três formas. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Primeiro parágrafo depois de título, sem recuo por estilo do modelo, pode ser apontado.
  - Parágrafos que seguem figura ou tabela e itens de lista mal reconhecidos.
- **Correção permitida:** Assistida, por escolha: espaço de 1,5 cm entre parágrafos, recuo de 1,25 cm só na primeira linha ou recuo de 1,25 cm no parágrafo inteiro.
- **Estado:** ativa, com registro completo.

## UFMG-TIP-006 — Notas de rodapé: fonte menor e espaço simples

- **Texto da regra cadastrada:** Notas de rodapé em fonte 10 ou 11 e espaçamento simples. Faz parte do grupo: Fonte 10 ou 11 e espaçamento simples para citações com mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (provisória, confirmar)
- **Justificativa:** Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
- **Comportamento esperado no sistema:** Lê o tamanho e a entrelinha do texto das notas (sem o número da nota). Fora de 10/11 ou de espaço simples, gera ocorrência. Nesta branch não há correção automática de notas. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Notas com trechos em outro tamanho (URL colada) são apontadas por inteiro.
- **Correção permitida:** Nenhuma: só diagnostica (corrigir notas exige alterar outra parte do arquivo).
- **Estado:** desligada; falta para poder ativar: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

## UFMG-TIP-007 — Legendas e fontes de ilustrações e tabelas: fonte menor e espaço simples

- **Texto da regra cadastrada:** Legendas e indicação das fontes de ilustrações e tabelas em fonte 10 ou 11 e espaçamento simples. Faz parte do grupo: Fonte 10 ou 11 e espaçamento simples para citações com mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (provisória, confirmar)
- **Justificativa:** Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
- **Comportamento esperado no sistema:** Verifica tamanho (10 ou 11) e espaçamento simples das legendas e linhas de fonte. Correção só com autorização e com escolha do tamanho (10 ou 11) pelo usuário: aplica o tamanho escolhido onde estiver fora de 10/11 e espaço simples; não altera o texto. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Parágrafo do texto que começa com 'Tabela 1 mostra…' ou 'Fonte:' pode ser lido como legenda ou indicação de fonte.
  - Legendas em caixa de texto não são avaliadas.
- **Correção permitida:** Assistida, por escolha: tamanho 10 ou 11 onde estiver fora desses valores, e espaçamento simples.
- **Estado:** desligada; falta para poder ativar: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

## UFMG-TIT-001 — Títulos de seções primárias

- **Texto da regra cadastrada:** Seções primárias em caixa alta, negrito e sem recuo.
- **Trecho literal da fonte:** “primárias: fonte Arial ou Times New Roman no tamanho 12, letras em caixa alta, negritado e sem recuo;” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho da seção 2.2 em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Nos títulos de nível 1 das partes textual e pós-textual, verifica caixa alta, negrito e ausência de recuo. Correção só com autorização: aplica negrito e caixa alta como formatação e remove recuo; não muda o texto nem o tamanho. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Alcance em aberto: títulos pós-textuais sem indicativo numérico (REFERÊNCIAS, APÊNDICE) são avaliados hoje.
  - Títulos sem estilo de título não são reconhecidos (falso negativo).
- **Correção permitida:** Assistida: aplica negrito e caixa alta como formatação e remove recuo; não muda o texto nem o tamanho.
- **Pendências registradas:**
  - Alcance (pendência 5): a fonte, em leitura automatizada não conferida, descreve o formato das seções primárias (caixa alta, negrito, sem recuo) e não diz se ele vale para títulos sem indicativo numérico (ex.: REFERÊNCIAS, APÊNDICE, ANEXO, RESUMO, SUMÁRIO).
  - Comportamento atual a decidir: a regra avalia títulos de nível 1 das partes textual e pós-textual. Na pós-textual, os títulos costumam ser não numerados, o que pode estender a regra além do que a fonte diz. A regra fica bloqueada até a conferência; o alcance não foi alterado.
  - Copiar o trecho literal da seção 2.2 e registrar página impressa e página do PDF.
  - Divergência registrada por Bianca em 08/12/2026: o texto das Diretrizes e a representação gráfica (modelos) não coincidem quanto aos títulos. A divergência fica preservada; nenhuma solução normativa foi adotada, e a regra segue bloqueada até a conferência.
- **Estado:** desligada, com registro completo; ativação depende de autorização separada e da resolução das pendências registradas acima.

## UFMG-TIT-002 — Títulos de seções secundárias a quinárias: sem negrito e sem recuo

- **Texto da regra cadastrada:** Seções secundárias, terciárias, quaternárias e quinárias sem negrito e sem recuo.
- **Trecho literal da fonte:** “secundárias, terciárias, quaternárias e quinarias: mesma fonte e tamanho utilizado na seção primária, letras minúsculas, exceto a primeira, sem negrito e sem recuo;” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho da seção 2.2 em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Nos títulos de níveis 2 a 5, verifica ausência de negrito e de recuo. Correção só com autorização; não muda o texto nem o tamanho. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Modelos de curso que pedem negrito nos títulos secundários serão apontados.
  - Títulos sem estilo não são reconhecidos.
- **Correção permitida:** Assistida: remove negrito e recuo; não muda texto nem tamanho.
- **Pendências registradas:**
  - Divergência registrada por Bianca em 08/12/2026: o texto das Diretrizes e a representação gráfica (modelos) não coincidem quanto aos títulos. A divergência fica preservada; nenhuma solução normativa foi adotada, e a regra segue bloqueada até a conferência.
- **Estado:** desligada, com registro completo; ativação depende de autorização separada e da resolução das pendências registradas acima.

## UFMG-TIT-003 — Títulos de seções secundárias a quinárias: só a primeira letra maiúscula

- **Texto da regra cadastrada:** Seções secundárias, terciárias, quaternárias e quinárias em minúsculas, exceto a primeira letra.
- **Trecho literal da fonte:** “secundárias, terciárias, quaternárias e quinarias: mesma fonte e tamanho utilizado na seção primária, letras minúsculas, exceto a primeira, sem negrito e sem recuo;” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho da seção 2.2 em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Sinaliza como Atenção títulos de níveis 2 a 5 escritos todo em maiúsculas ou com caixa alta aplicada. Nunca corrige, porque exigiria reescrever o texto (nomes próprios e siglas mantêm maiúsculas). Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Títulos formados só por siglas ou nomes próprios em maiúsculas (ex.: '2.1 ABNT E UFMG') são apontados.
- **Correção permitida:** Nenhuma: corrigir exigiria reescrever o texto.
- **Estado:** ativa, com registro completo.

## UFMG-CIT-001 — Citação longa: fonte menor e espaço simples

- **Texto da regra cadastrada:** Citações com mais de três linhas em fonte 10 ou 11 e espaçamento simples. Faz parte do grupo: Fonte 10 ou 11 e espaçamento simples para citações com mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas.
- **Trecho literal da fonte:** “para citações de mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas: fonte Arial ou Times New Roman no tamanho (10 ou 11) com espaçamento simples.” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** condicional (confirmada)
- **Justificativa:** Enunciado direto condicionado ao caso descrito no trecho, sem sugere-se ou recomenda-se para este item.
- **Comportamento esperado no sistema:** Nos parágrafos reconhecidos como citação longa, verifica tamanho 10/11 e espaço simples. Ocorrência como Atenção, pedindo confirmação de que é citação com mais de três linhas. Correção só com autorização e com escolha do tamanho (10 ou 11) pelo usuário. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - A citação longa é reconhecida por estilo ou recuo de 3 cm ou mais: parágrafos recuados que não são citação entram; citações sem recuo ficam de fora.
  - O número de linhas (mais de três) não é contado; depende da renderização.
- **Correção permitida:** Assistida, por escolha: tamanho 10 ou 11 onde estiver fora desses valores, e espaçamento simples.
- **Estado:** ativa, com registro completo.

## UFMG-CIT-002 — Citação longa: recuo de 4 cm (recomendação)

- **Texto da regra cadastrada:** Para citações com mais de três linhas, as Diretrizes recomendam recuo de 4 cm à esquerda.
- **Trecho literal da fonte:** “Para as citações de mais de três linhas recomenda-se o uso de recuo à esquerda, de 4 centímetros;” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** recomendada (confirmada)
- **Justificativa:** O próprio trecho usa sugere-se ou recomenda-se.
- **Comportamento esperado no sistema:** Nos parágrafos reconhecidos como citação longa, verifica o recuo esquerdo de 4 cm. Ocorrência como Atenção; correção só se o usuário marcar. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Mesma detecção de CIT-001: parágrafos recuados que não são citação.
- **Correção permitida:** Assistida: aplica recuo de 4 cm à esquerda.
- **Estado:** ativa, com registro completo.

## UFMG-NUM-002 — Número de página: fonte menor

- **Texto da regra cadastrada:** Paginação em fonte 10 ou 11. Faz parte do grupo: Fonte 10 ou 11 e espaçamento simples para citações com mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (provisória, confirmar)
- **Justificativa:** Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
- **Comportamento esperado no sistema:** Lê o tamanho do número exibido pelo campo de página nos cabeçalhos e rodapés. Fora de 10 ou 11, gera ocorrência. Só diagnostica: corrigir exigiria alterar o cabeçalho, o que a conferência de integridade não autoriza nesta versão. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Cabeçalho de primeira página diferente ou de páginas pares e ímpares: cada um é avaliado.
  - Tamanho herdado do estilo Cabeçalho, se o número não tiver tamanho próprio.
- **Correção permitida:** Nenhuma: só diagnostica (corrigir exige alterar o cabeçalho, fora do que a integridade autoriza).
- **Estado:** desligada; falta para poder ativar: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).
