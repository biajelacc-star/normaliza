# Resolução das sete pendências (08/12/2026)

Branch `fix/inventario-e-coerencia-motor`, local, sem push nem merge. Continuação de `CORRECOES_2026-12-08_INVENTARIO_E_MOTOR.md`.

## O que não mudou

- Nenhuma regra normativa foi ativada: só UFMG-PAG-007, que é técnica, está ativa.
- Nenhuma força normativa, confirmação, gravidade, automação, status de validação ou ativação mudou.
- EST-001 não foi reclassificada.
- Nenhum trecho, número de página ou associação ABNT foi registrado como dado da regra.

## 1. Regras de fonte menor: decidido manter quatro regras

Teste: `tests/formatting/test_small_text_group.py`.

| Regra | Verificação | Situação |
|---|---|---|
| CIT-001 | `long_quote.small_text`, só citações longas | Própria, com função compartilhada com TIP-007 |
| TIP-006 | `footnotes.format`, função própria | Própria; só diagnostica, sem correção |
| TIP-007 | `small_text.captions`, só legendas e fontes | Própria |
| NUM-002 | `pagination.number_size` | Sem implementação; bloqueada |

**Corrigido:** a entrelinha era fixa (1,0) no código e no corretor. Agora é lida de cada regra.

**Mantido:** o tamanho 10 ou 11 é escolha do usuário. Desde o commit `4f72d90` o sistema não impõe 10 pt.

## 2. Página impressa e página do PDF

Contrato alterado depois da análise de impacto (`ANALISE_IMPACTO_CONTRATO_PAGINAS.md`):
- os campos `section`, `page_printed`, `page_pdf` e `locator` substituem `page` e `location`;
- a falta justificada de uma das páginas não bloqueia a regra;
- uma página pendente bloqueia;
- nenhum número de página é estimado.

O "página 8" da conferência ficou só em nota, nas duas páginas. Teste: `test_source_pages.py`.

## 3. NUM-001 e SUM-001: exigência separada de critério técnico

Proposta aplicada sem criar identificadores, porque o inventário continua com 26. Cada regra declara `criteria`:

| Regra | Critérios normativos (a confirmar) | Critérios técnicos |
|---|---|---|
| NUM-001 | `exibicao` e `posicao`, implementados; `algarismos`, não implementado | `campo_automatico`: só sugestão, rotulado como não exigência |
| SUM-001 | `correspondencia` | `comparacao_entradas` e `campo_toc`; nada implementado |

Os títulos foram revistos e a justificativa está no inventário.

**Alternativa não aplicada:** criar IDs técnicos próprios (ex.: uma verificação auxiliar para o campo PAGE). Isso mudaria o inventário para 27 ou mais e só pode ser feito com decisão sua.

Teste: `test_criteria.py`.

## 4. EST-001: análise, sem reclassificar

- **O que verifica:** se há títulos com o texto INTRODUÇÃO e REFERÊNCIAS marcados com estilo de título.
- **Por que é normativa hoje:** foi cadastrada na v0.1 com fonte UFMG ("seção sobre estrutura do trabalho"), por leitura automatizada. A força está como informativa e provisória.
- **Declarado × executado:**
  - a presença dos elementos (exigência da fonte, a confirmar) está misturada com a marcação por estilo (critério técnico);
  - os nomes procurados estão fixos no código;
  - a redução de confiança das outras regras acontece no analisador mesmo com a regra desligada.

**Alternativas:**
- **A.** Manter como está até a conferência.
- **B.** Reclassificar como técnica.
- **C.** Declarar critérios, como em NUM-001: presença dos elementos (normativo) e marcação por estilo (técnico).

**Recomendação: C.** Preserva o ID, separa as duas naturezas e não muda a classificação até você conferir a fonte.

## 5. TIT-001: alcance sobre títulos sem indicativo numérico

Na leitura automatizada (não conferida), a seção 2.2 dá o formato das seções primárias (caixa alta, negrito, sem recuo) e não diz se ele vale para títulos sem indicativo numérico.

A regra hoje avalia os títulos de nível 1 das partes textual e pós-textual. Isso alcança títulos não numerados, como REFERÊNCIAS.

O alcance não foi alterado, e a pendência está registrada na regra. A regra segue bloqueada até a conferência. As páginas impressa e do PDF não foram determinadas.

## 6. EST-002: ficha catalográfica

Leitura automatizada, não conferida:
- **Página impressa 10:** lista de elementos; tese e dissertação exigem ficha, e monografias seguem as normas do curso.
- **Seção 3.2.2, página impressa 15:** detalhes.

Não consegui obter a página do PDF nem o texto literal conferível. A regra, a ocorrência e as notas do perfil agora dizem "ainda não conferida". O sistema não generaliza a obrigatoriedade para TCC.

## 7. Correspondência UFMG e ABNT

Todas as regras continuam `not_established`. A evidência exigida para registrar uma correspondência foi ampliada:
- norma e edição;
- seção;
- página impressa, quando houver;
- página do PDF;
- trecho literal confirmado;
- quem conferiu e quando.

Evidência parcial é recusada.

## Testes

`python3 -m pytest tests --ignore=tests/e2e`: **491 passaram**. O registro de conferência (`VERIFICACAO_HUMANA.md`) é verificado por teste contra as regras.
