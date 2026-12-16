# Rodada da tarde de 2026-12-16, melhoria e teste

Documentos sintéticos novos, diferentes dos anteriores: controle correto
completo, difícil A com resumo de 520 palavras, palavras-chave com vírgula,
citação com dois autores em caixa alta, palavra destoante em Calibri 14,
citação longa entre aspas com recuo de 2 cm e fonte 12, referências fora
de ordem com Ávila no fim; difícil B com resumo de 149 palavras, apud e
et al. em caixa alta, legenda e fonte em entrelinha 1,15, seção paisagem e
sumário incompleto; difícil C com sumário fora de sequência e referências
do mesmo autor fora de ordem.

## Resultado

Controle correto: 0 erros, 0 atenções verificáveis, 1 sugestão técnica de
sumário digitado e 1 item não verificável de paginação. Nenhum falso
positivo novo.

Difícil A antes da correção: 1 erro, 6 atenções e 3 sugestões. A citação
longa entre aspas escapava de CIT-001 e CIT-002 e caía só como parágrafo.
Depois: 0 erros, 8 atenções e 3 sugestões, com CIT-001 apontando tamanho
12 e entrelinha 1,5 e CIT-002 apontando recuo de 2 cm.

Difícil B: 2 erros de legenda e fonte, 4 atenções e 3 sugestões. Difícil C:
referências fora de ordem e sumário fora de sequência apontados.

## Correção

Classificação de citação longa: aspas cobrindo pelo menos 80 por cento do
parágrafo e fechando antes da chamada autor-data-página entram como
citação longa tentada com aspas. Recuo parcial sem primeira linha,
fechando com chamada, também entra mesmo em fonte 12. Controle de falso
positivo: comentário longo com frase curta entre aspas não entra.

Sem regra nova, sem mudar contagem: 26 verificações ativas, EST-002 e
TIT-004 seguem desligadas. Sequência numérica de títulos com salto não
virou regra, sem evidência localizada neste perfil.

Testes: suíte completa com 636 passando, 3 de interface pulados por
ambiente, 0 falhas. Três testes novos em
`tests/regression/test_rodada_tarde_2026_12_16.py`.
