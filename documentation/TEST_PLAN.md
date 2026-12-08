# Plano de testes

Rodar tudo: `python -m pytest` na raiz (60 testes em cerca de 5 s, incluindo renderização com LibreOffice).

## Documentos de teste

Gerados em tempo de execução por `tests/fixtures/builders.py` (nenhum trabalho real de estudante no repositório):

- **TCC com problemas**: papel Carta, margens 2,5 cm, Calibri 11, entrelinha 1,15, alinhamento à esquerda, títulos fora do padrão, citação com recuo 3 cm em 12 pt, tabela, imagem, legenda, fonte, hyperlink, nota de rodapé em 12 pt, item de lista, seção em paisagem com quadro, cabeçalho com campo PAGE centralizado, referências justificadas em 1,5.
- **TCC conforme**: atende às regras objetivas ativas.
- **Mesmo TCC regravado pelo LibreOffice**: XML de outro editor, para garantir diagnóstico equivalente.

## Cobertura por critério obrigatório da especificação

| Critério | Teste |
|---|---|
| 1. Original intacto | `test_api.py::test_full_vertical_flow` (bytes e permissão somente leitura), `test_corrections_preserve.py::revised` |
| 2. Cópia abre no Word ou compatível | integridade “Abre com python-docx”; renderização LibreOffice em `test_render.py` |
| 3. Formatação não altera texto | `test_text_images_tables_notes_links_preserved`, integridade “Texto idêntico” |
| 4. Imagens e relações preservadas | `test_only_document_xml_changes`, integridade de `r:embed` |
| 5. Tabelas preservadas | contagem de `w:tbl`/`w:tr`; `len(tables)` |
| 6. Notas e hyperlinks permanecem | inventário pós-correção |
| 7. Quebras de seção mantidas | `len(sections) == 3`; `test_landscape_section_untouched` |
| 8. Paginação validada após renderização | `test_render.py` (páginas ≥ 3); página inicial declarada “não verificável” |
| 9. PDF corresponde à revisão | cobertura de texto ≥ 95% no PDF da cópia |
| 10. Toda correção tem histórico | `test_changelog_has_one_entry_per_authorized_finding` |
| 11. Toda regra aplicada tem fonte | carregador recusa regra ativa sem localização; changelog leva a fonte |
| 12. Regras não verificadas não viram certeza | `test_disabled_rule_never_produces_findings`, `test_enabling_unverified_rule_is_refused` |

## Regressão

`tests/regression/test_regression.py`: corrigir página não muda parágrafos; corrigir corpo não muda títulos, citações, legendas, células, pré-textuais nem referências; correção de título preserva o texto; diagnóstico determinístico.

## Segurança

`test_upload_validation.py`: .doc, .pdf, extensão errada, vazio, criptografado/OLE, não ZIP, ZIP corrompido, pacote sem partes Word, .docm, ZIP bomb, path traversal, XXE.

## A fazer

- Corpus de documentos reais anonimizados (com autorização) gerados no Word para Windows e macOS e no Google Docs.
- Abrir as cópias no Microsoft Word de fato (automação em Windows) — hoje a garantia é python-docx + LibreOffice.
- Testes de frontend (Playwright) no CI; nesta etapa o fluxo foi exercitado manualmente com Playwright.
