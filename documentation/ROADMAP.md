# Roteiro

## Feito (v0.1 — 08/12/2026)

- Fase 1 — Fundação: arquitetura, modelo de regras, perfil UFMG com fontes localizadas, estratégia de preservação, testes.
- Fase 2 — Motor documental: upload seguro, leitura OOXML, seções, estilos efetivos, parágrafos e tabelas, inventário, relatório estrutural.
- Parte da Fase 3: página e margens, tipografia, entrelinha, parágrafos, títulos, citação longa (apresentação), referências (apresentação), detecção de campo de página.
- Fluxo vertical completo: upload → validação → leitura → diagnóstico → relatório → correções autorizadas → DOCX + PDF + relatório + histórico.

## Feito (v0.2 — 08/12/2026)

- Correção automática de notas de rodapé (tamanho e entrelinha), com verificação de integridade das notas.
- Seção primária em nova página (NBR 14724:2024), sumário automático e fiel aos títulos (Diretrizes p. 26), natureza do trabalho (p. 14).
- Página de cada ocorrência a partir do PDF renderizado do original; link para o PDF na interface.
- Extensão `UFMG_EBA_DESIGN_MODA` criada desativada, com as perguntas a levar ao curso.

## Próximos passos, em ordem

1. **Conferência humana das fontes**: abrir o PDF das Diretrizes UFMG e marcar cada regra `source_located` como `human_verified` (ou corrigir valores). Tarefa curta, alto impacto na confiança.
2. **Regra de curso (EBA / Design de Moda)**: levar ao colegiado ou à biblioteca da EBA as perguntas de `profiles/extensions/ufmg_eba_design_moda.json` e ativar as regras com fonte.
3. **Fase 3, restante**: inserção/ajuste de número de página por seção (cabeçalhos e quebras de seção), conferência dos números do sumário contra a paginação impressa, anverso/verso.
4. **Fase 4 — Citações e referências**: reconhecimento autor-data, verificação cruzada citação ↔ referência, modelos por tipo de fonte da NBR 6023:2025, consulta assistida a Crossref/DataCite com confirmação obrigatória.
5. **Fase 5 — IA auxiliar**: revisão linguística pontual, sempre como sugestão, com aviso de processamento externo e consentimento.
6. **Fase 6 — Interface e persistência**: projetos e histórico por usuário (PostgreSQL/Supabase), visualização de página com PDF.js e navegação até o trecho, comparação antes/depois.
7. **Fase 7 — Expansão**: projeto de pesquisa (NBR 15287:2025), artigo, outras unidades e instituições; APA só com regras validadas.

## Antes de qualquer uso comercial

As Diretrizes UFMG autorizam reprodução com citação da fonte e proíbem uso comercial. O NORMALIZA guarda só parâmetros e descrições próprias, com referência à página; ainda assim, obter orientação jurídica e, se necessário, autorização da Biblioteca Universitária antes de comercializar.
