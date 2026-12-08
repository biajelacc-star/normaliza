# Auditoria de segurança e privacidade, antes de qualquer deploy

- **Data:** 08/12/2026.
- **Código auditado:** `a1b33d0` (branch `fix/inventario-e-coerencia-motor`, tag `v0.2.0-rc2` local) e a página Apoie (`04fbf2a`, branch local `feat/apoie-pix`).
- **Nada foi alterado nesta auditoria:** os achados e o plano aguardam a autorização de Bianca.
- **Premissa pedida:** UUID, link secreto e CORS **não** contam como autenticação nem autorização.
- **Escala de gravidade:**
  - **Crítica:** exposição ou perda de documentos sem esforço.
  - **Alta:** exposição ou indisponibilidade com esforço baixo.
  - **Média:** exige condição adicional.
  - **Baixa:** endurecimento.

## 1. Controle de acesso aos documentos (IDOR/BOLA)

**Risco.** Nenhum endpoint verifica quem está pedindo. A posse do ID basta para ler, baixar, gerar revisões e **apagar** o documento de outra pessoa.

**Evidência.** `backend/api/main.py`:
- `_doc_dir(doc_id)` só confere se o ID é um UUID e se a pasta existe;
- `GET /api/documents/{id}`, `/report`, `POST /revisions`, `GET /revisions/{rev}/{kind}` e `DELETE /api/documents/{id}` não pedem credencial nenhuma;
- não existe dono gravado em `meta.json`.

**Cenário de exploração.** O ID vaza por qualquer um destes caminhos:
- link de download copiado ou enviado por mensagem;
- histórico e gerenciador de downloads do navegador (as URLs de download contêm o ID);
- captura de tela;
- computador compartilhado de laboratório;
- log de proxy ou de CDN.

Com ele, um terceiro baixa o trabalho, o PDF e o relatório, ou apaga o documento. A senha de acesso no proxy (plano de `PUBLICACAO.md`) só autentica o **site**. Uma pessoa convidada com o ID de outra pessoa convidada acessa o documento dela.

**Gravidade:** Crítica.

**Correção recomendada:** **chave de proprietário por documento.**
- No envio, gerar uma chave aleatória de 256 bits, devolvida uma única vez ao navegador.
- Guardar só o hash (SHA-256) em `meta.json`.
- Exigir a chave em **todos** os endpoints do documento, no cabeçalho `Authorization: Bearer …`, com comparação em tempo constante.
- Downloads:
  - ou por `fetch` com o cabeçalho, salvando o arquivo no navegador (blob);
  - ou por URL assinada de uso curto (5 min), gerada sob pedido com a chave.
- Resposta 404 igual para "não existe" e "chave errada".
- A chave fica só na memória da aba, nunca em `localStorage` nem em URL. Fechar a aba significa perder o acesso; o documento é apagado em 24 h.

**Testes necessários.** Para cada endpoint (consulta, relatório, revisão, download dos 4 tipos, exclusão):
- sem chave → 404;
- chave errada → 404;
- chave do documento A no documento B → 404;
- chave certa → 200;
- a chave nunca aparece em resposta posterior nem em log;
- uma URL assinada vencida ou de outro documento → 404.

## 2. Isolamento entre documentos e usuários

**Risco 1: leitura sem restrição de arquivos.** A leitura isolada limita CPU, memória e tempo, mas roda com o mesmo usuário do sistema e enxerga todo o disco, inclusive a pasta de documentos. O LibreOffice também roda com acesso ao disco.

**Evidência.** `security/limits.py`:
- `multiprocessing` com `spawn` e `RLIMIT_AS` e `RLIMIT_CPU`;
- sem usuário separado, sem `chroot` e sem namespace de arquivos.

`export_engine/render.py` usa só o namespace de rede.

**Cenário de exploração.** Uma falha de execução de código no lxml ou no LibreOffice, disparada por um DOCX malicioso, leria os documentos de todos os outros usuários.

**Gravidade:** Média. Exige uma vulnerabilidade de execução de código nas bibliotecas, mas o impacto seria total.

**Correção.** Rodar a leitura e o LibreOffice:
- com um usuário do sistema próprio, sem permissão na pasta de documentos;
- recebendo o arquivo só pelo pipe ou pela pasta temporária;
- de preferência num contêiner ou em `bwrap` (bubblewrap), sem acesso ao `storage/`.

**Teste.** Um teste de leitura isolada tenta abrir um arquivo da pasta de documentos e deve receber "permissão negada". O mesmo teste vale para o processo do LibreOffice, que tenta ler um arquivo canário.

**Risco 2: LibreOffice com rede (fail-open).** Se `unshare -n` não estiver disponível no servidor, o LibreOffice roda **com rede** sem avisar.

**Evidência.** `render.py` (`_netns_prefix` devolve `()` e segue).

**Cenário.** Um DOCX com imagem vinculada externamente (`TargetMode="External"`) faz o servidor acessar uma URL escolhida pelo atacante na conversão para PDF. O ataque revela o IP do servidor e permite sondar a rede interna (SSRF).

**Gravidade:** Alta em hospedagem que bloqueia namespaces (muitos contêineres). Baixa onde o `unshare` funciona.

**Correção.**
- Fail-closed em produção: `NORMALIZA_REQUIRE_NETNS=1` recusa converter sem isolamento de rede.
- Além disso, remover ou neutralizar relações externas numa cópia temporária antes de renderizar. O DOCX entregue não muda.

**Teste.** Um DOCX sintético com imagem externa apontando para um servidor local de teste. A conversão não pode gerar nenhum acesso ao servidor, e sem `unshare` a API deve recusar com 503.

## 3. Endpoints de consulta, revisão, relatório, exportação e exclusão

| Achado | Evidência | Cenário | Gravidade | Correção | Teste |
|---|---|---|---|---|---|
| Todos dependem só do ID | item 1 | item 1 | Crítica | item 1 | item 1 |
| Revisões ilimitadas por documento, cada uma com DOCX e PDF gravados | `create_revision` cria uma pasta nova a cada chamada | 20 chamadas a cada 10 min por IP, por 24 h, enchem o disco | Média | No máximo 10 revisões por documento; teto de espaço por documento | 11ª revisão → 429; espaço total limitado |
| `/docs` e `/openapi.json` públicos | `FastAPI()` sem `docs_url=None` | Mapa completo da API para quem ataca | Baixa | Desligar em produção (`NORMALIZA_ENV=production`) | `GET /docs` → 404 em produção |
| Path traversal na revisão | `resolve()` e comparação com a pasta pai; `kind` em lista fechada | — | Mitigado | — | Já coberto (`test_production_privacy.py`) |
| Nome do arquivo no `Content-Disposition` | FileResponse do Starlette codifica o nome (RFC 5987); relatório com nome ASCII | — | Mitigado | — | Teste com aspas e quebra de linha no nome (a acrescentar) |

## 4. Exclusão integral depois de 24 h

| Achado | Evidência | Cenário | Gravidade | Correção | Teste |
|---|---|---|---|---|---|
| Sem envio novo, sem reinício e sem agendamento, nada é apagado | `purge_expired` só roda ao iniciar a API, a cada envio e por `scripts/purge_storage.py` | Servidor sem tráfego e sem cron mantém documentos por dias | **Alta** | Tarefa periódica dentro da API (a cada 15 min, com `asyncio`) **e** cron no servidor; `/api/health` informa a última limpeza | Relógio falso: documento com 24 h e 1 min some sem nenhum envio novo |
| Restos em `/tmp` | Upload multipart vai para `SpooledTemporaryFile` (em disco acima de 1 MB); o LibreOffice usa `TemporaryDirectory` | Um processo morto (OOM, timeout, deploy) deixa cópias do trabalho em `/tmp` | Média | Pasta temporária própria (`TMPDIR=/var/lib/normaliza/tmp`), limpa na partida e pela purga (arquivos com mais de 1 h) | Criar restos falsos e conferir a remoção |
| Backups do servidor | Fora do código | Backup diário da máquina guarda trabalhos por meses | **Alta** (LGPD) | Excluir `NORMALIZA_STORAGE` e `TMPDIR` dos backups; documentar | Item de checagem em `check_production.py` (ver item 8); procedimento de deploy |
| Logs do proxy | Fora do código; o log da API já troca IDs por `<id>` | O log de acesso do Caddy guarda URL com ID e IP por tempo indefinido | Média | Log do proxy sem caminho completo, ou com retenção de 7 dias | Conferir a configuração no deploy |

## 5. Uploads DOCX e PDF

| Achado | Evidência | Cenário | Gravidade | Correção | Teste |
|---|---|---|---|---|---|
| Corpo da requisição sem limite antes de chegar ao código | `await file.read(MAX+1)` só roda **depois** de o Starlette 1.7 ter gravado o upload inteiro em disco (`SpooledTemporaryFile` sem teto para arquivos) | Envio de 20 GB enche `/tmp` e derruba o servidor | **Alta** | Limite no proxy (`request_body max_size 31MB`) **e** middleware que recusa `Content-Length` acima de 31 MB ou corpo maior que isso (413) | Requisição de 100 MB → 413 antes de gravar em disco |
| ZIP bomb com tamanho declarado falso | A validação usa `file_size` do cabeçalho do ZIP | Na leitura, o Python limita o descompactado ao tamanho declarado; a leitura isolada tem teto de memória | Baixa (mitigado) | Manter; acrescentar o teste | DOCX com `file_size` falso não passa do limite de memória e é recusado |
| XML (XXE, entidades) | `_SAFE_PARSER`: `resolve_entities=False`, `no_network=True`, `load_dtd=False`; DOCTYPE recusado | — | Mitigado | — | Já coberto |
| Macros, senha, `.doc` e `.docm` | `upload_validation.py` | — | Mitigado | — | Já coberto |
| Upload de PDF | **Não existe hoje.** O PDF é gerado pelo próprio NORMALIZA | — | — | Ver item 10 (anexos da Comunidade) | — |

## 6. Abuso de requisições e contorno de limites

| Achado | Evidência | Cenário | Gravidade | Correção | Teste |
|---|---|---|---|---|---|
| Limite por endereço IPv6 completo | `client_key` usa o IP exato | Quem tem um bloco /64 troca de endereço a cada envio e não sofre limite | Média | Agrupar IPv6 por /64 | Dois IPs do mesmo /64 dividem o mesmo limite |
| Limite em memória, por processo | `RateLimiter` local | Com N workers, o limite real vira N vezes o configurado; um reinício zera o contador | Média | Um worker só nesta fase (documentar) ou contador compartilhado (arquivo ou SQLite) | Dois processos dividem a mesma cota |
| Ocupação das vagas de processamento | 4 vagas, até 120 s cada; 20 envios por IP a cada 10 min | Poucos IPs mantêm as vagas cheias com documentos lentos, e as outras pessoas recebem 503 | Média | No máximo 1 processamento simultâneo por IP; cota diária por IP; senha no proxy (reduz quem pode tentar) | Segundo envio simultâneo do mesmo IP → 429 |
| GET sem limite | Só POST passa por `rate_limited` | Força bruta de IDs é inviável (122 bits), mas consome CPU com relatórios | Baixa | Limite leve também em GET | GET em excesso → 429 |
| Cabeçalho `X-Forwarded-For` forjado | Corrigido em `a1b33d0` (vale o último IP, o que o proxy acrescentou) | — | Mitigado | — | Já coberto |

## 7. Proxy, CORS, HTTPS e cabeçalhos

| Achado | Evidência | Cenário | Gravidade | Correção | Teste |
|---|---|---|---|---|---|
| Frontend sem cabeçalhos de segurança | `next.config.ts` sem `headers()` | Sem CSP, um XSS futuro (em dependência ou no texto exibido) roda sem barreira; o site pode ser embutido em outro (clickjacking) | Média | CSP restrita (`default-src 'self'`; `connect-src` só a API; `frame-ancestors 'none'`), `Referrer-Policy`, `X-Content-Type-Options` e `Permissions-Policy` no Next ou no proxy | Conferir os cabeçalhos da página inicial e de `/comunidade/apoie` |
| Sem HSTS | Depende do proxy | Primeira visita por http interceptável | Média | `Strict-Transport-Security` no proxy | Cabeçalho presente em https |
| CORS | Só a origem configurada; `check_production.py` recusa `*` e `localhost` | — | Mitigado | Na hospedagem de mesma origem, desligar o CORS | Já coberto |
| HTTPS | Só no proxy | API exposta direto na porta 8000 | Alta, se a porta ficar aberta | API e frontend só em 127.0.0.1; firewall | `check_production.py` avisa se a API escuta fora de 127.0.0.1 |

## 8. Logs, variáveis de ambiente, credenciais e backups

| Achado | Evidência | Gravidade | Correção | Teste |
|---|---|---|---|---|
| Log da API | IDs trocados por `<id>`; o conteúdo nunca é registrado | Mitigado | — | Já coberto |
| Mensagem de erro do lxml | `OOXMLError(f"XML malformado: {exc}")` pode trazer linha e coluna, nunca o texto do trabalho; a API devolve mensagem genérica | Baixa | Não registrar `exc` completo em produção | Erro de XML sintético não grava trecho no log |
| Segredos no repositório | Nenhum encontrado; `.env*` ignorado; a API não usa segredo | Mitigado | Hash das senhas do proxy fora do repositório | Varredura de segredos no CI (a acrescentar) |
| Futura chave de assinatura das URLs (item 1) | Ainda não existe | — | Variável de ambiente obrigatória em produção, gerada no servidor | `check_production.py` recusa chave ausente ou curta |
| Backups | Item 4 | Alta | Item 4 | Item 4 |

## 9. Privacidade e LGPD

Não é orientação jurídica. Os pontos abaixo são técnicos e de transparência; vale validar com alguém da área.

| Achado | Gravidade | Correção |
|---|---|---|
| Não há aviso de privacidade. O trabalho tem dados pessoais (nome, matrícula, orientador) e pode ter dados de terceiros ou sensíveis (pesquisa com entrevistados, saúde) | **Alta** | Página "Privacidade" curta, com:<ul><li>quem é a controladora (Bianca);</li><li>a finalidade (só revisar o documento enviado);</li><li>o que é guardado e por quanto tempo (24 h, sem backup);</li><li>que nada é enviado a terceiros nem usado para outro fim;</li><li>como pedir exclusão e informação;</li><li>um contato.</li></ul> |
| IP em memória (limite) e nos logs do proxy | Baixa | Citar no aviso; retenção curta dos logs |
| Hospedagem fora do Brasil é transferência internacional | Média | Citar no aviso, ou escolher hospedagem no Brasil |
| Página Apoie mostra nome e cidade da recebedora | Decisão de Bianca | Já é mínimo: só o necessário para conferir o recebedor |
| Testes com trabalhos reais | Média | `PROTOCOLO_USO_REAL.md` já exige autorização, anonimização e exclusão |

**Teste:** o e2e confere o link para "Privacidade" no rodapé e o conteúdo mínimo da página.

## 10. Anexos da Comunidade (futuro)

Ainda não implementado. Requisitos para quando for:
- **Recebimento:**
  - PDF, PNG e JPEG reconhecidos pela assinatura do arquivo, nunca pela extensão;
  - SVG, HTML e executáveis recusados;
  - limite de 10 MB e de 3 anexos.
- **Tratamento:**
  - imagens reprocessadas, para retirar EXIF e eliminar arquivo poliglota;
  - PDF nunca aberto nem renderizado no servidor;
  - nome do arquivo trocado por um aleatório.
- **Guarda:**
  - pasta separada dos documentos, sem URL pública;
  - download só pela equipe autenticada, com `Content-Disposition: attachment` e `nosniff`;
  - exclusão no fim da retenção.
- **Antivírus (ClamAV):** opcional, com custo de memória no servidor.
- **Testes:**
  - arquivo poliglota recusado;
  - SVG recusado;
  - EXIF removido;
  - sem acesso ao anexo sem login de administrador;
  - exclusão por retenção.

## Classificação

### Bloqueadores de deploy (corrigir antes de qualquer acesso, mesmo controlado)
1. **Autorização por documento** (item 1): chave de proprietário e downloads sem ID exposto.
2. **Limite do corpo da requisição** antes de gravar em disco (item 5).
3. **Purga periódica dentro da API e exclusão de documentos dos backups** (item 4).
4. **LibreOffice fail-closed sem isolamento de rede** e relações externas neutralizadas (item 2).
5. **Aviso de privacidade** publicado (item 9).
6. **Autenticação do site** (senha por pessoa convidada no proxy), HTTPS com HSTS e API só em 127.0.0.1 (itens 7 e `PUBLICACAO.md`).

### Riscos aceitáveis numa liberação controlada (poucas pessoas convidadas, retenção de 24 h)
- Leitura e LibreOffice sem isolamento de arquivos (item 2, risco 1), se o servidor tiver só o NORMALIZA.
- Limites de requisição por processo e IPv6 sem agrupar (item 6), com um worker só e senha no proxy.
- Revisões ilimitadas por documento (item 3), mitigado pela retenção.
- Restos em `/tmp` (item 4), com limpeza manual na partida.
- CSP do frontend (item 7).

### Melhorias posteriores (antes de abrir ao público)
- Login de usuários (contas), se o público for amplo.
- Contador de limite compartilhado; cotas diárias.
- `/docs` desligado em produção; varredura de segredos no CI.
- Isolamento completo em contêiner ou `bwrap`, com usuário próprio.
- Anexos da Comunidade com os requisitos do item 10.

## Plano de correção (aguarda autorização)

| Passo | O que muda | Onde | Testes novos |
|---|---|---|---|
| 1 | Chave de proprietário, downloads por `fetch`/blob, 404 uniforme | `api/main.py`, `lib/api.ts`, `Revisor.tsx` | Matriz endpoint × (sem chave, chave errada, chave de outro documento, chave certa); e2e de download |
| 2 | Limite de corpo (413) + configuração do proxy | middleware na API; `PUBLICACAO.md` | 100 MB → 413 sem gravar em disco |
| 3 | Purga periódica, `TMPDIR` próprio, aviso sobre backup | `security/privacy.py`, `api/main.py`, `check_production.py` | Relógio falso; restos em `/tmp` |
| 4 | `NORMALIZA_REQUIRE_NETNS` e neutralização de relações externas | `export_engine/render.py` | DOCX com imagem externa; recusa sem `unshare` |
| 5 | Página de privacidade e link no rodapé | `frontend/src/app/privacidade` | e2e do link e do conteúdo |
| 6 | Cabeçalhos do frontend, HSTS e `/docs` desligado em produção | `next.config.ts`, proxy, `api/main.py` | Cabeçalhos presentes; `/docs` → 404 |

Estimativa: os passos 1 a 6 cabem numa etapa, em commits separados. Nenhum toca regras normativas, o motor de diagnóstico ou o sistema de correções. O passo 1 muda a forma de baixar arquivos na interface.
