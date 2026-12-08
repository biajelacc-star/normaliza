# Comunidade: Feedbacks e Apoie o NORMALIZA

**Situação:** especificação registrada em 08/12/2026, a pedido de Bianca. **Apoie o NORMALIZA implementado** (branch `feat/apoie-pix`, ver seção 7). Feedbacks, contestação e gestão administrativa: **não implementados**. Fica para a etapa seguinte à conclusão do MVP (ver `ESTADO_MVP.md`). Nada aqui altera o fluxo principal, as regras ou a versão candidata 0.2.0-rc1.

## 1. Especificação (resumo fiel do pedido)

### Estrutura
- Área **Comunidade**, acessível pela navegação, com duas partes independentes: **Feedbacks** e **Apoie o NORMALIZA**.
- Mesma identidade visual: editorial, organizada, discreta.

### Feedbacks
- **Categorias:**
  - sugestão de melhoria;
  - reportar bug ou erro;
  - problema de formatação;
  - erro de normalização;
  - solicitação de nova funcionalidade;
  - avaliação da experiência de uso;
  - contestação de regra normativa.
- **Formulário:** categoria; título; descrição detalhada; anexos opcionais; identificação ou envio anônimo; data de envio e número de protocolo, gerados pelo sistema.
- **Status:** 1. Recebido; 2. Em análise; 3. Em desenvolvimento; 4. Resolvido.
- **Consulta do andamento:** por mecanismo seguro, sem expor dados pessoais.
- **Gestão administrativa:**
  - listar e filtrar por categoria e status;
  - ver descrição e anexos;
  - mudar o status;
  - registrar observações internas;
  - responder quando houver identificação e canal autorizado.
- **Sem acesso público** aos relatos individuais.

### Contestação de regra normativa
- **Campos:** regra questionada; descrição do problema; trecho ou referência da fonte; página e seção, quando houver; anexo comprobatório opcional.
- **Encaminhamento:** sempre para avaliação humana.
- **Invariante:** uma contestação **nunca** altera regra, classificação, fonte ou ativação. Relato de usuário é informação para investigação, não evidência normativa verificada.

### Apoie o NORMALIZA
- **Formato:** doação voluntária e pontual, por intermediador confiável.
- **Garantias:**
  - nenhum dado de cartão na plataforma;
  - confirmação da contribuição;
  - doação claramente opcional;
  - nenhuma funcionalidade, recurso ou prioridade de atendimento condicionado a pagamento.
- **Proibido:** assinaturas, planos premium, publicidade, bloqueios artificiais, pop-ups insistentes, cobrança recorrente não pedida, urgência ou pressão.
- Doações são a única modalidade de contribuição financeira prevista.
- **Texto de apresentação** (definido por Bianca, usar sem alteração):

  > Apoie o NORMALIZA. O NORMALIZA é um projeto independente dedicado a tornar a normalização acadêmica mais acessível, clara e confiável. Se a plataforma contribuiu com seu trabalho ou se você acredita na importância desse projeto, considere fazer uma contribuição voluntária. Sua ajuda contribui para a manutenção da plataforma, melhorias contínuas, infraestrutura e desenvolvimento de novas funcionalidades. Toda contribuição é espontânea e faz diferença. O acesso às funcionalidades não depende de doações.

### Privacidade e segurança
- Proteção de dados pessoais e envio anônimo.
- Controle de acesso administrativo.
- Validação dos anexos e proteção contra arquivos maliciosos.
- Política de retenção e exclusão.
- Documentos acadêmicos nunca expostos nem usados sem autorização.
- Armazenamento seguro.
- Relatos são privados entre o usuário e a equipe.

### Ordem
Primeiro o MVP; depois, nesta ordem:
1. Feedbacks;
2. bugs;
3. contestação;
4. gestão administrativa;
5. doações.

## 2. O que já existe e pode ser reaproveitado

| Componente atual | Reaproveitamento |
|---|---|
| `backend/security/upload_validation.py` (limites de tamanho, ZIP bomb, DTD, macros, senha) | Validação de anexos DOCX. Para PDF e imagem, falta um validador irmão com o mesmo padrão (assinatura do arquivo, tamanho, recusa de SVG/HTML). |
| `backend/security/rate_limit.py` e `client_key` | Limite de envios por IP no formulário e na consulta de protocolo (contra abuso e adivinhação de protocolo). |
| `backend/security/limits.py` (processo isolado, limites de CPU e memória) | Inspeção de anexos fora do processo principal. |
| `api/main.py`: padrão de armazenamento por diretório com ID aleatório, original somente leitura, `DELETE` que apaga tudo | Mesmo padrão para anexos, em pasta **separada** (`storage/community/`), nunca misturada com os documentos analisados. |
| `GET /api/profiles/{id}/rules` | Lista de regras para o campo "regra questionada", com ID e versão do perfil. |
| `rules_engine/verification.py`: formato de página (`page_printed` e `page_pdf`, `{status, value, note}`) | O mesmo formato na contestação, para não confundir página impressa e página do PDF. |
| `scripts/conference.py` (evidência → regra, só com validação e sem ligar) | Caminho humano da contestação aceita: a equipe transforma a contestação num rascunho de evidência e conclui pelo fluxo de conferência já testado. A contestação não escreve em regra. |
| Relatórios com `rule_id`, `finding_id` e `profile_version` | Uma contestação pode citar exatamente a ocorrência e a versão do perfil em que aconteceu. |
| `frontend/src/app/globals.css` (paleta e tipografia) e os padrões de formulário, tags de status e mensagens de `Revisor.tsx` | Telas da Comunidade com a mesma identidade. |
| `frontend/src/lib/api.ts` (tratamento de erro e rate limit) | Cliente das rotas novas. |
| Testes: TestClient, Playwright com servidores temporários | Mesma estrutura de testes de API e de interface. |

## 3. Viabilidade técnica e custos

**É viável sem comprometer o produto principal**, desde que o módulo fique isolado:
- rotas próprias (`/api/community/...`);
- armazenamento próprio;
- nenhuma importação de código que escreva em regras.

Não precisa de dependência nova:
- **SQLite:** vem com o Python e basta para relatos, status e filtros, num arquivo só;
- **FastAPI e o upload multipart:** já estão no projeto.

| Item | Custo | Observação |
|---|---|---|
| Banco de dados (SQLite) | R$ 0 | Um arquivo; precisa de backup |
| Armazenamento de anexos | Desprezível no início | Limite por anexo (ex.: 10 MB) e por relato (ex.: 3) |
| Painel administrativo | R$ 0 | Páginas no mesmo frontend, protegidas |
| Notificações por e-mail | Adiar | Exigem um provedor SMTP; a consulta por protocolo cobre o início sem custo |
| Hospedagem | Já necessária para o MVP | A Comunidade usa o mesmo servidor |
| Doações | Só taxa por transação do intermediador | Sem mensalidade nas opções abaixo |

**Opções de intermediador** (taxas consultadas em 08/12/2026; conferir antes de contratar):

| Opção | Taxa informada pelo provedor | Prós | Contras |
|---|---|---|---|
| Mercado Pago, link de pagamento | Pix 0,99%; cartão de crédito 4,98% (recebimento na hora) | Pix e cartão; quem paga não precisa de conta; página de pagamento hospedada | Conta Mercado Pago; checar regras para recebimento como pessoa física |
| GitHub Sponsors | Sem taxa para patrocínio vindo de conta pessoal (até 6% de contas de organização); aceita pagamento único; disponível no Brasil | Custo zero; combina com projeto de código | Quem apoia precisa de conta no GitHub; valores em dólar |
| Stripe (Pix) | Taxa não confirmada nesta pesquisa | API madura | Pix para contas fora do Brasil é operado via parceiro, como compra internacional (IOF); exige conta Stripe |
| Chave Pix com QR estático | Normalmente sem taxa para pessoa física, com exceções definidas pelo Banco Central | Simples | Sem confirmação automática; expõe o nome do recebedor; não é "intermediador" |

**Recomendação técnica:**
- Usar só **link para página de pagamento hospedada** pelo intermediador (Mercado Pago ou GitHub Sponsors), sem integração de API no início.
- O NORMALIZA não recebe nem guarda nenhum dado de pagamento.
- A confirmação é a do próprio intermediador.
- Um webhook de "obrigado" é opcional e pode vir depois.

Isso cumpre todos os requisitos com o menor risco.

**Não é orientação jurídica ou contábil:** receber doações como pessoa física ou com CNPJ tem efeitos fiscais e de declaração. Vale consultar um contador antes de abrir o recebimento.

## 4. Arquitetura proposta (para implementar depois do MVP)

### Backend
Novo pacote `backend/community/`, montado como router em `api/main.py`.

- **`models.py` (SQLite, `storage/community/community.db`):**
  - `reports`:
    - protocolo;
    - categoria;
    - título;
    - descrição;
    - status;
    - datas;
    - `consult_token_hash`;
    - contato (opcional, só com consentimento);
    - `consent_contact`;
    - `consent_attachment_use`.
  - `report_events`: histórico de status, visível ao usuário.
  - `internal_notes`: só da equipe.
  - `attachments`:
    - caminho fora da raiz pública;
    - hash;
    - tipo verificado;
    - tamanho.
  - `rule_contests`:
    - `rule_id`;
    - `profile_version`;
    - `finding_id` opcional;
    - trecho e referência;
    - seção;
    - `page_printed` e `page_pdf` (formato do motor);
    - `review_state` (recebida, em avaliação humana, procedente, improcedente).
- **Protocolo:**
  - não sequencial, por exemplo `NMZ-26-7K4Q-9XMP`;
  - mais um **código de consulta** secreto, mostrado uma única vez;
  - só o hash do código fica guardado;
  - a consulta exige protocolo e código e devolve status, histórico e a resposta pública, sem dado pessoal;
  - a consulta tem limite de tentativas.
- **Anexos:**
  - DOCX pelo validador atual;
  - PDF, PNG e JPEG por validador novo;
  - limite de tamanho e quantidade;
  - nunca servidos publicamente; só a equipe baixa;
  - remoção automática ao fim do prazo de retenção.
- **Rotas:**
  - `POST /api/community/reports`;
  - `POST /api/community/reports/{protocolo}/consulta` (código no corpo);
  - `DELETE` pelo próprio usuário, com protocolo e código;
  - rotas `/api/community/admin/...` protegidas.
- **Acesso administrativo**, por ordem de simplicidade:
  - **A.** Senha forte em variável de ambiente, sessão com cookie seguro, limite de tentativas. Custo zero.
  - **B.** Autenticação no proxy reverso.
  - **C.** Login via GitHub (OAuth). Mais dependências.

  Recomendação: A, com registro de cada ação administrativa.
- **Garantia testável da contestação:**
  - o pacote `community` não importa nada que escreva em `rules/`;
  - um teste verifica as importações;
  - criar ou aceitar uma contestação não muda o conteúdo das regras: o hash dos arquivos de regra é comparado antes e depois.

### Frontend
Rotas no App Router:
- `/comunidade`;
- `/comunidade/feedbacks`;
- `/comunidade/acompanhar`;
- `/comunidade/apoie`;
- `/admin/comunidade`.

Um cabeçalho de navegação discreto (hoje o app é uma página só). "Apoie" é um link na Comunidade e no rodapé, sem banners nem pop-ups.

Na tela de diagnóstico, cada ocorrência pode ter "Contestar esta regra", que abre o formulário já com `rule_id`, `finding_id` e versão do perfil. Esse botão é opcional e pode vir depois.

### Privacidade
**Coleta mínima:**
- sem login de usuário;
- o envio é anônimo por padrão;
- e-mail só se a pessoa quiser receber resposta.

**Documento anexado:**
- só com consentimento explícito para aquele uso;
- nunca usado para outro fim.

**Retenção (proposta, a decidir):**
- anexos apagados 90 dias depois de "Resolvido";
- relatos anonimizados depois de 12 meses;
- exclusão a pedido, por protocolo e código.

**Aviso de privacidade** curto na própria página.

## 5. O que precisa ser preparado desde já

**Código:** nada. A arquitetura atual já tem tudo de que o módulo depende:
- IDs de regra estáveis;
- versão do perfil nos relatórios;
- armazenamento configurável por pasta;
- validação de upload;
- limite de requisições.

Implementar agora só adicionaria superfície de risco antes do MVP fechar.

**Decisões de Bianca** (podem ser tomadas em paralelo, sem código):
1. Intermediador e titular do recebimento: pessoa física ou CNPJ. A taxa depende disso.
2. Modelo de acesso administrativo (A, B ou C) e quem da equipe acessa.
3. Prazos de retenção de relatos e anexos.
4. Se anexos DOCX de trabalhos serão aceitos (mais útil para "erro de normalização", mais sensível).
5. Canal de resposta: só consulta por protocolo ou também e-mail, que exige provedor.
6. Texto do aviso de privacidade.

## 6. Plano de implementação (depois do MVP)

1. Feedbacks: formulário, protocolo, código, consulta e retenção, com testes de API e de interface.
2. Reporte de bugs: categoria, anexos e validador de PDF e imagem.
3. Contestação de regra: campos estruturados e teste que prova que nenhuma regra muda.
4. Gestão administrativa: login, filtros, status, notas e resposta.
5. Apoie o NORMALIZA: página estática com o texto definido e link hospedado do intermediador escolhido.

## Fontes consultadas (08/12/2026)

- Mercado Pago, Link de pagamento (taxas): https://www.mercadopago.com.br/ferramentas-para-vender/link-de-pagamento
- GitHub Docs, About GitHub Sponsors: https://docs.github.com/en/sponsors/getting-started-with-github-sponsors/about-github-sponsors
- GitHub Docs, About sponsorships, fees and taxes: https://docs.github.com/en/enterprise-cloud@latest/sponsors/getting-started-with-github-sponsors/about-github-sponsors
- Stripe Docs, Pix: https://docs.stripe.com/payments/pix e https://edge-docs.stripe.com/payments/pix
- Resolução BCB nº 19/2020, como citada por Diário do Pará: https://diariodopara.com.br/seu-bolso/pix-taxado-conheca-as-regras

## 7. Apoie o NORMALIZA: implementação (08/12/2026)

**Decisão de Bianca:** só QR Code Pix estático, sem valor definido.

- **Página:** `/comunidade/apoie` (`frontend/src/app/comunidade/apoie/page.tsx`).
  - Texto definido por Bianca, sem alteração.
  - Instruções de uso e aviso de que o valor é livre.
  - Conferência do nome do recebedor no aplicativo do banco.
  - Botão "Copiar chave Pix" (`components/CopyPixKey.tsx`), que copia exatamente a chave de `lib/apoie.ts`.
  - Link "Ver QR Code ampliado".
- **Acesso:** link discreto "Apoie o NORMALIZA" no rodapé de todas as páginas. Sem banner, pop-up ou formulário.
- **QR Code:** `frontend/public/apoie/qr_pix_normaliza.png`, **usado sem alteração**.
  - O arquivo ainda não foi fornecido. Até lá, a página mostra um aviso e a chave.
  - Ao copiar o arquivo para esse caminho e gerar o build de novo, `tests/regression/test_apoie.py` confere que ele:
    - é PNG quadrado de pelo menos 250 px;
    - é Pix estático (campo 54, de valor, ausente);
    - contém a chave e o nome do recebedor.
- **Nenhuma integração financeira:**
  - sem API de pagamento, formulário, comprovante, rastreio, armazenamento ou requisição de rede na página;
  - sem dependência de pagamento no `package.json` nem no `requirements.txt`.

  Tudo isso é verificado por testes.
