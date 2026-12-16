# Conferência normativa: fichas para aprovação

Gerado por `scripts/conference.py ficha` a partir dos arquivos de regra. Não edite à mão.

26 regras com conteúdo conferido por pessoa (Diretrizes UFMG, 3. ed., 2025) e verificação implementada: 25 ativa(s) (UFMG-PAG-001, UFMG-PAG-002, UFMG-PAG-003, UFMG-PAG-004, UFMG-PAG-005, UFMG-PAG-006, UFMG-TIP-001, UFMG-TIP-002, UFMG-TIP-003, UFMG-TIP-004, UFMG-TIP-005, UFMG-TIP-006, UFMG-TIP-007, UFMG-TIT-001, UFMG-TIT-002, UFMG-TIT-003, UFMG-CIT-001, UFMG-CIT-002, UFMG-CIT-003, UFMG-NUM-001, UFMG-NUM-002, UFMG-EST-001, UFMG-SUM-001, UFMG-RES-001, UFMG-REF-001), 1 com registro completo mas desligada(s) (UFMG-EST-002) e 0 com registro incompleto (nenhuma). O estado de cada uma está na ficha dela, abaixo.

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
| UFMG-TIP-006 | Notas de rodapé: fonte menor e espaço simples | ativa | obrigatória | Erro | none | 0 item(ns) |
| UFMG-TIP-007 | Legendas e fontes de ilustrações e tabelas: fonte menor e espaço simples | ativa | obrigatória | Erro | assisted | 0 item(ns) |
| UFMG-TIT-001 | Títulos de seções primárias | ativa | obrigatória | Erro | assisted | 0 item(ns) |
| UFMG-TIT-002 | Títulos de seções secundárias a quinárias: negrito em divergência e recuo | ativa | obrigatória | Atenção | assisted | 0 item(ns) |
| UFMG-TIT-003 | Títulos de seções secundárias a quinárias: só a primeira letra maiúscula | ativa | obrigatória | Atenção | none | 0 item(ns) |
| UFMG-CIT-001 | Citação longa: fonte menor e espaço simples | ativa | condicional | Atenção | assisted | 0 item(ns) |
| UFMG-CIT-002 | Citação longa: recuo de 4 cm (recomendação) | ativa | recomendada | Atenção | assisted | 0 item(ns) |
| UFMG-CIT-003 | Citação: sobrenome do autor com só a inicial maiúscula | ativa | obrigatória | Atenção | none | 0 item(ns) |
| UFMG-NUM-001 | Paginação: exibição e posição do número | ativa | obrigatória | Atenção | none | 0 item(ns) |
| UFMG-NUM-002 | Número de página: fonte menor | ativa | obrigatória | Erro | none | 0 item(ns) |
| UFMG-EST-001 | Partes textual e pós-textual identificáveis | ativa | informativa | Atenção | none | 0 item(ns) |
| UFMG-EST-002 | Ficha catalográfica em TCC | desligada | condicional | Atenção | none | 0 item(ns) |
| UFMG-SUM-001 | Sumário correspondente aos títulos | ativa | obrigatória | Atenção | none | 0 item(ns) |
| UFMG-RES-001 | Resumo: extensão e palavras-chave | ativa | obrigatória | Atenção | none | 0 item(ns) |
| UFMG-REF-001 | Apresentação da lista de referências | ativa | recomendada | Atenção | assisted | 0 item(ns) |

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
- **Trecho literal da fonte:** “para citações de mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas: fonte Arial ou Times New Roman no tamanho (10 ou 11) com espaçamento simples.” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Lê o tamanho e a entrelinha do texto das notas (sem o número da nota). Fora de 10/11 ou de espaço simples, gera ocorrência. Nesta branch não há correção automática de notas. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Notas com trechos em outro tamanho (URL colada) são apontadas por inteiro.
- **Correção permitida:** Nenhuma: só diagnostica (corrigir notas exige alterar outra parte do arquivo).
- **Estado:** ativa, com registro completo.

## UFMG-TIP-007 — Legendas e fontes de ilustrações e tabelas: fonte menor e espaço simples

- **Texto da regra cadastrada:** Legendas e indicação das fontes de ilustrações e tabelas em fonte 10 ou 11 e espaçamento simples. Faz parte do grupo: Fonte 10 ou 11 e espaçamento simples para citações com mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas.
- **Trecho literal da fonte:** “para citações de mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas: fonte Arial ou Times New Roman no tamanho (10 ou 11) com espaçamento simples.” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Verifica tamanho (10 ou 11) e espaçamento simples das legendas e linhas de fonte. Correção só com autorização e com escolha do tamanho (10 ou 11) pelo usuário: aplica o tamanho escolhido onde estiver fora de 10/11 e espaço simples; não altera o texto. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Parágrafo do texto que começa com 'Tabela 1 mostra…' ou 'Fonte:' pode ser lido como legenda ou indicação de fonte.
  - Legendas em caixa de texto não são avaliadas.
- **Correção permitida:** Assistida, por escolha: tamanho 10 ou 11 onde estiver fora desses valores, e espaçamento simples.
- **Estado:** ativa, com registro completo.

## UFMG-TIT-001 — Títulos de seções primárias

- **Texto da regra cadastrada:** Seções primárias numeradas da parte textual em caixa alta, negrito e sem recuo.
- **Trecho literal da fonte:** “primárias: fonte Arial ou Times New Roman no tamanho 12, letras em caixa alta, negritado e sem recuo;” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho da seção 2.2 em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Nos títulos de nível 1 numerados da parte textual, verifica caixa alta, negrito e ausência de recuo. Título sem número fica fora. Correção só com autorização. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Títulos sem estilo de título não são reconhecidos (falso negativo).
  - Exigência própria do curso pode divergir das Diretrizes gerais.
- **Correção permitida:** Assistida: aplica negrito e caixa alta como formatação e remove recuo; não muda o texto nem o tamanho.
- **Estado:** ativa, com registro completo.

## UFMG-TIT-002 — Títulos de seções secundárias a quinárias: negrito em divergência e recuo

- **Texto da regra cadastrada:** Negrito em título secundário a quinário é atenção, porque o texto da seção 2.2 pede sem negrito e a Figura 1 mostra com negrito. Recuo é erro.
- **Trecho literal da fonte:** “secundárias, terciárias, quaternárias e quinarias: mesma fonte e tamanho utilizado na seção primária, letras minúsculas, exceto a primeira, sem negrito e sem recuo;” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho da seção 2.2 em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Negrito gera atenção explicando a divergência Figura 1 versus texto, sem correção oferecida antes de conferir o curso. Recuo gera erro com correção assistida só do recuo. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Modelo de curso que pede negrito recebe atenção, não erro, justamente pela divergência.
  - Títulos sem estilo não são reconhecidos.
- **Correção permitida:** Assistida só para recuo. Negrito não tem correção oferecida até conferir a exigência do curso.
- **Estado:** ativa, com registro completo.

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

## UFMG-CIT-003 — Citação: sobrenome do autor com só a inicial maiúscula

- **Texto da regra cadastrada:** Na chamada autor-data, o sobrenome do autor vai em maiúsculas e minúsculas, com só a inicial maiúscula, também entre parênteses, como em (Silva, 2020). A forma anterior, sobrenome todo em caixa alta entre parênteses, não vale mais. Na lista de referências, no fim do trabalho, o sobrenome continua em caixa alta.
- **Trecho literal da fonte:** “NBR 10520/2023 Informação e documentação – Citações em documentos – Apresentação;” (conferido)
- **Página impressa:** 7
- **Página do PDF:** 8 — Nota: Número impresso no topo da página da seção 2, que relaciona as normativas adotadas, entre elas a de citações de 2023. — Nota: Página 8 de 35 do PDF oficial.
- **Seção:** 2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** As Diretrizes adotam a normativa de citações de 2023 e os guias de biblioteca universitária conferidos descrevem a indicação do sobrenome em maiúsculas e minúsculas como a forma vigente, sem sugere-se ou recomenda-se. A ocorrência sai como Atenção, não Erro, porque sigla de instituição pode ficar em caixa alta e o motor não distingue pessoa de sigla com certeza.
- **Comportamento esperado no sistema:** Nos parágrafos da parte textual, procura chamadas autor-data entre parênteses e narrativas e sinaliza sobrenome todo em caixa alta, inclusive caixa alta aplicada como formatação. Forma correta, como (Silva, 2020) e Silva (2020), não gera ocorrência. Sem chamada autor-data no documento, a regra consta como não aplicada. Nunca corrige sozinha, porque reescrever nome exige conferir grafia interna. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Sigla de instituição fora da lista de exceções pode ser apontada como sobrenome; por isso a ocorrência é Atenção e explica a exceção.
  - Chamada entre parênteses que não é citação, mas traz palavra em caixa alta e ano, pode ser apontada.
  - Sobrenome com grafia interna especial, como Mc ou apóstrofo, precisa de conferência manual da forma sugerida.
- **Correção permitida:** Nenhuma correção automática: sinaliza e sugere a forma com só a inicial maiúscula para conferência manual.
- **Estado:** ativa, com registro completo.

## UFMG-NUM-001 — Paginação: exibição e posição do número

- **Texto da regra cadastrada:** Numeração em algarismos arábicos no canto superior direito, contada desde a folha de rosto e exibida a partir da primeira página textual, a Introdução. Separado disso, um critério técnico do NORMALIZA sinaliza número digitado como texto; usar campo automático não é tratado como exigência da fonte.
- **Trecho literal da fonte:** “Numeração: em algarismos arábicos inserida no canto superior direito da página, a partir da primeira página textual (introdução), considerando as páginas pré-textuais. A contagem de páginas é feita a partir da folha de rosto, mas a numeração só deverá ser inserida e exibida na primeira página textual.” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Procura número de página nos cabeçalhos e confere alinhamento à direita; número só no rodapé é apontado como posição diferente; confere algarismos arábicos nas seções textuais e pós-textuais. Havendo número no cabeçalho, a página em que ele começa a aparecer é declarada não verificável sem renderização. Critério técnico, à parte e como sugestão: número digitado como texto. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Cabeçalho de primeira página diferente ou de páginas pares e ímpares pode esconder o número em parte das seções.
  - Trabalho ainda sem Introdução marcada com estilo pode ter a parte textual delimitada de forma imprecisa.
- **Correção permitida:** Nenhuma: só diagnostica, porque corrigir exigiria alterar cabeçalhos e quebras de seção.
- **Pendências registradas:**
  - A página em que a numeração começa a aparecer depende de renderização e quebras de seção, por isso é conferência manual quando há número no cabeçalho.
- **Estado:** ativa, com registro completo.

## UFMG-NUM-002 — Número de página: fonte menor

- **Texto da regra cadastrada:** Paginação em fonte 10 ou 11. Faz parte do grupo: Fonte 10 ou 11 e espaçamento simples para citações com mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas.
- **Trecho literal da fonte:** “para citações de mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas: fonte Arial ou Times New Roman no tamanho (10 ou 11) com espaçamento simples.” (conferido)
- **Página impressa:** 8
- **Página do PDF:** 9 — Nota: Número impresso no topo da página da seção 2.2. — Nota: Página 9 de 35 do PDF oficial.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** Trecho em enunciado direto, sem sugere-se ou recomenda-se, nas Diretrizes que a introdução apresenta como elementos obrigatórios para depósito no RI-UFMG.
- **Comportamento esperado no sistema:** Lê o tamanho do número exibido pelo campo de página nos cabeçalhos e rodapés. Fora de 10 ou 11, gera ocorrência. Só diagnostica: corrigir exigiria alterar o cabeçalho, o que a conferência de integridade não autoriza nesta versão. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Cabeçalho de primeira página diferente ou de páginas pares e ímpares: cada um é avaliado.
  - Tamanho herdado do estilo Cabeçalho, se o número não tiver tamanho próprio.
- **Correção permitida:** Nenhuma: só diagnostica (corrigir exige alterar o cabeçalho, fora do que a integridade autoriza).
- **Estado:** ativa, com registro completo.

## UFMG-EST-001 — Partes textual e pós-textual identificáveis

- **Texto da regra cadastrada:** A estrutura prevê Introdução no elemento textual e Referências, obrigatórias, no pós-textual. A verificação só identifica os títulos INTRODUÇÃO e REFERÊNCIAS com estilo de título, critério técnico para delimitar as partes; não encontrar os marcadores não prova que os elementos faltam, e encontrar não comprova a estrutura inteira.
- **Trecho literal da fonte:** “Elementos textuais: -Introdução; -Desenvolvimento; -Conclusão. Elementos pós-textuais: -Referências (obrigatório); -Glossário (opcional); -Apêndice (opcional); -Anexo (opcional).” (conferido)
- **Página impressa:** 10
- **Página do PDF:** 11 — Nota: Número impresso no topo da página da seção 3. — Nota: Página 11 de 35 do PDF oficial.
- **Seção:** 3 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** informativa (confirmada)
- **Justificativa:** O capítulo 3 lista a estrutura e marca referências como obrigatório, mas a verificação desta regra só identifica os marcadores INTRODUÇÃO e REFERÊNCIAS com estilo de título, critério técnico que não prova presença nem ausência dos elementos. Por isso a regra fica informativa e a ocorrência é sugestão técnica, nunca erro de estrutura.
- **Comportamento esperado no sistema:** Critério técnico: procura os títulos INTRODUÇÃO e REFERÊNCIAS com estilo de título e, sem eles, sugere marcá-los; a confiança das regras do texto é reduzida pelo analisador. A presença dos demais elementos da estrutura não é verificada nesta versão. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Introdução ou referências com outro título, ou sem estilo de título, geram sugestão mesmo existindo no trabalho.
- **Correção permitida:** Nenhuma: só sugere marcar os títulos com estilo de título.
- **Pendências registradas:**
  - Presença dos demais elementos da estrutura, como resumo, sumário e folha de rosto, não é comprovada por esta regra.
- **Estado:** ativa, com registro completo.

## UFMG-EST-002 — Ficha catalográfica em TCC

- **Texto da regra cadastrada:** Ficha catalográfica obrigatória para teses e dissertações nas Diretrizes UFMG, capítulo 3 e seção 3.2.2, página impressa 15 e página 16 do PDF. Para monografias, a fonte remete às normas vigentes nos cursos; para TCC de graduação, consulte a regra do seu curso. O sistema não marca ausência como erro sem essa informação.
- **Trecho literal da fonte:** “Ficha catalográfica (obrigatório para teses e dissertações; monografias deverão seguir normas vigentes nos cursos);” (conferido)
- **Página impressa:** 10
- **Página do PDF:** 11 — Nota: Número impresso no topo da página da seção 3. — Nota: Página 11 de 35 do PDF oficial.
- **Seção:** 3 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** condicional (confirmada)
- **Justificativa:** Obrigatória para teses e dissertações nas Diretrizes. Para monografias, a fonte remete às normas vigentes nos cursos, logo para TCC de graduação a exigência é condicional à regra do curso e não pode virar erro nem ausência apontada sem essa informação.
- **Comportamento esperado no sistema:** Não gera ocorrência em todo diagnóstico: aviso permanente como ocorrência poluiria a lista e não provaria nada sobre o documento. A informação fica nos detalhes da versão na tela, e a regra segue desligada até existir informação do curso para decidir. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Apontar ausência sem conhecer a norma do curso seria falso positivo para TCC que não exige ficha.
- **Correção permitida:** Nenhuma: depende de informação do curso e da biblioteca da unidade.
- **Pendências registradas:**
  - Decisão registrada em 2026-12-15: evidência completa, regra desligada de propósito, porque o aviso é permanente e condicional ao curso. Ativar só se o perfil passar a conhecer a regra do curso.
- **Estado:** desligada, com registro completo; ativação depende de autorização separada e da resolução das pendências registradas acima.

## UFMG-SUM-001 — Sumário correspondente aos títulos

- **Texto da regra cadastrada:** Sumário obrigatório, com as seções e subseções na mesma sequência e grafia dos títulos e subtítulos do texto, seguidos do número da folha ou página. A comparação automática ignora maiúsculas e minúsculas, porque a caixa alta pode ser só formatação; campo automático de sumário é critério técnico, não exigência da fonte.
- **Trecho literal da fonte:** “O sumário é elemento obrigatório que apresenta a enumeração das seções, subseções e demais partes do trabalho. A indicação das seções e subseções no sumário deve seguir a mesma sequência e grafia com que os títulos e subtítulos aparecem no texto, seguidos do respectivo número da folha ou página.” (conferido)
- **Página impressa:** 26
- **Página do PDF:** 27 — Nota: Número impresso no topo da página da seção 3.2.10. — Nota: Página 27 de 35 do PDF oficial.
- **Seção:** 3.2.10 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** A fonte diz elemento obrigatório e deve seguir a mesma sequência e grafia, com número da folha. A comparação automática é o meio técnico de verificar, com ocorrência como sugestão porque título sem estilo e caixa alta por formatação podem gerar divergência aparente.
- **Comportamento esperado no sistema:** Compara entradas do sumário com títulos de nível 1 a 3 da parte textual e pós-textual, apontando entrada sem título igual, título sem entrada, sequência diferente e entrada sem número de folha, sempre como sugestão. Sumário digitado sem campo automático é critério técnico separado. Sem sumário identificado, declara não verificável. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Título sem estilo de título não entra na comparação e a entrada dele parece órfã.
  - Sumário digitado sem estilo de sumário pode não ser identificado.
- **Correção permitida:** Nenhuma: só diagnostica; atualizar o sumário é ação manual no editor.
- **Pendências registradas:**
  - Grafia é comparada sem distinguir maiúsculas, porque caixa alta pode ser formatação; diferença só de caixa não é apontada.
  - Entradas de elementos pré-textuais no sumário podem aparecer como sem título correspondente.
- **Estado:** ativa, com registro completo.

## UFMG-RES-001 — Resumo: extensão e palavras-chave

- **Texto da regra cadastrada:** Resumo em língua vernácula obrigatório, de 150 a 500 palavras, com palavras-chave logo abaixo, precedidas da expressão Palavras-chave, separadas por ponto e vírgula e finalizadas por ponto. Para mais detalhes, as Diretrizes mandam consultar a normativa de resumo de 2021.
- **Trecho literal da fonte:** “O RESUMO é elemento obrigatório e consiste em um texto conciso que representa os pontos relevantes do texto, devendo conter de 150 a 500 palavras.” (conferido)
- **Página impressa:** 22
- **Página do PDF:** 23 — Nota: Número impresso no topo da página da seção 3.2.8. — Nota: Página 23 de 35 do PDF oficial.
- **Seção:** 3.2.8 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (confirmada)
- **Justificativa:** As Diretrizes dizem resumo obrigatório e faixa de 150 a 500 palavras, com palavras-chave abaixo separadas por ponto e vírgula e fechadas por ponto. A ocorrência sai como Atenção porque o bloco é identificado pelo título RESUMO e pode estar em caixa de texto ou sem estilo.
- **Comportamento esperado no sistema:** Localiza o título RESUMO, soma as palavras dos parágrafos até as palavras-chave ou o próximo título e confere a faixa de 150 a 500. Confere a linha de palavras-chave: dois-pontos, separação por ponto e vírgula e ponto final. Sem título RESUMO, declara não verificável. Nunca corrige sozinha, porque reescrever resumo é escrita da autora. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Resumo em caixa de texto ou sem título RESUMO não é localizado e a regra declara não verificável.
  - Parágrafo de outro elemento colado ao resumo, sem título entre eles, entra na contagem.
- **Correção permitida:** Nenhuma correção automática: sinaliza extensão e formato para reescrita manual.
- **Estado:** ativa, com registro completo.

## UFMG-REF-001 — Apresentação da lista de referências

- **Texto da regra cadastrada:** Recomenda-se lista de referências alinhada à esquerda, em ordem alfabética e com espaço simples entre linhas. Esta regra trata só da apresentação da lista; o conteúdo das referências não é verificado nesta versão.
- **Trecho literal da fonte:** “Para a elaboração da lista, recomenda-se que as referências estejam alinhadas à esquerda, elencadas em ordem alfabética e separadas por espaço simples (1,0) entre linhas.” (conferido)
- **Página impressa:** 29
- **Página do PDF:** 30 — Nota: Número impresso no topo da página da seção 3.4.1. — Nota: Página 30 de 35 do PDF oficial.
- **Seção:** 3.4.1 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** recomendada (confirmada)
- **Justificativa:** A fonte diz recomenda-se para alinhamento à esquerda, ordem alfabética e espaço simples. Logo é recomendação, não erro, e a correção não entra no lote de seguras. A existência da lista de referências é obrigatória, mas esta regra trata da apresentação da lista.
- **Comportamento esperado no sistema:** Nos parágrafos da lista de referências, verifica alinhamento à esquerda, espaço simples e ordem alfabética pela primeira palavra de cada referência. Nunca altera o texto nem reordena a lista. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Referência que começa por título, autor repetido com travessão ou nome com partícula pode parecer fora de ordem.
  - Parágrafo depois da lista lido como referência pode gerar ocorrência.
- **Correção permitida:** Assistida, por escolha: alinha à esquerda e aplica espaço simples. Não reordena referências.
- **Pendências registradas:**
  - Ordem alfabética é comparada pela primeira palavra; referências que começam por título ou autor repetido precisam de conferência manual.
- **Estado:** ativa, com registro completo.
