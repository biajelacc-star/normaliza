# Usuário confuso e descuidado, 2026-12-16

Teste de quem erra tudo: arquivo errado, documento bagunçado, clique
repetido, senha colada com espaço, baixar sem autorizar, autorizar tudo
sem ler, apagar e voltar, enviar o mesmo arquivo de novo.

## O que quebrava ou confundia

- Documento em branco, só com espaços ou só com imagem colada era aceito
  calado e ganhava diagnóstico de margem, que assusta e não ajuda.
- RESUMO, SUMÁRIO e REFERÊNCIAS digitados em caixa alta sem negrito não
  eram identificados, resumo e sumário constavam não identificados e a
  lista de referências não delimitava. O bloco do sumário digitado nunca
  fechava sem negrito, o documento inteiro continuava pré-textual.
- Citação sem ano, referência copiada sem ano, acesso sem data e tabela
  sem legenda passavam calados.
- Mensagem técnica em arquivo renomeado, assinatura ZIP, parte
  obrigatória do pacote e lista de ids de ocorrência.
- Senha colada com espaço no começo ou no fim reprovava.
- Arquivo gigante só era recusado depois de enviar inteiro.
- Documento apagado ou expirado respondia só não encontrado.

## Correções

- Sem texto lido, recusa clara pedindo conferir o arquivo. Documento
  muito curto avisa que pode ser arquivo errado.
- Marco exato em caixa alta entra mesmo sem negrito, menos dentro do
  bloco do sumário e com estilo de sumário, onde a palavra é entrada.
  O bloco do sumário fecha no marco real de introdução ou referências.
- Avisos curtos de conferência manual para citação sem ano, referência
  sem ano, acesso sem data completa e tabela sem legenda identificada.
  Aviso não é regra normativa nova e não promete conformidade.
- Mensagens de arquivo errado e de correção sem jargão nem ids.
- Senha com espaço colado entra, comparação continua em tempo constante.
- Frontend barra arquivo vazio, sem .docx ou acima de 30 MB antes de
  enviar, com a mesma mensagem curta do servidor.
- Documento fora do servidor explica exclusão ou retenção e pede reenvio.

## O que já estava certo

Senha errada e vazia recusadas, PDF e imagem renomeados recusados,
corrompido e gigante recusados, baixar revisão sem autorizar não
entrega, autorizar ocorrência manual não aplica, apagar apaga, enviar
de novo analisa de novo, clique duplo no botão fica travado enquanto
processa. Clique duplo na API cria revisão repetida, sem dano ao
original, fica como limite conhecido.

## Limites honestos

Link quebrado não é conferido, o NORMALIZA não abre links. Imagem
gigante dentro do documento com texto não ganha ocorrência própria.
Texto só em caixa de texto continua não avaliado e agora é recusado
quando é o documento inteiro. Sumário com página errada continua
conferência manual, a página real de cada título não é lida do DOCX.
