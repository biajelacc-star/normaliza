# Decisão pendente, títulos TIT-001 e TIT-002

Data: 2026-12-15. Estado: evidência completa, regras desligadas de propósito. Nada aqui ativa regra alguma.

## O que está conferido

Diretrizes UFMG, 3. ed., 2025, seção 2.2, página impressa 8, página 9 do PDF oficial. Em resumo parafraseado, a seção prevê título de seção primária em caixa alta, negrito e sem recuo, e títulos de seções secundárias a quinárias sem negrito e sem recuo, com minúsculas exceto a primeira letra. A parte de caixa e minúsculas já está ativa em TIT-003. O trecho literal fica só na evidência interna dos arquivos de regra e da conferência, por causa da licença da obra.

## A divergência registrada

Bianca registrou em 2026-12-08 que o texto das Diretrizes e a representação gráfica, os modelos, não coincidem quanto aos títulos. Essa divergência não foi resolvida nesta melhoria, e nenhuma solução normativa foi inventada. Ativar TIT-001 ou TIT-002 agora escolheria um lado sem decisão dela.

## Duas leituras possíveis

Leitura A, vale o texto da seção 2.2. Primárias em caixa alta, negrito e sem recuo. Secundárias a quinárias sem negrito e sem recuo. É a implementação atual das duas regras, hoje desligadas. Consequência, trabalhos que seguem o modelo gráfico divergente passam a receber erro e correção assistida de negrito e caixa.

Leitura B, vale o modelo gráfico quando ele divergir do texto. Nesse caso a implementação atual está errada no ponto divergente e precisa ser refeita a partir do modelo conferido, com evidência nova de seção e página do modelo, antes de qualquer ativação. Consequência, mais trabalho de conferência, e a regra passa a cobrar o que o estudante vê no exemplo.

## Alcance pendente de TIT-001

A fonte não diz, no trecho conferido, se o formato da seção primária vale para títulos sem indicativo numérico, como REFERÊNCIAS, APÊNDICE, ANEXO, RESUMO e SUMÁRIO. Hoje a implementação avalia títulos de nível 1 das regiões textual e pós-textual, o que inclui REFERÊNCIAS. Isso pode estender a regra além do que a fonte diz.

Opções de alcance, para decidir junto:

1. Só títulos primários numerados da parte textual.
2. Títulos primários numerados e também os pós-textuais sem número, como REFERÊNCIAS e APÊNDICE.
3. Todos os títulos de nível 1, inclusive pré-textuais como RESUMO e SUMÁRIO, o que exige ampliar a implementação e aumenta falso positivo.

## Proposta de decisão para Bianca

Proposta, sem ativar nada até ela responder: escolher a leitura A ou B, e o alcance 1, 2 ou 3. Se a escolha for A com alcance 1 ou 2, a ativação é só ligar as regras e ajustar o alcance de TIT-001 se for 1, com testes. Se a escolha for B, primeiro registrar a evidência do modelo, com seção e páginas, refazer a verificação e só depois ativar. Enquanto não houver resposta, TIT-001 e TIT-002 continuam desligadas e aparecem no diagnóstico como não aplicadas por decisão registrada, sem gerar ocorrência nem correção.
