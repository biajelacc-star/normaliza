# Processamento documental

## Leitura

1. `validate_upload()` confere o arquivo antes de abrir qualquer XML.
2. `DocxPackage.from_bytes()` carrega as entradas do ZIP em memória, guardando ordem, data e tipo de compressão.
3. `parse_xml()` usa parser lxml sem entidades, sem rede e sem DTD, e recusa qualquer `<!DOCTYPE`.
4. `StyleResolver` calcula a formatação efetiva:
   - parágrafo: `pPr` direto → cadeia `basedOn` do estilo de parágrafo → `docDefaults/pPrDefault`;
   - run: `rPr` direto → estilo de caractere → estilo de parágrafo → `docDefaults/rPrDefault`;
   - fontes de tema (`minorHAnsi`, `majorHAnsi`) resolvidas pelo `theme1.xml`;
   - `firstLine` e `hanging` resolvidos pelo nível mais próximo que define um deles.
5. `analyze()` monta o `DocumentModel`: seções (papel, orientação, margens, cabeçalhos, `pgNumType`), parágrafos com papel e região, cabeçalhos com campo PAGE, notas de rodapé e inventário.

## Página de cada ocorrência

Na API e na linha de comando, o original é renderizado em PDF (LibreOffice). `document_analyzer/pages.py` procura o início de cada parágrafo no texto de cada página, avançando de forma monotônica (nunca volta para trás e olha no máximo 3 páginas adiante). Parágrafo não encontrado fica sem página. A página é a folha física do PDF, não o número impresso, e a paginação do LibreOffice pode diferir da do Word.

## Correção

1. Recarrega o original (nunca a cópia anterior).
2. Confere o SHA-256 do original contra o do diagnóstico.
3. Aplica, em ordem de ID, só as ocorrências autorizadas que têm `fix`.
4. Reserializa apenas `word/document.xml` e, quando a correção é de nota de rodapé, `word/footnotes.xml`.
5. Reempacota copiando as demais partes byte a byte.
6. Roda `integrity.verify()`; se qualquer item falhar, a cópia é descartada e o usuário recebe o motivo.
7. Renderiza o PDF com LibreOffice em perfil temporário isolado e confere a extração de texto (cobertura mínima de 95% das palavras do documento).

## Verificação de integridade

- mesmas partes do pacote, mesma ordem;
- partes não editadas idênticas byte a byte;
- `document.xml` bem formado;
- texto de cada parágrafo idêntico;
- códigos de campo (`instrText`) e texto excluído (`delText`) idênticos;
- contagem igual de parágrafos, tabelas, linhas, desenhos, VML, hyperlinks, quebras de seção, campos, referências de nota, marcadores, âncoras de comentário, revisões, quebras e controles de conteúdo;
- multiconjunto de referências `r:id`/`r:embed`/`r:link` idêntico;
- para cada outra parte editada (notas): texto, estrutura e marcas de nota idênticos;
- abertura com python-docx.

## O que nunca é alterado

Texto, ordem de parágrafos, relações, imagens, tabelas (estrutura e conteúdo), notas, cabeçalhos e rodapés, campos, comentários, estilos, numeração, seções em paisagem.

## Limitações conhecidas (v0.1)

- Formatação vinda de numeração e de estilos de tabela não entra no cálculo efetivo.
- Inserção ou reposicionamento de número de página não é automatizado (exige manipular cabeçalhos e seções com cuidado; previsto para a Fase 3).
- Números de página do sumário não são conferidos contra a paginação impressa.
- Impressão anverso/verso (seção primária em página ímpar) não é verificada.
