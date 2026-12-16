# Decisão: EST-002 e TIT-004 seguem desligadas (15 para 16/12/2026)

As duas regras continuam cadastradas e desligadas. Nenhuma das duas gera
ocorrência nem correção. O diagnóstico lista as duas como não aplicadas, com
o motivo. Ativar qualquer uma exige evidência completa nova e decisão
registrada, não só vontade de fechar a lista.

## EST-002, ficha catalográfica

Evidência completa já registrada na regra: Diretrizes UFMG 3. ed. 2025,
capítulo 3, página impressa 10, página 11 do PDF. A ficha é obrigatória
para teses e dissertações e, para monografias, segue as normas vigentes nos
cursos. Para TCC de graduação, a exigência depende do curso, e o perfil
atual não conhece o curso da pessoa.

Ativar assim geraria aviso permanente em todo diagnóstico ou falso positivo
de ausência. O lugar certo continua sendo os detalhes da versão na tela,
como já está. Ativar só quando o perfil passar a conhecer a regra do curso
da pessoa, por exemplo com uma pergunta no envio ou perfis por curso.

## TIT-004, seção primária em nova página

As Diretrizes UFMG 3. ed. 2025 não trazem essa exigência, como já estava
registrado na regra em 15/12/2026. Fora das Diretrizes, há indício forte na
camada ABNT: um resumo da biblioteca da Universidade Estadual Vale do
Acaraú sobre a ABNT NBR 14724, quarta edição de 16/12/2024, cita o item
5.2.2 dizendo que, em trabalho só no anverso, os títulos das seções
primárias devem começar em nova página, e em anverso e verso, em página
ímpar. Fonte:
https://www.uva.ce.gov.br/wp-content/uploads/sites/143/2025/05/biblioteca-atualizacao-abnt-nbr-14724-2024.pdf

O guia oficial da Biblioteca da Escola de Arquitetura da UFMG sobre as
principais mudanças da NBR 14724 de 2024, de abril de 2025, foi lido e não
menciona começo de seção primária em nova página no texto extraído. Fonte:
https://sites.arq.ufmg.br/biblioteca/orientacao-normalizacao/

Motivos para não ativar agora:

1. O resumo de outra universidade não é o texto da norma nem uma fonte da
   UFMG, e o perfil do NORMALIZA é o das Diretrizes UFMG, que silenciam
   sobre o ponto. Inventar a exigência no perfil seria exatamente o que o
   produto promete não fazer.
2. Detectar nova página num DOCX sem renderizar não é confiável. O título
   pode cair no topo por fluxo natural do texto, por quebra manual, por
   quebra de seção ou pela propriedade de quebra antes do parágrafo, e só a
   última é legível direto no arquivo. Ativar assim poluiria o diagnóstico
   com falso positivo e falso negativo.

Caminho para fechar depois: conferir o item 5.2.2 no texto da NBR 14724 de
2024 pelo catálogo do Sistema de Bibliotecas da UFMG, decidir se a camada
ABNT entra no perfil mesmo sem as Diretrizes falarem, e só então implementar
como atenção, nunca erro, usando quebra antes do parágrafo e quebra de
seção como sinais, declarando o que não dá para provar.
