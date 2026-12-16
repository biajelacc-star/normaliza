# Inventário das regras do perfil UFMG_TCC_GRADUACAO

Este documento registra quantas regras existem, de onde veio cada uma e o que mudou em cada versão. O teste `tests/rules_engine/test_inventory.py` compara a tabela abaixo com os arquivos de regra. Se alguém acrescentar, remover ou renomear uma regra sem atualizar este inventário, o teste falha.

## Contagem atual

- **28 regras cadastradas** no perfil.
- **27 regras normativas** (fonte: Diretrizes UFMG ou ABNT), 25 ativas e 2 desligadas com motivo (EST-002 e TIT-004).
- **1 verificação técnica** do NORMALIZA, sem força normativa (UFMG-PAG-007), ativa.
- Total: **26 regras ativas** em 16/12/2026, com a entrada da CIT-003, sobrenome do autor com só a inicial maiúscula na chamada, e da RES-001, resumo de 150 a 500 palavras com palavras-chave formatadas, achada na conferência de normas na internet.

A contagem anterior, "22 regras normativas", vem da versão v0.1 (commit `5de5d81`). Ela deixou de valer quando a conferência de Bianca (commit `26c2cfb`) acrescentou três regras. Nenhuma regra foi excluída ou renomeada desde a v0.1.

## Histórico de versões do inventário

| Commit | Data | O que mudou | Normativas | Técnicas | Total |
|---|---|---|---|---|---|
| `5de5d81` | 08/12/2026 09:27 | v0.1: primeiro cadastro | 22 | 1 | 23 |
| `5ea7ed1` | 08/12/2026 | Carregador exige coerência entre `enabled` e validação; regras sem conferência desligadas | 22 | 1 | 23 |
| `f97942c` | 08/12/2026 | Força normativa e alternativas válidas registradas | 22 | 1 | 23 |
| `9858f1c` | 08/12/2026 | Só formatação uniforme do JSON | 22 | 1 | 23 |
| `26c2cfb` | 08/12/2026 13:54 | Conferência de Bianca (seção 2.2, "página 8"): CIT-001 dividida; TIP-007 e NUM-002 criadas | 25 | 1 | 26 |
| `930f067`…`44352b1` | 08/12/2026 | Inventário, trava de implementação, alternativas, camadas de origem (branch `fix/inventario-e-coerencia-motor`) | 25 | 1 | 26 |
| `f6ca491`…`67b2e59` | 08/12/2026 | Páginas impressa e do PDF separadas; critérios técnicos separados em NUM-001 e SUM-001 (títulos revistos, IDs mantidos); pendências documentais registradas | 25 | 1 | 26 |
| `3c76489`…`v0.2.0-rc1` | 08/12/2026 | Conclusão do MVP: NUM-002 e critérios técnicos de NUM-001 e SUM-001 implementados (sem ativar); riscos de falso positivo e correção permitida registrados nas regras | 25 | 1 | 26 |

A branch `wip/fase3-etapa2` (commit `7a242bf`, pausada) tem mais quatro regras (UFMG-EST-003, EBA-MODA-001, EBA-MODA-002, EBA-MODA-003). Elas não fazem parte deste inventário: aquela branch liga regras sem a trava de conferência e só volta depois de refeita.

## As três regras acrescentadas

Todas vêm do ponto 4 da conferência de Bianca: "fonte 10 ou 11 e espaçamento simples aplicam-se a citações com mais de três linhas, notas de rodapé, paginação, legendas e indicação das fontes de ilustrações e tabelas. Para citações longas, recomenda-se recuo de 4 cm à esquerda."

| Regra | Tipo | Por que foi criada | Duplica outra? |
|---|---|---|---|
| UFMG-CIT-002 | Subdivisão de UFMG-CIT-001 | Na v0.1, CIT-001 juntava recuo de 4 cm, fonte menor e espaço simples numa regra só. Bianca indicou que o recuo de 4 cm é recomendação. Como uma regra tem uma só força normativa, o recuo virou regra própria (recomendada). CIT-001 ficou só com fonte e espaçamento. | Não. CIT-001 verifica tamanho e entrelinha; CIT-002 verifica o recuo. Mesmo alvo (citação longa), aspectos diferentes. |
| UFMG-TIP-007 | Cobertura nova | Legendas e indicação das fontes de ilustrações e tabelas estão no grupo de fonte menor, e a v0.1 não tinha regra para elas. | Não. Usa a mesma função de verificação de CIT-001, mas sobre outros parágrafos (legenda e fonte, não citação). O teste de inventário confere que os alvos não se sobrepõem. |
| UFMG-NUM-002 | Cobertura nova | A paginação está no mesmo grupo. A v0.1 só verificava se o número é automático e alinhado (NUM-001), não o tamanho. | Não. NUM-001 verifica o campo e o alinhamento; NUM-002, o tamanho da fonte. A verificação de NUM-002 não existe no motor, então a regra fica bloqueada (ver `CORRECOES_2026-12-08_INVENTARIO_E_MOTOR.md`). |

**Decisão de Bianca (08/12/2026): manter as quatro regras separadas** (CIT-001, TIP-006, TIP-007, NUM-002), cada uma com aprovação, implementação, verificação e ativação independentes. Funções técnicas podem ser compartilhadas sem misturar alvos, condições ou resultados. `tests/formatting/test_small_text_group.py` confirma isso:
- TIP-006 tem função própria;
- CIT-001 e TIP-007 compartilham a função com alvos disjuntos;
- ligar uma regra não ativa as outras;
- NUM-002 ganhou verificação real em `3110ca5` e continua desligada (falta trecho literal e páginas).

## Títulos revistos (IDs mantidos)

| Regra | Título anterior | Título atual | Justificativa |
|---|---|---|---|
| UFMG-NUM-001 | Número de página automático | Paginação: exibição e posição do número | O título apresentava o campo automático como exigência, sem evidência na fonte. O campo agora é critério técnico separado. |
| UFMG-SUM-001 | Sumário automático e correspondente aos títulos | Sumário correspondente aos títulos | Mesmo motivo: o campo TOC é critério técnico, não exigência. |

## Tabela completa

Origem: `v0.1` = cadastrada no commit `5de5d81`; `conferência` = criada no commit `26c2cfb`.

<!-- inventario:inicio -->
| ID | Título | Origem | Relação com outras regras | Natureza |
|---|---|---|---|---|
| UFMG-PAG-001 | Papel A4 | v0.1 | — | normativa |
| UFMG-PAG-002 | Margem superior | v0.1 | mesma verificação que PAG-003 a 005, outro lado | normativa |
| UFMG-PAG-003 | Margem esquerda | v0.1 | idem | normativa |
| UFMG-PAG-004 | Margem inferior | v0.1 | idem | normativa |
| UFMG-PAG-005 | Margem direita | v0.1 | idem | normativa |
| UFMG-PAG-006 | Orientação da página | v0.1 | — | normativa |
| UFMG-PAG-007 | Seções com configuração distinta | v0.1 | — | técnica |
| UFMG-TIP-001 | Família tipográfica do texto | v0.1 | — | normativa |
| UFMG-TIP-002 | Tamanho da fonte do texto | v0.1 | — | normativa |
| UFMG-TIP-003 | Entrelinha do texto | v0.1 | — | normativa |
| UFMG-TIP-004 | Alinhamento do texto | v0.1 | — | normativa |
| UFMG-TIP-005 | Separação de parágrafos | v0.1 | — | normativa |
| UFMG-TIP-006 | Notas de rodapé: fonte menor e espaço simples | v0.1 | grupo de fonte menor | normativa |
| UFMG-TIP-007 | Legendas e fontes de ilustrações e tabelas | conferência | grupo de fonte menor | normativa |
| UFMG-TIT-001 | Títulos de seções primárias | v0.1 | — | normativa |
| UFMG-TIT-002 | Títulos secundários a quinários: negrito e recuo | v0.1 | mesmo alvo que TIT-003, outro aspecto | normativa |
| UFMG-TIT-003 | Títulos secundários a quinários: maiúsculas | v0.1 | mesmo alvo que TIT-002, outro aspecto | normativa |
| UFMG-TIT-004 | Seções primárias em nova página | v0.1 | — | normativa |
| UFMG-CIT-001 | Citação longa: fonte menor e espaço simples | v0.1 (reduzida na conferência) | grupo de fonte menor; dividida com CIT-002 | normativa |
| UFMG-CIT-002 | Citação longa: recuo de 4 cm | conferência | subdivisão de CIT-001 | normativa |
| UFMG-CIT-003 | Citação: sobrenome do autor com só a inicial maiúscula | informação de Bianca em 16/12/2026, conferida nas fontes | mesmo tema que CIT-001 e CIT-002, outro aspecto: caixa do sobrenome na chamada | normativa |
| UFMG-NUM-001 | Paginação: exibição e posição do número | v0.1 (título revisto) | critérios normativos e técnico separados | normativa |
| UFMG-NUM-002 | Número de página: fonte menor | conferência | grupo de fonte menor | normativa |
| UFMG-EST-001 | Partes textual e pós-textual identificáveis | v0.1 | — | normativa |
| UFMG-EST-002 | Ficha catalográfica em TCC | v0.1 | — | normativa |
| UFMG-SUM-001 | Sumário correspondente aos títulos | v0.1 (título revisto) | critérios normativo e técnicos separados | normativa |
| UFMG-REF-001 | Apresentação da lista de referências | v0.1 | — | normativa |
| UFMG-RES-001 | Resumo: extensão e palavras-chave | normas na internet em 16/12/2026 | elemento pré-textual, sem sobreposição com EST-001 | normativa |
<!-- inventario:fim -->
