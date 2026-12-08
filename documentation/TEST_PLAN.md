# Plano de testes

## Como rodar e registrar

```bash
scripts/run_tests.sh                      # suíte backend; grava log e JUnit em reports/
NORMALIZA_E2E=1 scripts/run_tests.sh      # inclui o teste de interface (Playwright)
```

O script imprime a linha final do pytest, o caminho do log e o commit. Números de testes não devem ser copiados à mão para a documentação: valem o log e o resultado do CI (`.github/workflows/tests.yml`, artefato `relatorio-testes`).

Última execução registrada nesta etapa: **104 passed** em 12,4 s, com `NORMALIZA_E2E=1`, no commit `b58fbf1` (antes dos commits só de CI e documentação), no ambiente de desenvolvimento do Claude (Python 3.13, LibreOffice, poppler). O CI no GitHub ainda não tinha resultado visível quando esta página foi escrita.

## Perfil real × conferência simulada

O perfil real não tem regra normativa ativa (aguardam conferência humana). Para testar a lógica, `tests/conftest.py` cria em memória um perfil com conferência **simulada** (ID terminado em `__SIMULACAO_DE_TESTE`). Testes que provam a trava usam o perfil real: `tests/rules_engine/`, `test_api.py::test_real_profile_produces_no_normative_findings_until_human_verification`, `tests/e2e/`.

## Documentos de teste

Gerados em tempo de execução (nenhum trabalho real de estudante no repositório):

- `tests/fixtures/builders.py` — TCC com problemas (Carta, margens 2,5, Calibri 11, entrelinha 1,15, títulos fora do padrão, citação longa, tabela, imagem, hyperlink, nota de rodapé, lista, seção em paisagem, campo PAGE centralizado, referências justificadas) e TCC conforme.
- `tests/fixtures/complex_builder.py` — recursos avançados: caixa de texto em `mc:AlternateContent`, equação OMML, comentário, células mescladas (`gridSpan`, `vMerge`), marcador, cabeçalho de primeira página diferente, quebra de seção contínua, hyperlink, nota, imagem e alteração de formatação controlada pendente.
- O TCC com problemas regravado pelo LibreOffice (XML de outro editor).

## Cobertura por critério da especificação

| Critério | Testes |
|---|---|
| 1. Original intacto | `test_api.py::test_full_vertical_flow`; `test_corrections_preserve.py` |
| 2. Cópia abre no Word ou compatível | integridade "Abre com python-docx"; PDF pelo LibreOffice (`tests/rendering/`) |
| 3. Formatação não altera texto | integridade "Texto idêntico" e comparação estrutural |
| 4. Imagens e relações preservadas | comparação estrutural; `r:embed`; número de imagens no PDF |
| 5. Tabelas preservadas | `test_complex_preservation.py` (células mescladas, adulteração detectada) |
| 6. Notas e hyperlinks | `test_corrections_preserve.py`, `test_complex_preservation.py` |
| 7. Quebras de seção | seção paisagem intacta; quebra contínua preservada |
| 8. Paginação após renderização | `tests/rendering/test_render.py`; início da numeração declarado não verificável |
| 9. PDF corresponde à revisão | texto ≥ 95% e número de imagens; falha/inconclusivo bloqueia (`test_render.py`) |
| 10. Toda correção tem histórico | `test_changelog_has_one_entry_per_authorized_finding`; opção escolhida registrada |
| 11. Toda regra aplicada tem fonte | `tests/rules_engine/test_loader_coherence.py` |
| 12. Regra não verificada não vira certeza | `tests/rules_engine/test_validation_gate.py`, `test_loader_coherence.py`, teste de API e e2e com perfil real |

## Auditoria (08/12/2026)

| Achado | Testes |
|---|---|
| REGRA-001 | `tests/rules_engine/test_validation_gate.py` |
| REGRA-002 | `tests/rules_engine/test_loader_coherence.py` |
| DOCX-001/002 | `tests/document_integrity/test_complex_preservation.py` (preservação e 9 adulterações detectadas), `tests/rendering/test_render.py` (fail-closed) |
| SECURITY-001 | `tests/document_integrity/test_upload_validation.py` |
| RULES-003 | `tests/rules_engine/test_normative_force.py` |
| PROFILE-001 | `tests/rules_engine/test_normative_force.py` (avisos e rótulos) |
| TEST-001 | `scripts/run_tests.sh`, CI, `tests/e2e/test_ui_flow.py` |

## Regressão

`tests/regression/test_regression.py`: corrigir página não muda parágrafos; corrigir corpo não muda títulos, citações, legendas, células, pré-textuais nem referências; título preserva o texto; diagnóstico determinístico.

## A fazer

- Corpus real anonimizado (com autorização) gerado no Word (Windows e macOS) e no Google Docs.
- Abrir as cópias no Microsoft Word de fato.
- Fixtures de SmartArt, objeto OLE incorporado e imagem ancorada.
- Confirmar a primeira execução do CI no GitHub.
