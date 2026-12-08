# Validação com documentos

## Situação em 08/12/2026

| Tipo de documento | Testados | Situação |
|---|---|---|
| Trabalhos reais, anonimizados | **0** | Nenhum foi fornecido. Não criei documentos que se passassem por reais nem usei dados pessoais. |
| Sintéticos, gerados nos testes | 6 | Resultado em `validacao/relatorio_sinteticos.md` |

**A leitura e as correções não estão validadas com trabalhos reais.** Os sintéticos mostram que cada recurso é reconhecido quando aparece do jeito que o gerador o escreve. Eles não mostram como se comportam documentos escritos no Word, no LibreOffice ou no Google Docs por estudantes, com estilos improvisados, títulos sem estilo, tabelas coladas etc.

## Como rodar a bateria com documentos reais

1. Junte os DOCX numa pasta, por exemplo `~/validacao_normaliza/`. Os arquivos ficam na máquina; nada é enviado para fora.
2. Opcional, mas é o que permite medir acerto: para cada `trabalho.docx`, crie um `trabalho.esperado.json` com o que uma pessoa conferiu no documento (modelo abaixo).
3. Rode:
   ```bash
   python3 scripts/validate_documents.py ~/validacao_normaliza --saida ~/validacao_normaliza/relatorio.md --json
   ```
4. O relatório traz só contagens e o início do hash de cada arquivo, nunca trechos do texto. O comando termina com código 1 se algum arquivo:
   - não puder ser lido;
   - falhar na integridade da correção;
   - divergir do gabarito.

### Modelo de gabarito (`NOME.esperado.json`)

Preencha só o que você conferiu; categorias ausentes ficam "sem gabarito".

```json
{
  "titulos_por_nivel": {"1": 6, "2": 9, "3": 4},
  "sumario_campo": true,
  "sumario_entradas": 19,
  "numero_pagina": [{"onde": "header", "tamanho": [10.0], "formato": "padrão", "alinhamento": "right"}],
  "tabelas": 2,
  "imagens": 5,
  "legendas": 7,
  "fontes_ilustracoes": 7,
  "notas_rodape": 12,
  "cabecalhos": 2,
  "rodapes": 0,
  "quebras_pagina": 8,
  "quebras_secao": {"nextPage": 2},
  "secoes_paisagem": 1,
  "citacoes_longas": 3,
  "nao_avaliados": {"table_cell": 14}
}
```

### Anonimização sugerida (antes de colocar na pasta)

- Trocar nome, matrícula, orientador e instituição da capa e da folha de rosto por marcadores (`AUTOR`, `ORIENTADOR`).
- Apagar agradecimentos e dedicatória, ou trocar por texto neutro do mesmo tamanho.
- Em Arquivo > Informações > Inspecionar documento, remover propriedades, autor, comentários e revisões com nome.
- Manter a formatação, porque é ela que está sendo validada.

### Cobertura mínima recomendada

Cinco a dez trabalhos que, juntos, tenham:
- títulos de três ou mais níveis;
- sumário automático e sumário digitado;
- número de página no cabeçalho e no rodapé;
- tabelas, figuras com legenda e fonte;
- notas de rodapé;
- seção em paisagem;
- quebras de seção;
- um documento vindo do Google Docs e outro do LibreOffice;
- objetos incorporados (gráfico, equação, SmartArt).

## O que cada categoria cobre hoje

| Categoria | Validado com sintéticos | Sem validação |
|---|---|---|
| Títulos e níveis | Estilos Título 1 a 3; títulos numerados | Títulos sem estilo, só em negrito; estilos renomeados; Google Docs |
| Sumário | Campo TOC; sumário digitado com estilo de sumário; comparação com títulos | Sumários com tabulação e pontilhado variados; entradas quebradas em duas linhas |
| Paginação | Campo no cabeçalho e no rodapé, tamanho, alinhamento, formato romano | Numeração reiniciada por seção; capa sem número via "primeira página diferente" |
| Tabelas, imagens, legendas | Contagem; legenda "Tabela 1", "Figura 1"; "Fonte:" | Legendas em caixa de texto; figuras flutuantes; legenda abaixo vs. acima |
| Notas de rodapé | Tamanho e entrelinha | Notas com vários parágrafos; notas de fim |
| Cabeçalhos e rodapés | Leitura e campo de página | Cabeçalhos diferentes em páginas pares e ímpares |
| Quebras de página e de seção | Contagem e tipo | Quebras dentro de tabelas; "quebra de página antes" herdada de estilo |
| Retrato e paisagem | Seção em paisagem preservada nas correções | Paisagem só por rotação de página impressa |
| Objetos incorporados | SmartArt, OLE e equação declarados e preservados | Gráfico do Word (detecção escrita, sem documento de teste); avaliação de qualquer objeto (fora do MVP) |
