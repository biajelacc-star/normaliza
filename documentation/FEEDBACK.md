# Feedback de convidados, botão configurável

Estado em 16/12/2026: Bianca aprovou e o formulário foi criado na conta Google dela, sem coleta de e-mail, sem login para responder e sem upload. Link público: https://docs.google.com/forms/d/e/1FAIpQLSc2y9Df_EoUIOjcI_pFsd4_CD2UL9YxQVWG-d8jM1a0Q3JUuQ/viewform. O botão Dar feedback está ligado na página de apresentação e, no app, pela variável NORMALIZA_FEEDBACK_URL no render.yaml, entrando no ar no deploy manual. Respostas ficam na aba Respostas do formulário, na conta dela.

## Como está ligado

1. No app de convidados: definir a variável de ambiente `NORMALIZA_FEEDBACK_URL` no painel do Render com o link https do formulário aprovado e fazer o deploy manual. O botão aparece no cabeçalho do app. Sem a variável, ou com link que não seja https, o botão continua oculto. A API só aceita link https sem credenciais embutidas, conferido em `tests/document_integrity/test_feedback_url.py`.
2. Na página de apresentação: preencher `FEEDBACK_URL`, no script no fim de `index.html` da página, com o mesmo link https. O botão Dar feedback e o aviso de não colar trecho do trabalho aparecem ao lado do botão de acesso para convidados.

Para desligar, basta esvaziar a variável no Render e esvaziar `FEEDBACK_URL` na página.

## Destino aprovado

Google Forms na conta de Bianca, gratuito, sem coleta de e-mail, sem login para quem responde e sem upload, conferido no link público em 16/12/2026.

## Campos exatos do formulário

Título: Feedback do NORMALIZA

Texto de abertura: Formulário curto e anônimo, sem login e sem envio de arquivo. Não cole trecho do seu trabalho, não informe seu nome e não informe a senha de convidados. Conte só o que aconteceu na tela.

1. O que aconteceu? Pergunta obrigatória, escolha única, com estas opções exatas: Travou ou não consegui usar. Apontamento errado. Ficou confuso. Sugestão. Contesto uma regra.
2. Em que parte foi? Pergunta opcional, escolha única: Entrada com senha. Envio do arquivo. Diagnóstico. Correções autorizadas. Download do resultado. Página de apresentação. Outro.
3. Qual regra ou apontamento, se souber? Pergunta opcional, resposta curta. Exemplo no texto de ajuda: CIT-003, RES-001, margem esquerda. Não cole trecho do trabalho.
4. O que você esperava que acontecesse? Pergunta opcional, resposta longa, com o aviso no texto de ajuda: Descreva com suas palavras, sem colar trecho do trabalho e sem dados pessoais.
5. Posso te chamar para conversar sobre isso? Pergunta opcional, escolha única: Não precisa. Pode, deixo meu contato na próxima pergunta. O contato é opcional e fica separado das respostas acima.

Configurações obrigatórias do formulário: não coletar e-mail, não exigir login, não aceitar upload de arquivo, não pedir nome, curso ou instituição como campo obrigatório. Se a ferramenta mostrar aviso de que o e-mail será registrado, trocar a configuração ou trocar de ferramenta antes de ligar o botão.
