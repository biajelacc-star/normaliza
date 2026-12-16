# Escapes do teste diferente, correção de 2026-12-16

Arquivo de teste: `tcc-diferente.docx`, erros propositais diferentes do
teste anterior. No app no ar o diagnóstico bateu 5 erros, 11 atenções e
1 conferência manual. Três escapes foram corrigidos no motor, sem regra
nova e sem mudar a contagem: 26 verificações ativas, 2 desligadas.

## Corrigido

1. Citação longa sem recuo não reconhecida. Parágrafo textual longo, sem
   aspas, sem recuo de primeira linha e fechando com chamada
   autor-data-página agora é classificado como citação longa. CIT-001
   aponta fonte e entrelinha, CIT-002 aponta recuo 0 cm. Controle:
   parágrafo comum longo com recuo de primeira linha terminando em
   citação não entra, e citação curta entre aspas também não.
2. Sumário digitado sem estilo nem campo não identificado. Entradas logo
   depois do título SUMÁRIO, numeradas ou em caixa alta, com ou sem
   pontilhado e folha, agora são lidas como sumário. SUM-001 aponta
   entrada órfã, título sem entrada e sumário digitado como sugestão
   técnica, sem item de conferência manual.
3. Tamanho da paginação não lido. Campo PAGE sem texto no run, com
   tamanho explícito no run do campo, agora é lido. NUM-002 aponta
   fonte 14 no rodapé do arquivo diferente. Run de campo sem tamanho
   próprio não polui a leitura com o padrão herdado.

Resultado local no arquivo diferente depois da correção, perfil real:
6 erros, 13 atenções, 3 sugestões e nenhum item não verificável.
Antes: 5 erros, 11 atenções e 1 conferência manual.

## Pendência registrada, sem regra nova

- Aspas retas em citação curta: as Diretrizes UFMG 3ª edição conferidas
  não trazem exigência de aspas tipográficas localizada. Sem evidência,
  nenhuma regra foi criada.
- Legenda depois da imagem e sem indicação de fonte: as Diretrizes
  conferidas tratam de fonte menor para legendas e indicação das fontes,
  já cobertas por TIP-007, mas não foi localizada exigência de posição da
  legenda nem de presença obrigatória da linha de fonte para todo tipo de
  ilustração neste perfil. Sem evidência, a cobertura não foi ampliada.
