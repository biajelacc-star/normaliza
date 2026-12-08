# Conferência normativa: fichas para aprovação

Gerado por `scripts/conference.py ficha` a partir dos arquivos de regra. Não edite à mão.

19 regras com conteúdo conferido por Bianca (Diretrizes UFMG, 3. ed., 2025, seção 2.2) e verificação implementada. Nenhuma está ativa. Para cada uma faltam o trecho literal, a página impressa e a do PDF e, nas provisórias, a confirmação da classificação.

**Como aprovar:** preencha `documentation/conferencia/evidencias_modelo.json` (uma entrada por regra) copiando o trecho da fonte. Depois rode `python3 scripts/conference.py aplicar documentation/conferencia/evidencias_modelo.json` para ver o resultado e, se estiver certo, repita com `--gravar`. As regras continuam desligadas; ligar cada uma é uma autorização separada.

Sobre o trecho literal: registre só a frase que fundamenta a regra, com a citação da fonte, e não páginas inteiras.

## Quadro

| ID | Regra | Classificação atual | Gravidade | Correção | Falta |
|---|---|---|---|---|---|
| UFMG-PAG-001 | Papel A4 | obrigatória (provisória) | Erro | safe | 6 item(ns) |
| UFMG-PAG-002 | Margem superior | obrigatória (provisória) | Erro | safe | 6 item(ns) |
| UFMG-PAG-003 | Margem esquerda | obrigatória (provisória) | Erro | safe | 6 item(ns) |
| UFMG-PAG-004 | Margem inferior | obrigatória (provisória) | Erro | safe | 6 item(ns) |
| UFMG-PAG-005 | Margem direita | obrigatória (provisória) | Erro | safe | 6 item(ns) |
| UFMG-PAG-006 | Orientação da página | condicional (provisória) | Atenção | none | 6 item(ns) |
| UFMG-TIP-001 | Família tipográfica do texto | recomendada | Atenção | assisted | 5 item(ns) |
| UFMG-TIP-002 | Tamanho da fonte do texto | recomendada | Atenção | assisted | 5 item(ns) |
| UFMG-TIP-003 | Entrelinha do texto | recomendada | Atenção | assisted | 5 item(ns) |
| UFMG-TIP-004 | Alinhamento do texto | recomendada | Atenção | assisted | 5 item(ns) |
| UFMG-TIP-005 | Separação de parágrafos | obrigatória (provisória) | Erro | assisted | 6 item(ns) |
| UFMG-TIP-006 | Notas de rodapé: fonte menor e espaço simples | obrigatória (provisória) | Erro | none | 6 item(ns) |
| UFMG-TIP-007 | Legendas e fontes de ilustrações e tabelas: fonte menor e espaço simples | obrigatória (provisória) | Erro | assisted | 6 item(ns) |
| UFMG-TIT-001 | Títulos de seções primárias | obrigatória (provisória) | Erro | assisted | 6 item(ns) |
| UFMG-TIT-002 | Títulos de seções secundárias a quinárias: sem negrito e sem recuo | obrigatória (provisória) | Erro | assisted | 6 item(ns) |
| UFMG-TIT-003 | Títulos de seções secundárias a quinárias: só a primeira letra maiúscula | obrigatória (provisória) | Atenção | none | 6 item(ns) |
| UFMG-CIT-001 | Citação longa: fonte menor e espaço simples | condicional (provisória) | Atenção | assisted | 6 item(ns) |
| UFMG-CIT-002 | Citação longa: recuo de 4 cm (recomendação) | recomendada | Atenção | assisted | 5 item(ns) |
| UFMG-NUM-002 | Número de página: fonte menor | obrigatória (provisória) | Erro | none | 6 item(ns) |

## UFMG-PAG-001 — Papel A4

- **Texto da regra cadastrada:** Papel A4, com orientação retrato como padrão.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (provisória, confirmar)
- **Justificativa:** Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
- **Comportamento esperado no sistema:** Mede o tamanho do papel das seções em retrato (tolerância 0,1 cm). Divergência gera ocorrência; a correção define A4 só com autorização. Seções em paisagem ficam de fora. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Seções em paisagem não são avaliadas (podem ter papel diferente sem aviso).
  - Capa em seção com papel diferente é apontada.
- **Correção permitida:** Segura: define papel A4 (21 × 29,7 cm) nas seções em retrato indicadas; não muda texto nem orientação.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed)

## UFMG-PAG-002 — Margem superior

- **Texto da regra cadastrada:** Margem superior de 3 cm.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (provisória, confirmar)
- **Justificativa:** Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
- **Comportamento esperado no sistema:** Mede a margem superior de cada seção em retrato. Diferença acima de 0,05 cm gera ocorrência; a correção ajusta só a margem da seção e só com autorização. Seções em paisagem não são alteradas. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Seções da capa ou da parte pré-textual com margens próprias são avaliadas como qualquer seção em retrato.
  - Documentos com margens espelhadas ou medianiz (gutter) podem ter a margem esquerda medida de outro jeito.
  - Por ser 'safe', entra no botão 'Selecionar todas as correções seguras'; conferir as seções listadas antes.
- **Correção permitida:** Segura: altera a margem superior das seções em retrato indicadas para 3 cm.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed)

## UFMG-PAG-003 — Margem esquerda

- **Texto da regra cadastrada:** Margem esquerda de 3 cm.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (provisória, confirmar)
- **Justificativa:** Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
- **Comportamento esperado no sistema:** Mede a margem esquerda de cada seção em retrato. Diferença acima de 0,05 cm gera ocorrência; a correção ajusta só a margem da seção e só com autorização. Seções em paisagem não são alteradas. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Seções da capa ou da parte pré-textual com margens próprias são avaliadas como qualquer seção em retrato.
  - Documentos com margens espelhadas ou medianiz (gutter) podem ter a margem esquerda medida de outro jeito.
  - Por ser 'safe', entra no botão 'Selecionar todas as correções seguras'; conferir as seções listadas antes.
- **Correção permitida:** Segura: altera a margem esquerda das seções em retrato indicadas para 3 cm.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed)

## UFMG-PAG-004 — Margem inferior

- **Texto da regra cadastrada:** Margem inferior de 2 cm.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (provisória, confirmar)
- **Justificativa:** Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
- **Comportamento esperado no sistema:** Mede a margem inferior de cada seção em retrato. Diferença acima de 0,05 cm gera ocorrência; a correção ajusta só a margem da seção e só com autorização. Seções em paisagem não são alteradas. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Seções da capa ou da parte pré-textual com margens próprias são avaliadas como qualquer seção em retrato.
  - Documentos com margens espelhadas ou medianiz (gutter) podem ter a margem esquerda medida de outro jeito.
  - Por ser 'safe', entra no botão 'Selecionar todas as correções seguras'; conferir as seções listadas antes.
- **Correção permitida:** Segura: altera a margem inferior das seções em retrato indicadas para 2 cm.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed)

## UFMG-PAG-005 — Margem direita

- **Texto da regra cadastrada:** Margem direita de 2 cm.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (provisória, confirmar)
- **Justificativa:** Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
- **Comportamento esperado no sistema:** Mede a margem direita de cada seção em retrato. Diferença acima de 0,05 cm gera ocorrência; a correção ajusta só a margem da seção e só com autorização. Seções em paisagem não são alteradas. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Seções da capa ou da parte pré-textual com margens próprias são avaliadas como qualquer seção em retrato.
  - Documentos com margens espelhadas ou medianiz (gutter) podem ter a margem esquerda medida de outro jeito.
  - Por ser 'safe', entra no botão 'Selecionar todas as correções seguras'; conferir as seções listadas antes.
- **Correção permitida:** Segura: altera a margem direita das seções em retrato indicadas para 2 cm.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed)

## UFMG-PAG-006 — Orientação da página

- **Texto da regra cadastrada:** Retrato é o padrão. A orientação paisagem pode ser usada para qualquer informação impossível de representar em retrato, não apenas quadros, figuras e tabelas.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** condicional (provisória, confirmar)
- **Justificativa:** Proposta: retrato é o padrão e paisagem é permitida sob condição (informação impossível em retrato). Confirmar no trecho literal.
- **Comportamento esperado no sistema:** Lista as seções em paisagem como Atenção e pede ao usuário que confirme a necessidade. Nunca altera a orientação. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Toda seção em paisagem gera Atenção, inclusive as legítimas: o sistema pede confirmação, não julga o conteúdo.
- **Correção permitida:** Nenhuma: o sistema nunca altera a orientação.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed)

## UFMG-TIP-001 — Família tipográfica do texto

- **Texto da regra cadastrada:** As Diretrizes sugerem Arial ou Times New Roman para o texto.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** recomendada (confirmada)
- **Justificativa:** Confirmado na conferência: as Diretrizes apresentam este item como sugestão.
- **Comportamento esperado no sistema:** Sugestão: fonte diferente de Arial ou Times New Roman no texto principal aparece como Atenção, nunca como Erro. A correção oferece as duas fontes como opções e só é feita se o usuário escolher uma delas; o sistema não escolhe. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Trechos em outra fonte por necessidade (código, símbolos, idioma com outro alfabeto) são apontados.
  - Legendas ou citações não reconhecidas como tais são tratadas como texto principal.
- **Correção permitida:** Assistida, por escolha: aplica Arial ou Times New Roman, conforme a opção escolhida, às letras dos parágrafos indicados.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified)

## UFMG-TIP-002 — Tamanho da fonte do texto

- **Texto da regra cadastrada:** As Diretrizes sugerem tamanho 12 para o texto.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** recomendada (confirmada)
- **Justificativa:** Confirmado na conferência: as Diretrizes apresentam este item como sugestão.
- **Comportamento esperado no sistema:** Sugestão: tamanho diferente de 12 no texto principal aparece como Atenção, nunca como Erro. Correção só com escolha do usuário. Não se aplica aos elementos de fonte menor. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Citações longas sem estilo e com recuo menor que 3 cm, ou legendas fora do padrão 'Figura 1', são lidas como texto principal e apontadas por terem fonte menor.
  - Tamanho herdado de estilo de tema pode diferir do mostrado na tela em documentos do Google Docs (não validado).
- **Correção permitida:** Assistida: aplica tamanho 12 às letras dos parágrafos indicados.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified)

## UFMG-TIP-003 — Entrelinha do texto

- **Texto da regra cadastrada:** As Diretrizes sugerem entrelinha 1,5 para o texto.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** recomendada (confirmada)
- **Justificativa:** Confirmado na conferência: as Diretrizes apresentam este item como sugestão.
- **Comportamento esperado no sistema:** Sugestão: entrelinha diferente de 1,5 no texto principal aparece como Atenção, nunca como Erro. Correção só com escolha do usuário. Não se aplica aos elementos de espaçamento simples. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Entrelinha 'exatamente 18 pt' é apontada mesmo parecendo 1,5 na tela.
  - Citações longas e legendas não reconhecidas são apontadas.
- **Correção permitida:** Assistida: define entrelinha 1,5 nos parágrafos indicados.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified)

## UFMG-TIP-004 — Alinhamento do texto

- **Texto da regra cadastrada:** As Diretrizes sugerem alinhamento justificado para o texto.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** recomendada (confirmada)
- **Justificativa:** Confirmado na conferência: as Diretrizes apresentam este item como sugestão.
- **Comportamento esperado no sistema:** Sugestão: alinhamento diferente de justificado no texto principal aparece como Atenção, nunca como Erro. Correção só com escolha do usuário. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Linhas curtas centralizadas de propósito dentro do texto (fórmula digitada, epígrafe não reconhecida) são apontadas.
- **Correção permitida:** Assistida: justifica os parágrafos indicados.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified)

## UFMG-TIP-005 — Separação de parágrafos

- **Texto da regra cadastrada:** Parágrafos separados por espaço de 1,5 cm entre eles ou por recuo de 1,25 cm à esquerda, sem linha de divisão. As Diretrizes não dizem se o recuo é só da primeira linha.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (provisória, confirmar)
- **Justificativa:** Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
- **Comportamento esperado no sistema:** Considera conforme o parágrafo com espaço de 1,5 cm, recuo de 1,25 cm na primeira linha ou recuo esquerdo de 1,25 cm. Fora disso, gera ocorrência sem correção automática: o usuário escolhe uma das três formas. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Primeiro parágrafo depois de título, sem recuo por estilo do modelo, pode ser apontado.
  - Parágrafos que seguem figura ou tabela e itens de lista mal reconhecidos.
- **Correção permitida:** Assistida, por escolha: espaço de 1,5 cm entre parágrafos, recuo de 1,25 cm só na primeira linha ou recuo de 1,25 cm no parágrafo inteiro.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed)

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
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed)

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
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed)

## UFMG-TIT-001 — Títulos de seções primárias

- **Texto da regra cadastrada:** Seções primárias em caixa alta, negrito e sem recuo.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (provisória, confirmar)
- **Justificativa:** Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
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
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed)

## UFMG-TIT-002 — Títulos de seções secundárias a quinárias: sem negrito e sem recuo

- **Texto da regra cadastrada:** Seções secundárias, terciárias, quaternárias e quinárias sem negrito e sem recuo.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (provisória, confirmar)
- **Justificativa:** Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
- **Comportamento esperado no sistema:** Nos títulos de níveis 2 a 5, verifica ausência de negrito e de recuo. Correção só com autorização; não muda o texto nem o tamanho. Gravidade: Erro.
- **Riscos de falso positivo:**
  - Modelos de curso que pedem negrito nos títulos secundários serão apontados.
  - Títulos sem estilo não são reconhecidos.
- **Correção permitida:** Assistida: remove negrito e recuo; não muda texto nem tamanho.
- **Pendências registradas:**
  - Divergência registrada por Bianca em 08/12/2026: o texto das Diretrizes e a representação gráfica (modelos) não coincidem quanto aos títulos. A divergência fica preservada; nenhuma solução normativa foi adotada, e a regra segue bloqueada até a conferência.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed)

## UFMG-TIT-003 — Títulos de seções secundárias a quinárias: só a primeira letra maiúscula

- **Texto da regra cadastrada:** Seções secundárias, terciárias, quaternárias e quinárias em minúsculas, exceto a primeira letra.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** obrigatória (provisória, confirmar)
- **Justificativa:** Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
- **Comportamento esperado no sistema:** Sinaliza como Atenção títulos de níveis 2 a 5 escritos todo em maiúsculas ou com caixa alta aplicada. Nunca corrige, porque exigiria reescrever o texto (nomes próprios e siglas mantêm maiúsculas). Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Títulos formados só por siglas ou nomes próprios em maiúsculas (ex.: '2.1 ABNT E UFMG') são apontados.
- **Correção permitida:** Nenhuma: corrigir exigiria reescrever o texto.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed)

## UFMG-CIT-001 — Citação longa: fonte menor e espaço simples

- **Texto da regra cadastrada:** Citações com mais de três linhas em fonte 10 ou 11 e espaçamento simples. Faz parte do grupo: Fonte 10 ou 11 e espaçamento simples para citações com mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** condicional (provisória, confirmar)
- **Justificativa:** Proposta: exigência aplicável sob a condição de a citação ter mais de três linhas, que o sistema não confirma sozinho. Confirmar no trecho literal.
- **Comportamento esperado no sistema:** Nos parágrafos reconhecidos como citação longa, verifica tamanho 10/11 e espaço simples. Ocorrência como Atenção, pedindo confirmação de que é citação com mais de três linhas. Correção só com autorização e com escolha do tamanho (10 ou 11) pelo usuário. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - A citação longa é reconhecida por estilo ou recuo de 3 cm ou mais: parágrafos recuados que não são citação entram; citações sem recuo ficam de fora.
  - O número de linhas (mais de três) não é contado; depende da renderização.
- **Correção permitida:** Assistida, por escolha: tamanho 10 ou 11 onde estiver fora desses valores, e espaçamento simples.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed)

## UFMG-CIT-002 — Citação longa: recuo de 4 cm (recomendação)

- **Texto da regra cadastrada:** Para citações com mais de três linhas, as Diretrizes recomendam recuo de 4 cm à esquerda.
- **Trecho literal da fonte:** **pendente**: copiar da seção 2.2
- **Página impressa:** pendente
- **Página do PDF:** pendente — Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
- **Seção:** 2.2 — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025
- **Classificação proposta:** recomendada (confirmada)
- **Justificativa:** Confirmado na conferência: as Diretrizes recomendam o recuo de 4 cm para citações longas.
- **Comportamento esperado no sistema:** Nos parágrafos reconhecidos como citação longa, verifica o recuo esquerdo de 4 cm. Ocorrência como Atenção; correção só se o usuário marcar. Gravidade: Atenção.
- **Riscos de falso positivo:**
  - Mesma detecção de CIT-001: parágrafos recuados que não são citação.
- **Correção permitida:** Assistida: aplica recuo de 4 cm à esquerda.
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified)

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
- **Falta para poder ativar:** página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed)
