# NORMALIZA

Plataforma de revisão técnica e normalização de trabalhos acadêmicos. O estudante envia um DOCX já escrito; o sistema diagnostica a apresentação, explica cada ocorrência com a fonte normativa e aplica, numa cópia, só as correções autorizadas. O texto e as ideias continuam do estudante.

**Versão 0.2** — primeiro fluxo vertical + etapa 2 da Fase 3, perfil `UFMG_TCC_GRADUACAO` (ABNT + Diretrizes UFMG, 3. ed., 2025).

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

Testes: `python -m pytest` na raiz.

## O que a v0.1 faz

- Recusa com mensagem clara: .doc, .docm, arquivo com senha, corrompido, ZIP bomb, XML com DTD.
- Lê a estrutura sem reconstruir o documento: seções, estilos efetivos, títulos, regiões pré-textual/textual/pós-textual, tabelas, imagens, notas, links, campos.
- Avalia 24 regras ativas (página, margens, tipografia, parágrafo, notas, títulos, seção em nova página, citação longa, paginação, sumário, natureza do trabalho, estrutura, apresentação das referências).
- Informa a página de cada ocorrência (PDF do original renderizado) e oferece o PDF do original na interface.
- Extensão de Design de Moda (EBA) criada e desativada até haver fonte do curso.
- Gera cópia corrigida só com as ocorrências marcadas (inclusive notas de rodapé), confere integridade (texto, imagens, relações, tabelas, notas, seções) e renderiza PDF para conferência.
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
