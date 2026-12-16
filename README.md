# NORMALIZA

Plataforma de revisão técnica e normalização de trabalhos acadêmicos. O estudante envia um DOCX já escrito; o sistema diagnostica a apresentação, explica cada ocorrência com a fonte normativa e aplica, numa cópia, só as correções autorizadas. O texto e as ideias continuam do estudante.

**Versão 0.1 + auditoria** — primeiro fluxo vertical, perfil `UFMG_TCC_GRADUACAO` (ABNT + Diretrizes UFMG, 3. ed., 2025).

> **Estado atual (branch de melhoria sobre a versão candidata 0.2.0-rc1):** o fluxo completo funciona e está testado, incluindo interface: envio, leitura, diagnóstico, revisão, correção autorizada e exportação. **Ainda não está normativamente concluída:** 23 regras normativas estão ativas com evidência conferida no PDF oficial das Diretrizes UFMG, 2 seguem desligadas, EST-002 porque a ficha catalográfica depende do curso e TIT-004 sem evidência completa no perfil UFMG, decisão em `documentation/DECISAO_EST002_TIT004.md`, e a leitura não foi validada com trabalhos reais (`documentation/VALIDACAO_DOCUMENTOS.md`). Estado, limitações e o que falta: `documentation/ESTADO_MVP.md`.
>
> **Vitrine e próximo passo:** a página de apresentação está publicada no Canva, https://pbodesign.my.canva.site/normaliza, com o botão de acesso para convidados ainda desabilitado. O deploy gratuito de convidados está preparado, sem ter sido feito: `render.yaml` e `Dockerfile` sobem um serviço único no plano gratuito do Render, interface estática servida pela própria API, senha de convidados só por variável de ambiente e sessão de 2 h. Criar o serviço, definir a senha e fazer o primeiro deploy depende de autorização nova de Bianca. Depois do deploy, o botão da página do Canva passa a apontar para o endereço real.

## Rodar

Requisitos: Python 3.11+, Node 20+, LibreOffice (para o PDF de conferência) e poppler-utils.

```bash
# API
pip install -r backend/requirements.txt
cd backend && uvicorn api.main:app --port 8000

# Interface (outro terminal)
cd frontend && npm install && npm run dev     # http://localhost:3000
```

Sem servidor, pela linha de comando:

```bash
cd backend
python cli.py diagnosticar ~/tcc.docx
python cli.py corrigir ~/tcc.docx --todas-seguras      # gera tcc_NORMALIZA.docx, .pdf e _relatorio.md
```

Testes: `scripts/run_tests.sh` (grava log em `reports/`); com interface: `NORMALIZA_E2E=1 scripts/run_tests.sh`.

## O que a versão candidata faz

- Recusa com mensagem clara: .doc, .docm, arquivo com senha, corrompido, ZIP bomb, XML com DTD.
- Lê a estrutura sem reconstruir o documento: seções, estilos efetivos, títulos, regiões pré-textual/textual/pós-textual, tabelas, imagens, notas, links, campos.
- Tem 27 regras normativas cadastradas (página, margens, tipografia, parágrafo, títulos, citações, paginação, estrutura, sumário, resumo, apresentação das referências), 25 ativas com evidência conferida e 2 desligadas, EST-002 por decisão registrada e TIT-004 sem fonte e implementação. TIT-001 vale só para primária numerada textual, TIT-002 sinaliza negrito secundário como atenção, pela divergência entre texto e Figura 1 das Diretrizes, CIT-003 sinaliza sobrenome em caixa alta na chamada e RES-001 confere extensão do resumo e palavras-chave, e 1 verificação técnica ativa. Total: 26 regras ativas. O trecho literal das Diretrizes fica só na evidência interna, API, tela e relatório mostram resumo parafraseado com seção e página. A v0.1 tinha 22 normativas; a conferência de 08/12/2026 acrescentou três. Origem de cada regra: `documentation/INVENTARIO_REGRAS.md`. Fichas de conferência, com implementação, localização (página impressa e do PDF separadas), conferência literal, aprovação e ativação em etapas distintas: `documentation/VERIFICACAO_HUMANA.md`.
- Gera cópia corrigida só com as ocorrências marcadas, confere integridade por comparação estrutural estrita e confere o PDF da cópia contra o do original; se qualquer conferência falhar ou for inconclusiva, a cópia não é entregue.
- Exporta DOCX, PDF, relatório em Markdown (do diagnóstico, a qualquer momento, e de cada revisão) e histórico em JSON.
- Declara, sem descartar, o que não avalia: caixas de texto, tabelas, equações, SmartArt, gráficos, objetos OLE, notas de fim, alterações controladas.

## O que não faz (por princípio)

Não escreve, completa nem reescreve conteúdo; não inventa dados bibliográficos; não promete aprovação; não aplica regra sem fonte localizada.

## Documentação

- `documentation/PRODUCT_SPEC.md` — especificação de produto (original)
- `documentation/ARCHITECTURE.md` — arquitetura, decisões e riscos de preservação
- `documentation/RULES_ENGINE.md` — modelo de dados e regras ativas
- `documentation/DOCUMENT_PROCESSING.md` — leitura, correção e integridade
- `documentation/TEST_PLAN.md` — testes e critérios de aceite
- `documentation/ROADMAP.md` — próximos passos
- `documentation/SOURCES.md` — registro de conferência de normas e fontes
- `documentation/VERIFICACAO_HUMANA.md` — fichas de conferência (gerado; um teste garante que está atualizado)
- `documentation/ESTADO_MVP.md` — versão candidata: como foi testada, estado de cada componente, limitações e o que falta
- `documentation/CONFERENCIA_REGRAS.md` — fichas para aprovar as regras conferidas (gerado por `scripts/conference.py`)
- `documentation/VALIDACAO_DOCUMENTOS.md` — bateria com documentos reais (`scripts/validate_documents.py`) e o que ainda não foi validado
- `documentation/PUBLICACAO.md` — auditoria de produção, segurança e plano de disponibilização controlada (`deploy.env.example`, `scripts/check_production.py`, `scripts/purge_storage.py`, `render.yaml`, `Dockerfile`, `scripts/simulate_512mb.py`)
- `documentation/DECISAO_EST002_TIT004.md` — por que EST-002 e TIT-004 seguem desligadas e o que falta para ativar
- `documentation/validacao/PROTOCOLO_USO_REAL.md` — como testar com trabalhos reais autorizados e transformar erros em testes
- `documentation/COMUNIDADE_ESPECIFICACAO.md` — Comunidade (Feedbacks e Apoie o NORMALIZA): especificação, viabilidade e arquitetura; **não implementada**, prevista para depois do MVP
- `documentation/INVENTARIO_REGRAS.md` — as 28 regras, origem e histórico
- `documentation/AUDITORIA_TECNICA_2026-12-08.md` e `AUDITORIA_RESPOSTA_2026-12-08.md` — auditoria e andamento
