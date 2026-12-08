# Estado do MVP do NORMALIZA (08/12/2026)

- **Branch:** `fix/inventario-e-coerencia-motor`, local, sem push nem merge. A `main` continua em `5de5d81`.
- **Linha de base:** commit `67b2e59`, 492 testes passando (com 2 de interface), TypeScript e ESLint sem erros.
- **Agora:** 503 testes passando (`NORMALIZA_E2E=1 scripts/run_tests.sh`, log em `reports/`), TypeScript e ESLint sem erros.

## Estado por componente

| Etapa / componente | Estado | Evidência |
|---|---|---|
| **1. Envio** (DOCX, limites, rejeição de .doc/.docm/senha/ZIP bomb/DTD, taxa, isolamento) | Concluído e testado | `test_upload_validation.py`, `test_api.py`, `test_processing_limits.py` |
| **2. Leitura** (seções, estilos efetivos, títulos, regiões, tabelas, imagens, legendas, notas, cabeçalhos, campos) | Implementado, mas precisa de validação com trabalhos reais | Testado só com documentos gerados nos testes; falta uma amostra de DOCX reais de estudantes (Word, LibreOffice, Google Docs) |
| Elementos não avaliados (caixas de texto, tabelas, equações, SmartArt, gráficos, OLE, controles, notas de fim, alterações controladas) | Concluído e testado: são declarados e preservados | `coverage.py`; `test_mvp_flow.py`; `test_objects_preservation.py` |
| Avaliação desses elementos | Não implementado | Fora do escopo do MVP; aparece em "Não avaliado nesta versão" |
| Proteção do original | Concluído e testado | Original somente leitura; cada cópia parte dele; teste compara bytes |
| **3. Diagnóstico**: motor (carregamento, trava, critério único, rótulos de origem, força e critério técnico) | Concluído e testado | `tests/rules_engine/`: contrato, paridade, implementação, declarado × executado |
| Diagnóstico: regras normativas | Bloqueado por decisão normativa | 25 regras desligadas até conferência literal e páginas (ver abaixo) |
| **4. Revisão** (interface: ocorrências, detalhe com fonte, abrangência, força, regras aplicadas e não aplicadas com motivo, limitações) | Concluído e testado | `tests/e2e/test_ui_flow.py` (perfil real) |
| **5. Correção** (só autorizadas, alternativas por escolha, integridade estrita, PDF comparado, registro) | Implementado e testado com conferência simulada; no perfil real, bloqueado por decisão normativa | `test_mvp_flow.py`; e2e de correção pela interface; `test_alternatives.py`; integridade |
| **6. Exportação: DOCX corrigido** | Concluído e testado | API, CLI e e2e (download) |
| Exportação: PDF de conferência | Concluído e testado; depende do LibreOffice no servidor | `test_render.py`; o e2e confere o link |
| Exportação: relatório do diagnóstico (Markdown) | Concluído e testado | `GET /report?download=1`; botão na interface |
| Exportação: relatório da revisão | Concluído e testado | Correções com status e opção escolhida, pendências, integridade, limitações |
| Relatório em PDF ou DOCX | Não implementado | Hoje só em Markdown |
| Linha de comando | Concluído e testado | `test_mvp_flow.py` |
| Usuários, autenticação e retenção dos arquivos | Não implementado | Arquivos ficam em `storage/` até "Excluir do servidor"; acesso por ID aleatório, sem login |
| Implantação (deploy) | Não implementado | Sem autorização para publicar |

## O que foi corrigido nesta etapa

1. **Elementos não avaliados eram ignorados em silêncio.** Agora aparecem no diagnóstico, no relatório e na interface.
2. **Relatório do diagnóstico.** Antes só existia depois de gerar uma cópia corrigida, o que é impossível sem regra corrigível. Agora pode ser baixado a qualquer momento.
3. **Relatório incompleto.** Agora traz a seção "Limitações desta análise", o motivo de cada regra não aplicada e, em cada correção, o status e a opção escolhida.
4. **Interface.**
   - Estado vazio explica que "nenhuma ocorrência" não significa conformidade.
   - Painel com as regras aplicadas e as não aplicadas, com o motivo.
   - Botão "seguras" desabilitado quando não há o que corrigir.
   - Lista das correções aplicadas.
   - Marcas "critério técnico" e "conferência manual".
   - O texto do perfil deixou de prometer ABNT.
5. **Linha de comando.** `corrigir` sem nada corrigível agora explica o motivo.
6. **Avisos.** Distinguem regra que aguarda conferência de regra sem verificação implementada.
7. **Pendências normativas da orientação de conclusão:**
   - **EST-001:** o critério técnico (marcadores) ficou separado da presença dos elementos, sem reclassificar;
   - **REF-001:** a descrição não cita mais NBR;
   - **TIT-001 e TIT-002:** a divergência entre o texto e os modelos foi registrada, sem solução adotada;
   - **CIT-001, TIP-006, TIP-007, NUM-002:** já não impunham 10 pt (commits `4f72d90` e `9d68522`);
   - **páginas, NUM-001/SUM-001 e EST-002:** resolvidos na etapa anterior.

## Estado das 26 regras

O quadro completo, regra por regra, está em `VERIFICACAO_HUMANA.md`.

| Situação | Regras |
|---|---|
| Ativa (verificação técnica, não normativa) | PAG-007 |
| Conteúdo conferido; faltam trecho literal e páginas | PAG-001…006, TIP-001…007, TIT-001…003, CIT-001, CIT-002 (18) |
| Conteúdo conferido, sem verificação implementada | NUM-002 |
| Fonte só localizada por leitura automatizada | NUM-001, EST-001, EST-002, REF-001 |
| Origem não determinada e sem verificação implementada | TIT-004, SUM-001 |

Nenhuma regra normativa foi ativada. Nenhuma força normativa, status de validação ou ativação mudou nesta etapa.

## O que impede uma primeira versão utilizável

1. **Conferência humana (Bianca).** Com o perfil real, o usuário recebe hoje uma única verificação técnica e nenhuma correção. Para cada regra a ativar, falta:
   - o trecho literal;
   - a página impressa e a do PDF;
   - a confirmação das classificações provisórias;
   - a autorização de ativação.

   As 18 regras com conteúdo já conferido e verificação implementada são as mais próximas.
2. **Decisão de produto.** Você escreveu que "regras pendentes podem continuar cadastradas e disponíveis para revisão". Hoje elas aparecem só na lista "não aplicadas", sem examinar o documento. Há duas alternativas:
   - **A.** Manter assim.
   - **B.** Criar um modo de prévia, que executa as regras com conteúdo conferido e mostra as ocorrências como "não confirmadas", sem correção.

   B contraria a trava da auditoria ("regra sem conferência não produz achado") e só pode ser feito com sua decisão.
3. **Validação da leitura com trabalhos reais.** É preciso uma amostra anonimizada de DOCX de estudantes para medir falsos positivos (citação longa, legenda, títulos sem estilo).
4. **Hospedagem.** Para mais de um usuário, faltam autenticação ou link privado com expiração, retenção automática dos arquivos e implantação com LibreOffice.
5. **Verificações ausentes:**
   - NUM-002, que pode ser implementada quando você aprovar;
   - algarismos arábicos (NUM-001);
   - TIT-004 e SUM-001, depois que a fonte for localizada.
