# NORMALIZA

Plataforma de revisão técnica e normalização de trabalhos acadêmicos. O estudante envia um DOCX já escrito; o sistema diagnostica a apresentação, explica cada ocorrência com a fonte normativa e aplica, numa cópia, só as correções autorizadas. O texto e as ideias continuam do estudante.

**Versão 0.1 + auditoria** — primeiro fluxo vertical, perfil `UFMG_TCC_GRADUACAO` (ABNT + Diretrizes UFMG, 3. ed., 2025).

> **Estado atual:** nenhuma regra normativa está ativa. As regras tiveram a fonte localizada por leitura automatizada e aguardam conferência humana (`documentation/VERIFICACAO_HUMANA.md`). Até lá, o diagnóstico mostra só a verificação técnica e avisa que ausência de ocorrência não significa conformidade.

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

## O que a v0.1 faz

- Recusa com mensagem clara: .doc, .docm, arquivo com senha, corrompido, ZIP bomb, XML com DTD.
- Lê a estrutura sem reconstruir o documento: seções, estilos efetivos, títulos, regiões pré-textual/textual/pós-textual, tabelas, imagens, notas, links, campos.
- Tem 25 regras normativas cadastradas (página, margens, tipografia, parágrafo, títulos, citação longa, paginação, estrutura, apresentação das referências), todas travadas até conferência humana, e 1 verificação técnica ativa. A v0.1 tinha 22 normativas; a conferência de 08/12/2026 acrescentou três. Origem de cada regra: `documentation/INVENTARIO_REGRAS.md`. Fichas de conferência, com implementação, localização (página impressa e do PDF separadas), conferência literal, aprovação e ativação em etapas distintas: `documentation/VERIFICACAO_HUMANA.md`.
- Gera cópia corrigida só com as ocorrências marcadas, confere integridade por comparação estrutural estrita e confere o PDF da cópia contra o do original; se qualquer conferência falhar ou for inconclusiva, a cópia não é entregue.
- Exporta DOCX, PDF, relatório em Markdown e histórico em JSON.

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
- `documentation/VERIFICACAO_HUMANA.md` — lista para conferir e ativar cada regra
- `documentation/AUDITORIA_TECNICA_2026-12-08.md` e `AUDITORIA_RESPOSTA_2026-12-08.md` — auditoria e andamento
