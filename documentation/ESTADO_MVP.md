# NORMALIZA — versão candidata 0.2.0-rc1 (08/12/2026)

> **Atualização de 16/12/2026, sobrenome na citação:** Bianca trouxe a informação da professora e a conferência confirmou. As Diretrizes UFMG 3. ed. adotam a NBR 10520/2023 na seção 2, página impressa 7, página 8 do PDF, e nessa edição o sobrenome do autor vai com só a inicial maiúscula também entre parênteses. O app não verificava isso, só tinha CIT-001 e CIT-002, de fonte e recuo da citação longa. Nova regra CIT-003 ativa como Atenção, sem correção automática, sigla de instituição como exceção e lista de referências fora. Total: 27 regras cadastradas, 25 ativas, 2 desligadas.
> **Atualização de 15/12/2026, títulos e correções amarelas:** TIT-001 ativa só para título primário numerado da parte textual, como erro, título sem número fora. TIT-002 ativa como atenção no negrito secundário, explicando a divergência Figura 1 versus texto da seção 2.2, recuo como erro. Total: 23 normativas ativas e a técnica PAG-007, 24 ativas, 2 desligadas, EST-002 e TIT-004. Correções amarelas aplicadas: DTD varrido em todas as partes XML e de relações, nome seguro nos downloads, limpeza de retenção periódica de hora em hora na API, tempo limite nas ferramentas do PDF, ajustes mobile e de foco, documentação de publicação atualizada. Suíte completa com interface, 592 testes passando. Documento grande sintético diagnosticado em 0,12 segundo local. Sem merge e sem deploy. Leitura ainda não validada com trabalhos reais.

> **Atualização de 15 para 16/12/2026, noite do deploy gratuito preparado:** serviço único para o plano gratuito do Render preparado em `render.yaml` e `Dockerfile`, sem merge e sem deploy, interface estática servida pela API, senha de convidados só por ambiente com sessão de 2 h, disco efêmero e retenção de 6 h avisados na tela, tempo limite do PDF e degradação honesta só por ambiente. Simulação local de 512 MB: pico de 280,6 MB, diagnóstico do documento grande em 0,32 s e cópia com PDF em 6,57 s. Documento sintético difícil novo expôs e corrigiu três classificações: citação longa com recuo errado de 2 cm, título sem estilo formatado na mão e legenda livre sem "Figura N" caíam como corpo de texto. EST-002 e TIT-004 seguem desligadas, decisão em `documentation/DECISAO_EST002_TIT004.md`. Página do Canva publicada: https://pbodesign.my.canva.site/normaliza. Suíte completa com interface: 601 testes passando. Leitura ainda não validada com trabalhos reais.

> **Atualização de 15/12/2026, falhas corrigidas na branch `feat/pacote-minimo-regras-e-ux`:** evidência completa registrada pelo fluxo de conferência para TIP-006, TIP-007, NUM-001, NUM-002, REF-001, EST-001, SUM-001 e EST-002, arquivo `documentation/conferencia/evidencias_regras_restantes_2026-12-15.json`. Ativas agora: 21 normativas e a técnica PAG-007, total 22. REF-001 virou recomendada, porque a fonte diz recomenda-se, com ordem alfabética verificada e correção assistida. EST-002 tem evidência completa e segue desligada de propósito, porque aviso condicional ao curso não vira ocorrência em todo diagnóstico, a informação fica nos detalhes da versão. Desligadas: TIT-001 e TIT-002 pela divergência texto e modelos e pelo alcance pendente, decisão em `documentation/DECISAO_TITULOS_TIT001_TIT002.md`, EST-002 pela decisão acima e TIT-004 sem fonte localizada no PDF oficial e sem implementação. Trecho literal das Diretrizes saiu da API, da tela e do relatório, ficou só na evidência interna, com resumo parafraseado e referência a seção e página para o usuário. CORS local aceita localhost e 127.0.0.1 na porta 3000 por padrão, e a interface chama a API no mesmo host da página. Documento sintético difícil achou e corrigiu bug de região das referências sem Introdução com estilo. O texto abaixo descreve estados anteriores e fica como histórico, exceto onde esta nota corrige.



> **Atualização de 15/12/2026, branch `feat/pacote-minimo-regras-e-ux`:** evidência literal da seção 2.2 das Diretrizes UFMG, 3. ed., 2025, página impressa 8 e página 9 do PDF oficial, registrada para 16 regras. Ativas: 14 normativas, PAG-001 a 006, TIP-001 a 005, TIT-003, CIT-001 e CIT-002, mais a técnica PAG-007. TIT-001 e TIT-002 têm evidência registrada mas seguem desligadas pela divergência entre texto e modelo e pelo alcance pendente. Suíte completa: 578 testes passando. O texto abaixo descreve o estado do rc1 em 08/12/2026 e fica como histórico.


- **Branch:** `fix/inventario-e-coerencia-motor`, local, sem push, merge ou deploy. A `main` continua em `5de5d81`.
- **Marca:** tag local `v0.2.0-rc1`, não enviada.
- **Situação normativa:** a versão é candidata no plano técnico, mas **não está normativamente concluída**:
  - nenhuma regra normativa está ativa;
  - nenhuma tem trecho literal conferido;
  - a leitura não foi validada com trabalhos reais.

## Como foi verificada

| Comando | Resultado |
|---|---|
| `NORMALIZA_E2E=1 scripts/run_tests.sh` | **562 testes passaram**, 0 falhas, 0 pulados (log `reports/pytest_20261208T212259Z.log`, commit `4df881a`) |
| `npx tsc --noEmit`, `npx eslint src`, `npx next build` (frontend) | Sem erros; build de produção gerado |
| `python3 backend/cli.py diagnosticar` e `corrigir --todas-seguras` | Diagnóstico gerado (código 0); sem nada corrigível, termina com explicação (código 3) |
| `python3 scripts/validate_documents.py` (6 sintéticos) | Todos lidos, integridade e PDF aprovados (código 0) |

### Cenários cobertos, por área

| Área | Testes | O que garantem |
|---|---|---|
| Motor de regras | 355 | <ul><li>Contrato único carregador/motor, com sabotagens.</li><li>Inventário igual aos arquivos.</li><li>Regra sem verificação não executa.</li><li>Origem e correspondência ABNT só com evidência.</li><li>Páginas impressa e do PDF.</li><li>Critério técnico separado do normativo.</li><li>Declarado igual ao executado (sonda por regra).</li><li>Fluxo de conferência.</li></ul> |
| Formatação | 77 | Cada verificação contra documentos que violam e que cumprem; alternativas como escolha; grupo de fonte menor; leitura de layout; verificações técnicas novas |
| Integridade e API | 108 | <ul><li>Upload seguro e limites.</li><li>Fluxo completo pela API: perfil real e conferência simulada.</li><li>Preservação de objetos.</li><li>Registro e relatório iguais ao XML alterado.</li><li>Reversão e reprodutibilidade.</li><li>Linha de comando.</li></ul> |
| Renderização | 9 | PDF fiel: texto, imagens, OLE; fail-closed |
| Regressão | 9 | Correções não invadem outros elementos; diagnóstico determinístico; bateria de validação |
| Referências | 2 | Apresentação da lista de referências (REF-001) em documentos com e sem problemas |
| Interface (navegador) | 2 | <ul><li>Perfil real: ocorrência técnica, regras não aplicadas com motivo, relatório baixado.</li><li>Correção pela tela: escolha da fonte, margem, cópia gerada pela API real com conferência do PDF, download do DOCX.</li></ul> |

## Estado por componente

| Componente | Estado |
|---|---|
| Envio e proteções de upload | Concluído e testado |
| Leitura: títulos, regiões, tabelas, imagens, legendas, notas, cabeçalhos **e rodapés**, quebras de página e de seção, paisagem, sumário (campo e estilo), número de página (tamanho, formato) | Implementado, testado com sintéticos; **precisa de validação com trabalhos reais** |
| Elementos não avaliados (caixas de texto, tabelas internas, equações, SmartArt, gráficos, OLE, controles, notas de fim, alterações controladas) | Concluído e testado: declarados e preservados; não avaliados |
| Proteção do original | Concluído e testado |
| Motor de regras e trava de conferência | Concluído e testado |
| Diagnóstico com regras normativas | **Bloqueado por decisão normativa** (conferência pendente) |
| Revisão na interface | Concluído e testado |
| Correção autorizada | Implementada e testada com conferência simulada; no perfil real, **bloqueada por decisão normativa** |
| Exportação: DOCX, PDF de conferência, relatório do diagnóstico, relatório da revisão, histórico JSON | Concluído e testado |
| Bateria de validação com documentos reais | Implementada; **0 documentos reais testados** (nenhum fornecido) |
| Fluxo de conferência e aprovação (`scripts/conference.py`) | Concluído e testado; aguarda as evidências |
| Relatório em PDF ou DOCX; usuários, login e retenção automática; deploy | Não implementado (fora do escopo do MVP) |

## Estado das 26 regras

Nenhuma regra normativa está ativa. Nesta etapa não mudou nenhuma força normativa, status de validação ou ativação.

| Situação | Regras | Verificação no motor |
|---|---|---|
| Ativa, técnica (não normativa) | PAG-007 | sim |
| Conteúdo conferido; faltam trecho literal, páginas e (nas provisórias) classificação | PAG-001…006, TIP-001…007, TIT-001…003, CIT-001, CIT-002, NUM-002 (19) | sim; NUM-002 implementada nesta etapa |
| Fonte só localizada por leitura automatizada | NUM-001, EST-001, EST-002, REF-001 | sim |
| Origem não determinada | SUM-001 | só os critérios técnicos |
| Origem não determinada | TIT-004 | não |

Fichas para aprovação: `CONFERENCIA_REGRAS.md`. Registro completo: `VERIFICACAO_HUMANA.md`.

## Limitações conhecidas

1. **Sem regra normativa conferida**, o usuário real recebe só a verificação técnica (PAG-007) e a lista das regras não aplicadas, com o motivo. Não recebe nenhuma correção. Isso é intencional até a aprovação.
2. **Leitura não validada com trabalhos reais:**
   - títulos sem estilo de título não são reconhecidos;
   - citação longa só é reconhecida por estilo ou recuo de 3 cm ou mais;
   - legendas fora do padrão "Figura 1" ou "Tabela 1" escapam.

   Os riscos de cada regra estão nas fichas.
3. **O que não é avaliado:** a página em que a numeração começa a aparecer e o número de linhas de uma citação. Os dois dependem da renderização e geram aviso de conferência manual.
4. **Correções limitadas ao corpo do documento:**
   - NUM-002 (cabeçalho) e TIP-006 (notas) só diagnosticam;
   - parágrafos com formatação controlada pendente não são corrigidos.
5. **O PDF de conferência depende do LibreOffice instalado no servidor.** Sem ele, a cópia não é entregue (fail-closed).
6. **Arquivos ficam no servidor** até "Excluir do servidor". Não há login nem expiração automática.

## O que falta para a primeira versão utilizável

1. **Bianca:**
   - preencher `conferencia/evidencias_modelo.json` com trecho literal, página impressa, página do PDF e confirmação de classificação;
   - aplicar com `scripts/conference.py aplicar … --gravar`;
   - autorizar, regra por regra, a ativação.
2. **Bianca:** fornecer de 5 a 10 trabalhos reais anonimizados para a bateria (`VALIDACAO_DOCUMENTOS.md`), de preferência com gabarito, e avaliar os falsos positivos antes de ativar.
3. **Decisões em aberto:** alcance de TIT-001 sobre títulos sem indicativo numérico; divergência entre texto e modelos em TIT-001 e TIT-002; organização de EST-001; fonte de TIT-004 e SUM-001.
4. **Para mais de um usuário:** login ou link com expiração, retenção automática e implantação com LibreOffice. Depende da sua autorização.
