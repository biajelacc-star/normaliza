# Roteiro

## Feito (v0.1 — 08/12/2026)

- Fase 1 — Fundação: arquitetura, modelo de regras, perfil UFMG com fontes localizadas, estratégia de preservação, testes.
- Fase 2 — Motor documental: upload seguro, leitura OOXML, seções, estilos efetivos, parágrafos e tabelas, inventário, relatório estrutural.
- Parte da Fase 3: página e margens, tipografia, entrelinha, parágrafos, títulos, citação longa (apresentação), referências (apresentação), detecção de campo de página.
- Fluxo vertical completo: upload → validação → leitura → diagnóstico → relatório → correções autorizadas → DOCX + PDF + relatório + histórico.

## Próximos passos, em ordem

1. **Conferência humana das fontes**: abrir o PDF das Diretrizes UFMG e marcar cada regra `source_located` como `human_verified` (ou corrigir valores). Tarefa curta, alto impacto na confiança.
2. **Regra de curso (EBA / Design de Moda)**: confirmar com o colegiado ou a biblioteca da EBA exigências próprias (ficha catalográfica, modelo de capa) e criar a extensão `UFMG_EBA_DESIGN_MODA`, ainda desativada.
3. **Fase 3, restante**: correção de notas de rodapé (estilo `FootnoteText`), inserção/ajuste de número de página por seção, NBR 14724:2024 sobre início de seção primária (conferir e ativar `UFMG-TIT-004`), sumário (NBR 6027:2012), mapeamento parágrafo → página pelo PDF.
4. **Fase 4 — Citações e referências**: reconhecimento autor-data, verificação cruzada citação ↔ referência, modelos por tipo de fonte da NBR 6023:2025, consulta assistida a Crossref/DataCite com confirmação obrigatória.
5. **Fase 5 — IA auxiliar**: revisão linguística pontual, sempre como sugestão, com aviso de processamento externo e consentimento.
6. **Fase 6 — Interface e persistência**: projetos e histórico por usuário (PostgreSQL/Supabase), visualização de página com PDF.js e navegação até o trecho, comparação antes/depois.
7. **Fase 7 — Expansão**: projeto de pesquisa (NBR 15287:2025), artigo, outras unidades e instituições; APA só com regras validadas.

## Antes de qualquer uso comercial

As Diretrizes UFMG autorizam reprodução com citação da fonte e proíbem uso comercial. O NORMALIZA guarda só parâmetros e descrições próprias, com referência à página; ainda assim, obter orientação jurídica e, se necessário, autorização da Biblioteca Universitária antes de comercializar.
