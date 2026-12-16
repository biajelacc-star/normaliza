# Publicação do NORMALIZA 0.2.0-rc1: auditoria e plano de disponibilização controlada

Auditoria de 08/12/2026, na branch `fix/inventario-e-coerencia-motor`.

**Não houve deploy.** Este documento lista o que está pronto, o que bloqueia e o caminho mais simples e seguro para um primeiro acesso controlado.

> **Atualização de 15 para 16/12/2026, deploy gratuito preparado, sem deploy:** `render.yaml` e `Dockerfile` preparam um serviço único no plano gratuito do Render (512 MB, disco efêmero), com a interface exportada estática servida pela própria API na mesma origem, sem servidor Node em execução. O acesso de convidados saiu do proxy e entrou na API: `NORMALIZA_GUEST_MODE=1` exige a senha só por variável de ambiente e recusa subir sem ela, comparação em tempo constante, sessão assinada de 2 h em cookie HttpOnly, e a tela avisa que o disco é temporário, com retenção de 6 h. O PDF tem tempo limite explícito (`NORMALIZA_PDF_TIMEOUT_S=120`) e degradação honesta ligada só nesse ambiente: se o PDF não couber, entrega o DOCX corrigido e o relatório dizendo que a conferência visual ficou pendente; se os dois PDFs forem gerados e a comparação falhar, a cópia continua bloqueada. Simulação local com `scripts/simulate_512mb.py`: diagnóstico do documento grande sintético em 0,32 s, cópia corrigida com PDF em 6,57 s e pico de 280,6 MB de RSS da árvore do servidor, abaixo dos 512 MB, com a ressalva de que a CPU local não é a CPU fracionada do plano gratuito. A página de apresentação publicada é https://pbodesign.my.canva.site/normaliza, botão de convidados desabilitado até existir endereço real. Próximo passo, dependendo de Bianca: autorizar criar o serviço no Render, definir a senha de convidados no painel e fazer o primeiro deploy; só então ligar o botão do Canva. O texto abaixo descreve o plano anterior, com senha no proxy, e fica como alternativa para servidor próprio.

## 1. Estado do produto

| Parte | Situação |
|---|---|
| Backend (FastAPI) | Funciona e está testado. Uma instância com armazenamento em disco. |
| Frontend (Next.js) | Build de produção gerado sem erros. A URL da API é definida no build (`NEXT_PUBLIC_API_URL`). |
| Integração interface ↔ API | Testada pela interface no Chromium (desktop e iPad emulado). |
| PDF de conferência (LibreOffice) | Funciona onde o LibreOffice, o `pdftotext` e o `pdfimages` estão instalados. Sem eles, a cópia corrigida não é entregue (fail-closed). |
| Limites de upload e arquivos inválidos | Testados:<ul><li>30 MB;</li><li>ZIP bomb;</li><li>`.doc`, `.docm` e arquivo com senha;</li><li>DTD;</li><li>leitura isolada com limite de CPU e memória;</li><li>limite de requisições;</li><li>vagas de processamento.</li></ul> |
| Retenção e exclusão | Apagamento automático em 24 h (configurável) e exclusão a pedido, ambos completos. |
| Logs | O conteúdo dos trabalhos nunca é registrado. O ID do documento é trocado por `<id>` no log de acesso. |
| Segredos no repositório | Nenhum encontrado. `.env*` está no `.gitignore`. A API não precisa de segredo. |
| Safari e iPad | **Não testado no Safari real:** o motor WebKit não pode ser baixado neste ambiente. Testado com viewport, toque e agente de iPad no Chromium: sem rolagem horizontal, envio e diagnóstico funcionam. |

## 2. Segurança: o que foi verificado

| Pergunta | Resposta |
|---|---|
| Documentos podem ser acessados por terceiros? | Só por quem tiver o ID do documento. O ID é um UUID aleatório de 122 bits, impossível de adivinhar na prática. Não há listagem, e o 404 é igual para ID inválido e para ID inexistente. **Não há login:** qualquer pessoa que receba o link ou o ID acessa o documento até ele ser apagado. |
| O ID basta? | Para um acesso **controlado** (pessoas convidadas, retenção curta), sim, combinado com a senha de acesso no proxy (seção 3). Para acesso **público amplo**, não: falta separar quem enviou de quem não enviou (sessão ou chave por documento). |
| Os arquivos ficam guardados com segurança? | Ficam na pasta definida em `NORMALIZA_STORAGE`, fora do repositório e fora da pasta pública. O original é somente leitura. Nada é enviado a serviço externo. **Não há criptografia em disco**, que depende do servidor escolhido. |
| A exclusão é efetiva? | Sim. Original, revisões, PDFs, relatórios e histórico saem juntos, e depois tudo responde 404. A pasta temporária do LibreOffice é apagada após cada conversão. |
| Abuso de upload e de recursos? | Há proteção:<ul><li>limite de envios por IP;</li><li>vagas de processamento;</li><li>leitura isolada com limites de CPU, memória e tempo;</li><li>tamanho máximo de arquivo;</li><li>apagamento automático contra lotação do disco.</li></ul>Atrás do proxy, o IP considerado é o que o proxy acrescenta. Um cabeçalho forjado não escapa do limite (corrigido nesta etapa). |
| CORS | Só a origem definida em `NORMALIZA_CORS`. `scripts/check_production.py` recusa `*`, `localhost` e origem sem https. |
| Cabeçalhos | `Cache-Control: no-store`, `Referrer-Policy: no-referrer`, `nosniff` e `X-Frame-Options: DENY` em todas as respostas da API. |

**Bloqueio para acesso público amplo:** falta autenticação ou chave por documento. **Não é bloqueio** para o acesso controlado da seção 3.

## 3. Primeira disponibilização controlada (recomendação)

É a alternativa mais simples e segura sem escrever um sistema de login:

1. **Um servidor só** (máquina virtual Linux), com:
   - API: `uvicorn api.main:app --host 127.0.0.1 --port 8000 --proxy-headers`;
   - frontend: `next start` na porta 3000, local;
   - LibreOffice, `poppler-utils` (`pdftotext`, `pdfimages`) e `util-linux` (`unshare`).
2. **Proxy reverso com HTTPS e senha de acesso**, como o Caddy:
   - o mesmo domínio serve a interface (`/`) e a API (`/api/*`), então CORS só para essa origem;
   - autenticação básica HTTP com **uma senha por pessoa convidada**, revogável;
   - o navegador envia a senha também nos downloads.
   ```
   normaliza.exemplo.br {
       basic_auth {
           convidada1 <hash gerado por: caddy hash-password>
       }
       handle /api/* { reverse_proxy 127.0.0.1:8000 }
       handle { reverse_proxy 127.0.0.1:3000 }
   }
   ```
3. **Variáveis:** copiar `deploy.env.example` para fora do repositório e ajustar o domínio. Rodar `python3 scripts/check_production.py`; tem de terminar com "Configuração pronta".
4. **Retenção:** a API limpa sozinha ao iniciar, a cada envio e de hora em hora (`NORMALIZA_PURGE_INTERVAL_S`, padrão 3600). Agendar `scripts/purge_storage.py` a cada hora continua recomendado como redundância.
5. **Antes de liberar:**
   - rodar `NORMALIZA_E2E=1 scripts/run_tests.sh` no próprio servidor;
   - fazer um envio de ponta a ponta com um documento sintético, nunca um trabalho real;
   - abrir o site no Safari do iPad.

**Exige decisão de Bianca:**
- provedor e custo do servidor;
- domínio;
- quem recebe acesso;
- se a retenção de 24 h está boa.

O deploy só será feito com a sua autorização.

## 4. O que já pode ser usado

**Para pessoas convidadas, depois do deploy da seção 3:**
- envio de DOCX;
- diagnóstico com 23 regras normativas ativas com evidência conferida e 1 verificação técnica, 2 regras não aplicadas com motivo;
- lista das regras não aplicadas, com o motivo;
- elementos não avaliados declarados;
- relatório do diagnóstico;
- exclusão.

**Por Bianca, localmente:**
- bateria de validação com trabalhos reais (`validacao/PROTOCOLO_USO_REAL.md`);
- conferência das regras (`CONFERENCIA_REGRAS.md`).

## 5. O que ainda não deve ser usado

- **Diagnóstico como parecer normativo completo:** 23 regras estão ativas, mas EST-002 e TIT-004 seguem desligadas, exigências de curso e orientador estão fora do perfil e a leitura não foi validada com trabalhos reais. Ausência de ocorrência não significa conformidade.
- **Correção sem autorização:** nenhuma. Correção só é aplicada na cópia, com autorização ocorrência a ocorrência, e cópia sem integridade ou PDF conferidos não é entregue.
- **Acesso público aberto:** falta autenticação ou chave por documento.
- **Comunidade e feedbacks:** não estão implementados (ver `COMUNIDADE_ESPECIFICACAO.md`). O botão Dar feedback está ligado ao formulário aprovado por Bianca em 16/12/2026, ver FEEDBACK.md. A área Comunidade completa continua não implementada.
