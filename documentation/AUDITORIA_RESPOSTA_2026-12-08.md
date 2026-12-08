# Resposta à auditoria técnica de 08/12/2026

Complementa `AUDITORIA_TECNICA_2026-12-08.md`, que não foi alterado. Trabalho feito na branch `audit/review-findings-and-safety-gate`, em commits pequenos. Nada foi integrado à `main`.

## Situação por achado

| Achado | Situação | Commit |
|---|---|---|
| REGRA-001 (trava no motor) | Mantida sem alteração de lógica. A suíte inicial falhava (22 falhas, 6 erros) porque os testes esperavam ocorrências de regras travadas; os testes passaram a usar conferência simulada em memória. Mensagem do motor ficou específica também para regra desligada. | `c4425e5`, `5ea7ed1` |
| REGRA-002 (carregador) | Feito. Ver `RULES_ENGINE.md`. As 20 regras `source_located` foram desligadas (`enabled: false`). | `5ea7ed1` |
| DOCX-001 (recursos avançados) | Feito. Fixtures com caixa de texto, equação, comentário, células mescladas, marcadores, cabeçalho de primeira página, quebra contínua, formatação controlada pendente (bloqueada com aviso), SmartArt, objeto OLE e imagem ancorada. | `3863ddb`, `6b1f400` |
| DOCX-002 (integridade) | Feito no escopo descrito: comparação estrutural estrita em XML canônico, mudanças restritas aos trechos autorizados, partes duplicadas, conferência do PDF original × cópia em modo fail-closed. Sem comparação pixel a pixel (ver limitações). | `3863ddb`, `c85848a` |
| UX-001 (página) | Não feito nesta branch, por ser funcionalidade nova. Implementação existente na branch pausada `wip/fase3-etapa2`, a revisar depois da estabilização e da conferência das regras. | — |
| BIBLIO-001 | Não iniciado (funcionalidade nova; ordem 6 da auditoria). | — |
| RULES-003 | Feito: `normative_force` em todas as regras, validação no carregador, alternativas válidas com escolha obrigatória (TIP-005). | `f97942c` |
| PROFILE-001 | Feito: aviso persistente de abrangência, aviso de regras não aplicadas, rótulos por ocorrência. | `b58fbf1` |
| TEST-001 | Feito: script com log/JUnit, CI no GitHub Actions, teste Playwright. | `92e29cd` |
| SECURITY-001 | Feito: duplicatas, limite por entrada e por XML, taxa de compressão a partir de 1 MB, barra invertida, LibreOffice sem rede quando possível. Depois: processo isolado com limites de tempo/CPU/memória, limites e fila do LibreOffice, limite de requisições na API. | `ba0d919`, `c85848a`, `414fb3b` |

## Consequência prática

Enquanto a conferência humana não for feita, o NORMALIZA com o perfil real **não aponta nenhuma não conformidade normativa** e não oferece correções; só a verificação técnica de seções aparece, com o aviso de que ausência de ocorrência não é conformidade. O próximo passo que desbloqueia o produto é a conferência de `documentation/VERIFICACAO_HUMANA.md`.
