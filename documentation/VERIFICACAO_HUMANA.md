# Registro de conferência das regras — perfil UFMG_TCC_GRADUACAO

Gerado por `scripts/verification_checklist.py` a partir dos arquivos de regra. Não edite à mão.

26 regras: 25 normativas e 1 técnica(s). Ativas: UFMG-PAG-007.

Cada ficha separa cinco etapas, que não se confundem:

1. **Validação técnica da implementação:** a verificação existe no motor e tem testes. Não diz nada sobre a fonte.
2. **Localização da fonte:** publicação, seção, página impressa e página do PDF, em campos separados.
3. **Conferência literal:** o trecho exato copiado da fonte e confirmado.
4. **Aprovação humana:** quem conferiu, quando, como, e a classificação confirmada.
5. **Autorização para ativação:** decisão separada, só possível com as quatro anteriores completas.

A conferência de 08/12/2026 (Bianca, PDF oficial, 3. ed., 2025, seção 2.2) registrou "página 8" sem dizer se é a impressa ou a do PDF; por isso as duas páginas estão pendentes, com o número só na nota.

## Quadro geral

| Regra | Implementação | Localização | Conferência literal | Aprovação humana | Ativação |
|---|---|---|---|---|---|
| UFMG-PAG-001 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-PAG-002 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-PAG-003 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-PAG-004 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-PAG-005 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-PAG-006 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-PAG-007 | sim | não se aplica (verificação técnica) | não se aplica | técnica | ativa |
| UFMG-TIP-001 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-TIP-002 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-TIP-003 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-TIP-004 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-TIP-005 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-TIP-006 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-TIP-007 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-TIT-001 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-TIT-002 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-TIT-003 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-TIT-004 | não | não localizada | pendente | pendente | desligada |
| UFMG-CIT-001 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-CIT-002 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-NUM-001 | sim | parcial: falta determinar as páginas | pendente | pendente | desligada |
| UFMG-NUM-002 | sim | parcial: falta determinar as páginas | pendente | conteúdo conferido | desligada |
| UFMG-EST-001 | sim | parcial: falta determinar as páginas e a seção | pendente | pendente | desligada |
| UFMG-EST-002 | sim | parcial: falta determinar as páginas e a seção | pendente | pendente | desligada |
| UFMG-SUM-001 | sim | não localizada | pendente | pendente | desligada |
| UFMG-REF-001 | sim | parcial: falta determinar as páginas e a seção | pendente | pendente | desligada |

## Conteúdo conferido por pessoa; faltam trecho literal, páginas e, em alguns casos, a classificação (19)

### UFMG-PAG-001 — Papel A4

**O que verifica:** Papel A4, com orientação retrato como padrão.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_page_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação obrigatória (provisória, confirmar). Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Seções em paisagem são avaliadas pela regra UFMG-PAG-006 e não são alteradas automaticamente.
- **Comportamento do motor:** Mede o tamanho do papel das seções em retrato (tolerância 0,1 cm). Divergência gera ocorrência; a correção define A4 só com autorização. Seções em paisagem ficam de fora. Gravidade: error; correção: safe.

### UFMG-PAG-002 — Margem superior

**O que verifica:** Margem superior de 3 cm.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_page_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação obrigatória (provisória, confirmar). Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Seções em paisagem não são alteradas automaticamente.
- **Comportamento do motor:** Mede a margem superior de cada seção em retrato. Diferença acima de 0,05 cm gera ocorrência; a correção ajusta só a margem da seção e só com autorização. Seções em paisagem não são alteradas. Gravidade: error; correção: safe.

### UFMG-PAG-003 — Margem esquerda

**O que verifica:** Margem esquerda de 3 cm.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_page_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação obrigatória (provisória, confirmar). Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Seções em paisagem não são alteradas automaticamente. Margens espelhadas (anverso/verso) não são tratadas nesta versão; o documento UFMG não distingue anverso e verso.
- **Comportamento do motor:** Mede a margem esquerda de cada seção em retrato. Diferença acima de 0,05 cm gera ocorrência; a correção ajusta só a margem da seção e só com autorização. Seções em paisagem não são alteradas. Gravidade: error; correção: safe.

### UFMG-PAG-004 — Margem inferior

**O que verifica:** Margem inferior de 2 cm.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_page_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação obrigatória (provisória, confirmar). Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Seções em paisagem não são alteradas automaticamente.
- **Comportamento do motor:** Mede a margem inferior de cada seção em retrato. Diferença acima de 0,05 cm gera ocorrência; a correção ajusta só a margem da seção e só com autorização. Seções em paisagem não são alteradas. Gravidade: error; correção: safe.

### UFMG-PAG-005 — Margem direita

**O que verifica:** Margem direita de 2 cm.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_page_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação obrigatória (provisória, confirmar). Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Seções em paisagem não são alteradas automaticamente.
- **Comportamento do motor:** Mede a margem direita de cada seção em retrato. Diferença acima de 0,05 cm gera ocorrência; a correção ajusta só a margem da seção e só com autorização. Seções em paisagem não são alteradas. Gravidade: error; correção: safe.

### UFMG-PAG-006 — Orientação da página

**O que verifica:** Retrato é o padrão. A orientação paisagem pode ser usada para qualquer informação impossível de representar em retrato, não apenas quadros, figuras e tabelas.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_page_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação condicional (provisória, confirmar). Proposta: retrato é o padrão e paisagem é permitida sob condição (informação impossível em retrato). Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** A decisão de usar paisagem é do autor; o sistema não julga o conteúdo da seção.
- **Comportamento do motor:** Lista as seções em paisagem como Atenção e pede ao usuário que confirme a necessidade. Nunca altera a orientação. Gravidade: attention; correção: none.

### UFMG-TIP-001 — Família tipográfica do texto

**O que verifica:** As Diretrizes sugerem Arial ou Times New Roman para o texto.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_typography_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação recomendada (confirmada). Confirmado na conferência: as Diretrizes apresentam este item como sugestão.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Citações longas, notas, legendas, títulos e elementos pré-textuais são avaliados por regras próprias.
- **Comportamento do motor:** Sugestão: fonte diferente de Arial ou Times New Roman no texto principal aparece como Atenção, nunca como Erro. A correção oferece as duas fontes como opções e só é feita se o usuário escolher uma delas; o sistema não escolhe. Gravidade: attention; correção: assisted.

### UFMG-TIP-002 — Tamanho da fonte do texto

**O que verifica:** As Diretrizes sugerem tamanho 12 para o texto.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_typography_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação recomendada (confirmada). Confirmado na conferência: as Diretrizes apresentam este item como sugestão.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Não se aplica a citações longas, notas de rodapé, legendas, fontes de ilustrações, paginação e natureza do trabalho.
- **Comportamento do motor:** Sugestão: tamanho diferente de 12 no texto principal aparece como Atenção, nunca como Erro. Correção só com escolha do usuário. Não se aplica aos elementos de fonte menor. Gravidade: attention; correção: assisted.

### UFMG-TIP-003 — Entrelinha do texto

**O que verifica:** As Diretrizes sugerem entrelinha 1,5 para o texto.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_typography_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação recomendada (confirmada). Confirmado na conferência: as Diretrizes apresentam este item como sugestão.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Citações longas, notas, legendas, referências e natureza do trabalho usam espaçamento simples.
- **Comportamento do motor:** Sugestão: entrelinha diferente de 1,5 no texto principal aparece como Atenção, nunca como Erro. Correção só com escolha do usuário. Não se aplica aos elementos de espaçamento simples. Gravidade: attention; correção: assisted.

### UFMG-TIP-004 — Alinhamento do texto

**O que verifica:** As Diretrizes sugerem alinhamento justificado para o texto.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_typography_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação recomendada (confirmada). Confirmado na conferência: as Diretrizes apresentam este item como sugestão.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Itens de lista não são avaliados por esta regra.
- **Comportamento do motor:** Sugestão: alinhamento diferente de justificado no texto principal aparece como Atenção, nunca como Erro. Correção só com escolha do usuário. Gravidade: attention; correção: assisted.

### UFMG-TIP-005 — Separação de parágrafos

**O que verifica:** Parágrafos separados por espaço de 1,5 cm entre eles ou por recuo de 1,25 cm à esquerda, sem linha de divisão. As Diretrizes não dizem se o recuo é só da primeira linha.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_typography_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação obrigatória (provisória, confirmar). Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** O sistema aceita recuo de 1,25 cm na primeira linha ou no parágrafo inteiro, porque a fonte não especifica. Na correção, o usuário escolhe entre espaço de 1,5 cm, recuo de 1,25 cm na primeira linha ou recuo de 1,25 cm no parágrafo inteiro.
- **Comportamento do motor:** Considera conforme o parágrafo com espaço de 1,5 cm, recuo de 1,25 cm na primeira linha ou recuo esquerdo de 1,25 cm. Fora disso, gera ocorrência sem correção automática: o usuário escolhe uma das três formas. Gravidade: error; correção: assisted.

### UFMG-TIP-006 — Notas de rodapé: fonte menor e espaço simples

**O que verifica:** Notas de rodapé em fonte 10 ou 11 e espaçamento simples. Faz parte do grupo: Fonte 10 ou 11 e espaçamento simples para citações com mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_typography_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação obrigatória (provisória, confirmar). Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Correção automática de notas fica para uma etapa posterior; nesta versão a regra apenas diagnostica.
- **Comportamento do motor:** Lê o tamanho e a entrelinha do texto das notas (sem o número da nota). Fora de 10/11 ou de espaço simples, gera ocorrência. Nesta branch não há correção automática de notas. Gravidade: error; correção: none.

### UFMG-TIP-007 — Legendas e fontes de ilustrações e tabelas: fonte menor e espaço simples

**O que verifica:** Legendas e indicação das fontes de ilustrações e tabelas em fonte 10 ou 11 e espaçamento simples. Faz parte do grupo: Fonte 10 ou 11 e espaçamento simples para citações com mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_reviewed_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação obrigatória (provisória, confirmar). Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Legendas são reconhecidas por estilo de legenda ou por começarem com Figura, Tabela, Quadro etc. seguidos de número; fontes, por começarem com "Fonte:".
- **Comportamento do motor:** Verifica tamanho (10 ou 11) e espaçamento simples das legendas e linhas de fonte. Correção só com autorização e com escolha do tamanho (10 ou 11) pelo usuário: aplica o tamanho escolhido onde estiver fora de 10/11 e espaço simples; não altera o texto. Gravidade: error; correção: assisted.

### UFMG-TIT-001 — Títulos de seções primárias

**O que verifica:** Seções primárias em caixa alta, negrito e sem recuo.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_heading_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação obrigatória (provisória, confirmar). Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Títulos pré-textuais (RESUMO, SUMÁRIO, listas) não são avaliados por esta regra. A caixa alta é aplicada como formatação, sem reescrever o texto. O tamanho do título não foi confirmado na conferência e não é exigido por esta regra.
- **Comportamento do motor:** Nos títulos de nível 1 das partes textual e pós-textual, verifica caixa alta, negrito e ausência de recuo. Correção só com autorização: aplica negrito e caixa alta como formatação e remove recuo; não muda o texto nem o tamanho. Gravidade: error; correção: assisted.
- **Pendências documentais:**
  - Alcance (pendência 5): a fonte, em leitura automatizada não conferida, descreve o formato das seções primárias (caixa alta, negrito, sem recuo) e não diz se ele vale para títulos sem indicativo numérico (ex.: REFERÊNCIAS, APÊNDICE, ANEXO, RESUMO, SUMÁRIO).
  - Comportamento atual a decidir: a regra avalia títulos de nível 1 das partes textual e pós-textual. Na pós-textual, os títulos costumam ser não numerados, o que pode estender a regra além do que a fonte diz. A regra fica bloqueada até a conferência; o alcance não foi alterado.
  - Copiar o trecho literal da seção 2.2 e registrar página impressa e página do PDF.
  - Divergência registrada por Bianca em 08/12/2026: o texto das Diretrizes e a representação gráfica (modelos) não coincidem quanto aos títulos. A divergência fica preservada; nenhuma solução normativa foi adotada, e a regra segue bloqueada até a conferência.

### UFMG-TIT-002 — Títulos de seções secundárias a quinárias: sem negrito e sem recuo

**O que verifica:** Seções secundárias, terciárias, quaternárias e quinárias sem negrito e sem recuo.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_heading_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação obrigatória (provisória, confirmar). Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** O tamanho do título não foi confirmado na conferência e não é exigido por esta regra.
- **Comportamento do motor:** Nos títulos de níveis 2 a 5, verifica ausência de negrito e de recuo. Correção só com autorização; não muda o texto nem o tamanho. Gravidade: error; correção: assisted.
- **Pendências documentais:**
  - Divergência registrada por Bianca em 08/12/2026: o texto das Diretrizes e a representação gráfica (modelos) não coincidem quanto aos títulos. A divergência fica preservada; nenhuma solução normativa foi adotada, e a regra segue bloqueada até a conferência.

### UFMG-TIT-003 — Títulos de seções secundárias a quinárias: só a primeira letra maiúscula

**O que verifica:** Seções secundárias, terciárias, quaternárias e quinárias em minúsculas, exceto a primeira letra.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_heading_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação obrigatória (provisória, confirmar). Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Nomes próprios, siglas e termos científicos mantêm maiúsculas; por isso não há correção automática.
- **Comportamento do motor:** Sinaliza como Atenção títulos de níveis 2 a 5 escritos todo em maiúsculas ou com caixa alta aplicada. Nunca corrige, porque exigiria reescrever o texto (nomes próprios e siglas mantêm maiúsculas). Gravidade: attention; correção: none.

### UFMG-CIT-001 — Citação longa: fonte menor e espaço simples

**O que verifica:** Citações com mais de três linhas em fonte 10 ou 11 e espaçamento simples. Faz parte do grupo: Fonte 10 ou 11 e espaçamento simples para citações com mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_quote_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação condicional (provisória, confirmar). Proposta: exigência aplicável sob a condição de a citação ter mais de três linhas, que o sistema não confirma sozinho. Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** A citação longa é reconhecida por estilo de citação ou recuo esquerdo de 3 cm ou mais; a contagem de linhas depende da renderização, por isso a exigência é tratada como condicional.
- **Comportamento do motor:** Nos parágrafos reconhecidos como citação longa, verifica tamanho 10/11 e espaço simples. Ocorrência como Atenção, pedindo confirmação de que é citação com mais de três linhas. Correção só com autorização e com escolha do tamanho (10 ou 11) pelo usuário. Gravidade: attention; correção: assisted.

### UFMG-CIT-002 — Citação longa: recuo de 4 cm (recomendação)

**O que verifica:** Para citações com mais de três linhas, as Diretrizes recomendam recuo de 4 cm à esquerda.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_reviewed_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação recomendada (confirmada). Confirmado na conferência: as Diretrizes recomendam o recuo de 4 cm para citações longas.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** É recomendação: nunca gera Erro.
- **Comportamento do motor:** Nos parágrafos reconhecidos como citação longa, verifica o recuo esquerdo de 4 cm. Ocorrência como Atenção; correção só se o usuário marcar. Gravidade: attention; correção: assisted.

### UFMG-NUM-002 — Número de página: fonte menor

**O que verifica:** Paginação em fonte 10 ou 11. Faz parte do grupo: Fonte 10 ou 11 e espaçamento simples para citações com mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_technical_pending.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** conteúdo conferido por Bianca em 2026-12-08; classificação obrigatória (provisória, confirmar). Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: página impressa determinada: registrada, não se aplica ou indisponível (source.page_printed); página do PDF determinada: registrada, não se aplica ou indisponível (source.page_pdf); localização suficiente para conferência: seção e ao menos uma página registrada (source); trecho literal da fonte (source.excerpt); conferência literal do trecho (source.excerpt_verified); classificação normativa confirmada (normative_force_confirmed).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Sem campo de página no documento, a regra não se aplica. Número digitado como texto não é avaliado por esta regra (ver NUM-001).
- **Comportamento do motor:** Lê o tamanho do número exibido pelo campo de página nos cabeçalhos e rodapés. Fora de 10 ou 11, gera ocorrência. Só diagnostica: corrigir exigiria alterar o cabeçalho, o que a conferência de integridade não autoriza nesta versão. Gravidade: error; correção: none.

## Fonte só localizada por leitura automatizada; falta a conferência (4)

### UFMG-NUM-001 — Paginação: exibição e posição do número

**O que verifica:** Exigências a confirmar na fonte: contagem das folhas desde a folha de rosto, número visível a partir da primeira página textual (Introdução), no canto superior direito, em algarismos arábicos. Separado delas, um critério técnico do NORMALIZA sinaliza número digitado como texto; usar campo automático não é tratado como exigência da fonte.

1. **Validação técnica da implementação:** implementada; critérios: exibicao (normativo, implementado); posicao (normativo, implementado); algarismos (normativo, implementado); campo_automatico (técnico, implementado). Testes: tests/formatting/test_pagination_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção 2.2; página impressa: pendente; página do PDF: pendente Nota: A conferência de 08/12/2026 registrou "página 8" sem indicar se é a página impressa ou a do PDF. Não atribuído a nenhum dos dois campos; confirmar na fonte.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** fonte só localizada (leitura automatizada); classificação obrigatória (provisória, confirmar). Classificação provisória: Bianca não indicou se a exigência é obrigatória ou recomendação. Confirmar no trecho literal.
5. **Autorização para ativação:** desligada; para poder ativar falta: conferência humana (status atual: source_located).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** O sistema não insere nem altera números de página.
- **Comportamento do motor:** Critérios normativos (a confirmar): procura número de página nos cabeçalhos e confere o alinhamento à direita; número no rodapé é apontado como posição diferente; confere se a numeração das seções textuais e pós-textuais está em algarismos arábicos (formato da seção ou chave do campo); a página em que a numeração começa a aparecer é declarada não verificável sem renderização. Critério técnico, à parte e como sugestão: número digitado como texto em vez de campo automático. Gravidade: attention; correção: none.
- **Pendências documentais:**
  - Confirmar na fonte cada critério normativo: contagem desde a folha de rosto, exibição a partir da Introdução, canto superior direito, algarismos arábicos.
  - Leitura automatizada não conferida indica que a fonte não menciona campo automático; por isso esse critério é técnico.

### UFMG-EST-001 — Partes textual e pós-textual identificáveis

**O que verifica:** Separa duas coisas: (1) critério técnico do NORMALIZA: os títulos INTRODUÇÃO e REFERÊNCIAS identificáveis por estilo de título, usados para delimitar as partes do trabalho; (2) exigência da fonte, a confirmar: presença dos elementos da estrutura, que esta versão não comprova. Não encontrar os marcadores não prova que os elementos faltam.

1. **Validação técnica da implementação:** implementada; critérios: marcadores (técnico, implementado); presenca_elementos (normativo, não implementado). Testes: tests/formatting/test_structure_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas e a seção):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção não registrada; página impressa: pendente; página do PDF: pendente; local: seção sobre estrutura do trabalho
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** fonte só localizada (leitura automatizada); classificação informativa (provisória, confirmar). Classificação provisória; fonte ainda não conferida por pessoa.
5. **Autorização para ativação:** desligada; para poder ativar falta: conferência humana (status atual: source_located).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** Trabalhos que usam outro título para a introdução devem marcá-lo com estilo de título de nível 1.
- **Comportamento do motor:** Critério técnico: procura os títulos INTRODUÇÃO e REFERÊNCIAS com estilo de título e, sem eles, sugere marcá-los; a confiança das regras do texto é reduzida pelo analisador. A presença dos elementos exigidos pela fonte não é verificada nesta versão. Gravidade: attention; correção: none.
- **Pendências documentais:**
  - Fonte: o local registrado é vago. Leitura automatizada não conferida aponta a seção 3 (estrutura), a 3.3 (partes textuais) e a 3.4.1 (referências).
  - Declarado × executado: a verificação só identifica marcadores (critério técnico, agora separado); a presença dos elementos exigidos não é comprovada. Os nomes procurados estão no código, não em expected_value.
  - Classificação mantida até autorização (força informativa provisória, status source_located, desligada).

### UFMG-EST-002 — Ficha catalográfica em TCC

**O que verifica:** Segundo leitura automatizada ainda não conferida, as Diretrizes exigem ficha catalográfica para teses e dissertações e remetem as monografias às normas de cada curso. Para TCC de graduação, consulte a regra do seu curso; o sistema não marca ausência como erro. Nada disso está confirmado até a conferência literal.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_structure_rules.py.
2. **Localização da fonte (parcial: falta determinar as páginas e a seção):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção não registrada; página impressa: pendente; página do PDF: pendente Nota: Leitura automatizada anterior indicou "página 10" sem distinguir página impressa e do PDF; não conferido por pessoa. Não atribuído a nenhum dos dois campos.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** fonte só localizada (leitura automatizada); classificação condicional (provisória, confirmar). Classificação provisória; fonte ainda não conferida por pessoa.
5. **Autorização para ativação:** desligada; para poder ativar falta: conferência humana (status atual: source_located).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** —
- **Comportamento do motor:** Sempre avisa, sem apontar erro, que a ficha catalográfica de TCC depende da norma do curso. Gravidade: attention; correção: none.
- **Pendências documentais:**
  - Conferência literal da página 10 pendente; o número veio de leitura automatizada não conferida e não diz se é a página impressa ou a do PDF.
  - Leitura automatizada não conferida também cita a seção 3.2.2 (ficha catalográfica como elemento obrigatório para teses e dissertações), outra página a conferir.
  - Até a conferência, nada do que a regra diz sobre a ficha catalográfica é tratado como confirmado.

### UFMG-REF-001 — Apresentação da lista de referências

**O que verifica:** Referências alinhadas à esquerda e com espaçamento simples entre linhas. Esta regra trata só da apresentação da lista; o conteúdo das referências não é verificado nesta versão.

1. **Validação técnica da implementação:** implementada. Testes: tests/references/test_reference_layout.py.
2. **Localização da fonte (parcial: falta determinar as páginas e a seção):** UFMG — Diretrizes para normalização de trabalhos acadêmicos, 3. ed., 2025; seção não registrada; página impressa: pendente; página do PDF: pendente Nota: Leitura automatizada anterior indicou "página 29" sem distinguir página impressa e do PDF; não conferido por pessoa. Não atribuído a nenhum dos dois campos.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** fonte só localizada (leitura automatizada); classificação obrigatória (provisória, confirmar). Classificação provisória; fonte ainda não conferida por pessoa.
5. **Autorização para ativação:** desligada; para poder ativar falta: conferência humana (status atual: source_located).

- **Camada:** orientação institucional das Diretrizes UFMG
- **Correspondência com norma ABNT:** não estabelecida. Sem evidência documental conferida de que esta orientação corresponda a uma exigência expressa em norma ABNT. Pendente de conferência na norma.
- **Exceções e observações:** O sistema nunca altera o texto de uma referência.
- **Comportamento do motor:** Nos parágrafos da lista de referências, verifica alinhamento à esquerda e espaço simples; nunca altera o texto das referências. Gravidade: error; correção: safe.
- **Pendências documentais:**
  - A fonte institucional ("página 29", por leitura automatizada não conferida) ainda não foi conferida. Nenhuma norma ABNT é atribuída a esta regra; a correspondência fica não estabelecida até conferência com trecho e localização.

## Origem não determinada; dependem de pesquisa documental (2)

### UFMG-TIT-004 — Seções primárias em nova página

**O que verifica:** Pista de pesquisa, não verificada: conferir se alguma fonte (Diretrizes UFMG ou norma ABNT) exige que as seções primárias comecem em nova página. As Diretrizes UFMG (seção 2.2, p. 8) não tratam disso. Regra desativada até a fonte ser localizada e conferida.

1. **Validação técnica da implementação:** **não implementada** (bloqueia a ativação). Testes: —.
2. **Localização da fonte (não localizada):** fonte não determinada — —; seção não registrada; página impressa: pendente; página do PDF: pendente
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** hipótese; fonte não localizada; classificação obrigatória (provisória, confirmar). Classificação provisória; fonte ainda não conferida por pessoa.
5. **Autorização para ativação:** desligada; para poder ativar falta: conferência humana (status atual: pending_source_verification); camada normativa determinada (normative_layer = undetermined); verificação implementada no motor (a verificação 'title.primary_new_page' não existe).

- **Camada:** não determinada (pesquisa documental pendente)
- **Correspondência com norma ABNT:** não estabelecida. Origem não determinada. Pesquisa documental pendente: localizar se a exigência está nas Diretrizes UFMG, em norma ABNT ou em nenhuma das duas.
- **Exceções e observações:** —
- **Comportamento do motor:** Hipótese; sem verificação implementada nesta branch. Gravidade: attention; correção: none.
- **Pendências documentais:**
  - Leitura automatizada não conferida não encontrou nas Diretrizes UFMG menção ao início das seções primárias em nova página. Origem não determinada.

### UFMG-SUM-001 — Sumário correspondente aos títulos

**O que verifica:** Pista de pesquisa, não verificada: conferir em que fonte estão as exigências para o sumário (apresentação e correspondência com os títulos do texto). Critérios técnicos previstos, separados da exigência: comparar automaticamente entradas e títulos; verificar uso de campo automático de sumário, que não é tratado como exigência sem evidência na fonte. Desativada até implementação e conferência.

1. **Validação técnica da implementação:** implementada; critérios: correspondencia (normativo, não implementado); comparacao_entradas (técnico, implementado); campo_toc (técnico, implementado). Testes: tests/formatting/test_technical_pending.py.
2. **Localização da fonte (não localizada):** fonte não determinada — —; seção não registrada; página impressa: pendente; página do PDF: pendente
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** hipótese; fonte não localizada; classificação obrigatória (provisória, confirmar). Classificação provisória; fonte ainda não conferida por pessoa.
5. **Autorização para ativação:** desligada; para poder ativar falta: conferência humana (status atual: pending_source_verification); camada normativa determinada (normative_layer = undetermined).

- **Camada:** não determinada (pesquisa documental pendente)
- **Correspondência com norma ABNT:** não estabelecida. Origem não determinada. Pesquisa documental pendente: localizar se a exigência está nas Diretrizes UFMG, em norma ABNT ou em nenhuma das duas.
- **Exceções e observações:** —
- **Comportamento do motor:** Só os critérios técnicos estão implementados: compara entradas do sumário com os títulos de nível 1 a 3 (desconsiderando maiúsculas) e aponta sumário digitado sem campo automático, sempre como sugestão. A exigência normativa segue sem fonte conferida; a regra continua bloqueada por origem não determinada. Gravidade: attention; correção: none.
- **Pendências documentais:**
  - Localizar a fonte. Leitura automatizada não conferida aponta a seção 3.2.10 das Diretrizes UFMG e uma remissão a norma ABNT; nada disso foi conferido, e nenhuma correspondência ABNT foi registrada.

## Verificações técnicas (rodam hoje, sem força normativa) (1)

### UFMG-PAG-007 — Seções com configuração distinta

**O que verifica:** Informa quando o documento tem seções com tamanho, margens ou orientação diferentes entre si, para conferência.

1. **Validação técnica da implementação:** implementada. Testes: tests/formatting/test_page_rules.py.
2. **Localização da fonte (não se aplica (verificação técnica)):** NORMALIZA — Verificação auxiliar de integridade (não normativa); seção não registrada; página impressa: não se aplica; página do PDF: não se aplica Nota: Verificação técnica do NORMALIZA, sem fonte documental.
3. **Conferência literal:** **pendente**: copiar da fonte
4. **Aprovação humana:** verificação técnica, sem norma; classificação informativa (confirmada). Verificação técnica do NORMALIZA, sem força normativa.
5. **Autorização para ativação:** ativa; registro completo (ativação depende de autorização).

- **Camada:** verificação técnica do NORMALIZA
- **Correspondência com norma ABNT:** não se aplica
- **Exceções e observações:** —
- **Comportamento do motor:** Lista seções com tamanho, margens ou orientação diferentes entre si, sem julgamento normativo. Gravidade: attention; correção: none.
