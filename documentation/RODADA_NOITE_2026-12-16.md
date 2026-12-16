# Rodada da noite, 2026-12-16: marcos estruturais manuais

## Melhoria escolhida e por quê

Quem testa de verdade manda trabalho digitado na mão: RESUMO, SUMÁRIO,
1 INTRODUÇÃO e REFERÊNCIAS em negrito e caixa alta, sem estilo Título 1.
Era o maior limite para o teste real, maior que regra nova: o diagnóstico
inteiro desandava nesses documentos.

## Antes, medido nos documentos da rodada

Documentos em `~/workspace/normaliza/rodada-2026-12-16-noite/`:
manual-correto.docx, manual-com-erros.docx e com-apendice.docx.

- Manual correto: 1 erro e 2 atenções falsos. Resumo, palavras-chave,
  entrada do sumário e referências apontados como parágrafo comum
  (TIP-005, TIP-004, TIP-003), sumário não identificado e marcadores
  INTRODUÇÃO e REFERÊNCIAS não encontrados.
- Manual com erros plantados: referências fora de ordem, justificadas e
  em entrelinha 1,5 escapavam de REF-001, e a entrada órfã do sumário
  escapava de SUM-001.

## Correção

`_manual_landmark_key` em `backend/document_analyzer/structure.py`
reconhece marco manual conservador: texto exatamente igual a RESUMO,
SUMÁRIO, ABSTRACT, INTRODUÇÃO ou REFERÊNCIAS (com numeração opcional),
em caixa alta com negrito ou fonte maior, fora de tabela e caixa de
texto. Entrada de sumário com pontilhado e número de folha não vira
marco. Os marcos delimitam região pré-textual, textual e pós-textual
como os títulos com estilo, a lista vira referência, as entradas viram
sumário e os marcadores da EST-001 reconhecem introdução e referências
manuais.

## Depois

- Manual correto: 0 erros, 0 atenções, 1 sugestão de sumário digitado e
  paginação não verificável sem renderização.
- Manual com erros: REF-001 aponta fora de ordem e justificado com
  entrelinha 1,5; SUM-001 aponta entrada órfã e título sem entrada.
- Com apêndice: sem regressão, apêndice não vira referência.

Sem regra nova e sem mudar contagem: 26 verificações ativas, EST-002 e
TIT-004 seguem desligadas com motivo.

Testes: `tests/regression/test_marcos_manuais_2026_12_16.py`, 3 testes
novos, e um teste antigo atualizado que afirmava a limitação anterior.
