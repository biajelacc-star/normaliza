# Auditoria técnica — NORMALIZA

**Data:** 08/12/2026  
**Base:** main, commit `5de5d81c6bcdea3fe2b9d4efb0f42869fd0ae642`  
**Branch de revisão:** `audit/review-findings-and-safety-gate`

## Limite da auditoria
Revisão estática do código publicado. Não executei pytest, frontend, LibreOffice nem Microsoft Word neste ambiente. Portanto, não considero testes aprovados sem execução verificável.

## Correção aplicada nesta branch

### REGRA-001 — Regra com fonte apenas localizada podia gerar erro normativo
**Gravidade: crítica.** `documentation/SOURCES.md` declara que a leitura automatizada localizou trechos, mas que falta conferência humana página a página. Entretanto, `engine.py` executava regras `enabled=true` com status `source_located`.

**Alteração:** o motor agora só executa regras normativas com `human_verified`; verificações técnicas próprias do produto podem usar `auxiliary_check`. Regras `source_located` aparecem como desativadas, com explicação, sem gerar achados nem correções.

**Teste adicionado:** `tests/rules_engine/test_validation_gate.py`. Ainda precisa ser executado.

## Achados e correções recomendadas

### REGRA-002 — O carregador aceita status insuficiente
Arquivo: `backend/rules_engine/loader.py`. Atualmente, o carregador só bloqueia `pending_source_verification`; deve validar coerência entre `enabled` e status. Regras normativas só podem ser habilitadas em `human_verified`. `auxiliary_check` deve ficar restrito a verificações técnicas não normativas. Criar teste de carregamento para regra ativa `source_located`.

### DOCX-001 — Cópia byte a byte de partes não alteradas não garante preservação visual total
Arquivo: `backend/document_processor/ooxml.py`. Ao reserializar `word/document.xml`, testar namespaces, markup alternativo, campos, objetos incorporados e recursos avançados do Word. Criar fixtures com SmartArt, caixas de texto, equações, campos PAGE/TOC, comentários, notas, imagens ancoradas, hyperlinks, tabelas mescladas, quebras contínuas e cabeçalhos/rodapés distintos. Se não puder preservar com segurança, bloquear a correção afetada e avisar.

### DOCX-002 — Integridade precisa ir além de texto e contagens
Ampliar inventário e comparação de partes ZIP, relações/alvos, IDs de imagens, notas, comentários, bookmarks, campos, objetos, estilos, propriedades de seção e tabelas/células mescladas. Fazer comparação visual de páginas renderizadas. Falhar de forma segura quando inconclusivo.

### UX-001 — Diagnóstico sem página
O motor localiza parágrafo/seção, mas a especificação pede página. Página depende de renderizador, fonte e paginação; não inferir por índice de parágrafo. Gerar renderização temporária, mapear trechos DOCX para páginas PDF por correspondência robusta, marcar a página como aproximada quando necessário e recalcular após alterações de layout. Nunca inventar página.

### BIBLIO-001 — Motores de citação e referência vazios
`backend/citation_engine` e `backend/reference_engine` contêm apenas inicializadores. Implementar parser de citações, parser de referências por tipo, conferência cruzada, DOI/ISBN/URL e metadados externos com origem e confirmação humana. Não inventar metadados. Testar livros, capítulos, artigos, teses, sites, legislação, imagens e audiovisual.

### RULES-003 — Distinguir obrigação, recomendação e condição
Adicionar `normative_force` (`required`, `recommended`, `conditional`, `informational`). Representar alternativas válidas como condições. Exemplo: separação de parágrafos admite mais de uma apresentação; não impor recuo como única opção. Sugestões não devem virar erros nem gerar correção automática sem escolha do usuário.

### PROFILE-001 — Perfil UFMG geral não é regra universal de todo curso
Exibir aviso persistente para confirmar regras do curso/unidade/orientador. Diferenciar não conformidade ao perfil geral de não conformidade a exigência específica. Requisitos condicionais não devem ser erros sem confirmação.

### TEST-001 — Número de testes documentado precisa ser verificável
`TEST_PLAN.md` declara 60 testes. Fazer CI com pytest e publicar contagem, resultado e duração reais; adicionar Playwright. Não declarar testes aprovados sem log.

### SECURITY-001 — Limites do pacote ZIP/XML
Além de validar XML/DOCTYPE, limitar entradas, tamanho total descompactado, tamanho individual, taxa de compressão, caminhos duplicados e consumo de memória/CPU. Rejeitar nomes de partes duplicados. Executar LibreOffice isolado, sem rede, com temporários limpos.

## Ordem do próximo ciclo
1. Executar suíte completa e validar a trava REGRA-001.
2. Corrigir REGRA-002.
3. Conferir manualmente cada regra UFMG antes de ativá-la.
4. Ampliar integridade OOXML e renderização.
5. Implementar mapeamento de páginas.
6. Desenvolver citações e referências.
7. Evoluir a interface quando o diagnóstico estiver confiável.

## Instrução para Claude Code
Trabalhe na branch `audit/review-findings-and-safety-gate`. Execute a suíte completa e corrija falhas introduzidas pela trava, sem removê-la para fazer os testes passarem. Depois implemente REGRA-002 e DOCX-002 em commits pequenos, com testes. Não habilite regra normativa sem status `human_verified` e localização precisa da fonte. Ao concluir, informe comandos executados, testes aprovados/reprovados e limitações restantes.
