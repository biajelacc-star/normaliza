# Arquitetura — NORMALIZA v0.1

## Estado do repositório na inspeção inicial (08/12/2026)

Não havia repositório existente: o projeto foi criado do zero. Ambiente: Python 3.13, Node 22, python-docx 1.2, lxml 6.1, LibreOffice e poppler (`pdfinfo`, `pdftotext`) disponíveis. Nenhum código anterior foi substituído.

## Visão lógica

```text
Next.js (frontend/)  ──HTTP──>  FastAPI (backend/api/main.py)
                                   │
   security/upload_validation ─────┤  extensão, MIME, assinatura, ZIP bomb, macros, criptografia, caminhos
   document_processor/ooxml ───────┤  pacote ZIP em memória, parser XML endurecido, ordem do schema
   document_processor/styles ──────┤  formatação efetiva (direto → estilo → padrões do documento → tema)
   document_analyzer/structure ────┤  seções, parágrafos com papel e região, cabeçalhos, notas, inventário
   rules_engine/{loader,checks,engine} ┤ regras JSON + verificações determinísticas → ocorrências
   correction_engine/{fixes,apply,integrity} ┤ correções autorizadas sobre cópia do original + verificação
   export_engine/{render,report} ──┘  PDF via LibreOffice isolado, relatório Markdown
```

Pastas `ai_reviewer/`, `citation_engine/`, `reference_engine/` e `visual_analyzer/` existem como marcadores das Fases 4–5 e estão vazias de propósito.

## Decisões

| Decisão | Motivo |
|---|---|
| Ler e editar o OOXML diretamente com lxml, não reconstruir via python-docx | Só `word/document.xml` é reserializado; todas as outras partes são copiadas byte a byte, na ordem e com a compressão originais. python-docx é usado só como verificação de abertura e nos testes. |
| Cada revisão parte do original e aplica um conjunto de IDs autorizados | Reversibilidade por construção: desfazer = gerar nova revisão sem o ID. Não há estado acumulado que possa corromper. |
| Correções como formatação direta nos parágrafos afetados, não alteração de estilos | Mudar o estilo “Normal” afetaria legendas, tabelas e capa. Formatação direta atinge só o que a ocorrência lista. |
| Caixa alta de título via propriedade `w:caps` | Atende à regra visual sem reescrever o texto do estudante. |
| Identidade de parágrafo = posição na iteração de `w:p` do corpo | Estável porque o original nunca muda; o diagnóstico guarda o SHA-256 do original e a correção recusa diagnóstico de outro arquivo. |
| Armazenamento em disco (`storage/`) nesta etapa | O fluxo vertical não exige banco. PostgreSQL/Supabase entra quando houver usuários e projetos (Fase 6). |
| Sem IA nesta etapa | O primeiro fluxo é inteiramente determinístico; nenhum dado sai do servidor. |
| Trava de validação em duas camadas (auditoria REGRA-001/002) | Regra normativa só roda com conferência humana registrada; carregador e motor recusam o resto. |
| Integridade por comparação estrutural estrita (DOCX-002) | Fora das propriedades de formatação permitidas, o XML canônico da cópia precisa ser idêntico ao do original, e toda mudança precisa estar em trecho autorizado. |
| Conferência do PDF em modo fail-closed | Sem LibreOffice, sem ferramentas do poppler ou com divergência, a cópia não é entregue. |

## Riscos técnicos na preservação do DOCX

1. **Ordem de elementos no schema.** O Word recusa ou “repara” arquivos com filhos de `pPr`, `rPr` ou `sectPr` fora da sequência. Mitigação: `get_or_create()` insere sempre na posição do schema (listas `PPR_ORDER`, `RPR_ORDER`, `SECTPR_ORDER`).
2. **Precedência de fontes de tema.** `asciiTheme` sobrepõe `ascii` no mesmo `rFonts`. Mitigação: ao aplicar fonte, os atributos de tema do run são removidos.
3. **Herança incompleta.** O resolvedor cobre formatação direta, estilos de parágrafo e caractere, `docDefaults` e tema. Não cobre numeração (recuo de listas), estilos de tabela nem estilos condicionais. Mitigação: itens de lista ficam fora das regras de recuo/alinhamento; células de tabela ficam fora das regras de corpo.
4. **Caixas de texto e `mc:AlternateContent`.** Parágrafos dentro de `w:txbxContent` e `mc:Fallback` são inventariados mas nunca corrigidos.
5. **Alterações controladas.** Texto dentro de `w:ins`/`w:del` é avaliado como está; o sistema não aceita nem rejeita revisões. A verificação de integridade confere `w:delText` e contagens de `w:ins`/`w:del`.
6. **Paginação real.** Página inicial da numeração e linhas por citação só são confirmáveis após renderização; essas verificações são declaradas “não verificáveis” em vez de presumidas.
7. **Diferenças de renderização entre LibreOffice e Word.** O PDF é para conferência; quebras de página podem divergir do Word.
8. **Margens espelhadas (anverso/verso).** Não tratadas nesta versão; as Diretrizes UFMG (p. 8) não distinguem anverso e verso.

## Segurança

Upload limitado a 30 MB enviados, 300 MB descompactados no total, 100 MB por entrada e 60 MB por parte XML; taxa de compressão acima de 200× em entradas a partir de 1 MB é recusada. Recusa também `.doc`/`.docm`, arquivo criptografado (assinatura OLE), ZIP criptografado, caminhos com `..` ou barra invertida, nomes de parte repetidos (inclusive variando maiúsculas), DTD/entidades externas. Macros (`vbaProject.bin`) nunca são executadas. O original é gravado somente leitura. A API não registra conteúdo do documento em log. `DELETE /api/documents/{id}` apaga original, cópias e relatórios.

O LibreOffice roda com perfil próprio em diretório temporário apagado ao fim, com tempo limite e sem rede quando `unshare -n` está disponível (o resultado registra se o isolamento ocorreu).

### Limites de processamento (produção)

| Onde | Limite | Variável (padrão) |
|---|---|---|
| Análise e aplicação das correções | processo isolado (spawn) com tempo de relógio, CPU e memória; estouro encerra o processo e devolve `limit_timeout`, `limit_cpu` ou `limit_memory` | `NORMALIZA_PROCESS_TIMEOUT_S` (120), `NORMALIZA_PROCESS_CPU_S` (90), `NORMALIZA_PROCESS_MEMORY_MB` (2048), `NORMALIZA_SANDBOX` (1) |
| Vagas de processamento na API | no máximo N análises/correções ao mesmo tempo; fila cheia = 503 com `Retry-After` | `NORMALIZA_PROCESSING_CONCURRENCY` (4), `NORMALIZA_PROCESSING_QUEUE_WAIT_S` (30) |
| LibreOffice | CPU, memória e tamanho máximo de arquivo gravado; no máximo N renderizações simultâneas; ocupado = conferência inconclusiva = cópia não entregue | `NORMALIZA_RENDER_CPU_S` (120), `NORMALIZA_RENDER_MEMORY_MB` (4096), `NORMALIZA_RENDER_MAX_FILE_MB` (200), `NORMALIZA_RENDER_CONCURRENCY` (2), `NORMALIZA_RENDER_QUEUE_WAIT_S` (60) |
| Requisições por cliente | janela deslizante em memória nos POST de documento e revisão; excesso = 429 com `Retry-After` | `NORMALIZA_RATE_LIMIT` ("20/600"; "0" desliga), `NORMALIZA_TRUST_PROXY` |

Os limites usam `setrlimit` (Linux). O limite de requisições vale por processo do servidor; com várias instâncias, trocar por armazenamento compartilhado.

Pendente para produção: autenticação e permissões, criptografia em repouso, política de retenção automática, contêiner sem rede e com cotas também no nível do sistema (defesa em profundidade além do `setrlimit`), limite de requisições compartilhado entre instâncias.
