# NORMALIZA

## Especificação de produto, arquitetura e perfil institucional UFMG --- TCC de graduação

**Documento de transferência para Claude Code**\
**Versão:** 1.0 --- 08/12/2026\
**Objetivo:** orientar a concepção e o desenvolvimento de uma plataforma
de revisão, normalização e correção técnica de documentos acadêmicos.

------------------------------------------------------------------------

# 1. Visão do produto

## 1.1. O que é o NORMALIZA

NORMALIZA é uma plataforma web de revisão técnica e normalização de
documentos acadêmicos. O usuário envia um trabalho que já escreveu e o
sistema:

1.  analisa a estrutura e a formatação;
2.  identifica inadequações normativas, institucionais e editoriais;
3.  explica cada ocorrência e apresenta sua fonte;
4.  sugere correções pontuais;
5.  aplica somente as alterações autorizadas;
6.  preserva o conteúdo, a autoria e a estrutura do documento;
7.  exporta uma versão editável e um relatório de revisão.

## 1.2. O que o NORMALIZA não é

O produto **não é um gerador de trabalhos acadêmicos** e não deve
funcionar como um redator automático.

É proibido: - criar capítulos, argumentos, introduções, conclusões ou
desenvolvimento; - escrever ou completar conteúdo acadêmico em nome do
estudante; - inventar autores, títulos, datas, editoras, DOI, ISBN, URLs
ou dados bibliográficos; - substituir parágrafos inteiros por textos
gerados sem autorização explícita; - alterar o sentido, a perspectiva ou
a argumentação do autor durante a revisão; - afirmar que um documento
está "aprovado" pela universidade ou pelo professor.

A IA deve atuar como revisora e assistente de diagnóstico, nunca como
autora do trabalho.

## 1.3. Princípio central

**O texto e as ideias pertencem ao estudante. O NORMALIZA corrige a
apresentação, verifica a conformidade e preserva a autoria.**

## 1.4. Proposta de valor

-   Normalização de documentos acadêmicos.
-   Regras rastreáveis por norma, instituição, curso e tipo de trabalho.
-   Revisão bibliográfica com conferência cruzada.
-   Correção controlada e reversível.
-   Preservação de elementos complexos do DOCX.
-   Explicação transparente de cada ocorrência.
-   Perfis adaptáveis a diferentes instituições e gêneros acadêmicos.

------------------------------------------------------------------------

# 2. Princípios inegociáveis

1.  **Preservação do original:** nunca sobrescrever o arquivo enviado.
2.  **Rastreabilidade:** cada correção deve possuir registro e
    justificativa.
3.  **Reversibilidade:** permitir aceitar, rejeitar e desfazer
    alterações.
4.  **Não invenção:** dados ausentes devem ser sinalizados, nunca
    fabricados.
5.  **Separação de fontes:** distinguir regra ABNT, diretriz
    institucional, exigência de curso e instrução do professor.
6.  **Regras determinísticas primeiro:** formatação objetiva não deve
    depender de interpretação livre de IA.
7.  **IA com limites:** usar IA para classificação, ambiguidades e
    revisão linguística pontual, não como autoridade normativa.
8.  **Transparência:** mostrar a fonte, edição, trecho aplicável e nível
    de confiança de cada regra.
9.  **Preservação estrutural:** não reconstruir o DOCX apenas a partir
    do texto extraído.
10. **Privacidade:** proteger documentos, permitir exclusão e informar
    quando dados forem processados por serviços externos.
11. **Não prometer aprovação:** o resultado é uma revisão técnica
    assistida, não uma garantia de aceitação acadêmica.
12. **Conflitos explícitos:** se regras divergirem, mostrar o conflito e
    solicitar decisão em vez de escolher silenciosamente.

------------------------------------------------------------------------

# 3. Perfil institucional inicial

## 3.1. Identificação

**ID:** `UFMG_TCC_GRADUACAO`\
**Nome:** UFMG --- TCC / Monografia de graduação\
**Instituição:** Universidade Federal de Minas Gerais\
**Nível:** Graduação\
**Tipo de documento:** TCC / monografia\
**Perfil de normalização:** ABNT + Diretrizes UFMG, 3ª edição, 2025\
**Curso específico:** Não informado\
**Orientações adicionais de professor:** Não\
**Idioma inicial:** Português (Brasil)\
**Formato prioritário:** DOCX\
**Modo de correção:** assistido e controlado

## 3.2. Limite de aplicação

As diretrizes gerais da UFMG devem ser tratadas como referência
institucional inicial, não como substitutas de todas as normas,
resoluções de colegiado, manuais de curso ou instruções de professores.

Como o curso e a unidade acadêmica não foram especificados, o perfil: -
aplica somente regras gerais que possuam fonte validada; - sinaliza
requisitos dependentes de curso; - não presume obrigatoriedade de ficha
catalográfica em todo TCC; - não cria exigências específicas sem
documentação; - permite adicionar posteriormente uma extensão de curso.

## 3.3. Camadas normativas

O sistema deve resolver o perfil combinando:

1.  **Normas nacionais ABNT:** regras técnicas gerais.
2.  **Instituição:** diretrizes da UFMG.
3.  **Unidade/curso:** regras específicas, quando documentadas.
4.  **Trabalho:** instruções específicas do professor ou orientador.

A precedência não deve ser implementada como uma hierarquia cega. O
motor precisa identificar o tipo de conflito, exibir as fontes e
solicitar confirmação quando não houver regra explícita de prevalência.

------------------------------------------------------------------------

# 4. Base normativa inicial

As normas abaixo constituem a lista inicial de referência do projeto.
Antes de ativar cada regra em produção, o sistema deve confirmar a
edição vigente, eventuais erratas, substituições e a correspondência com
a diretriz institucional.

  -----------------------------------------------------------------------
  Norma                   Tema                    Uso no produto
  ----------------------- ----------------------- -----------------------
  ABNT NBR 14724:2024     Apresentação de         Estrutura e
                          trabalhos acadêmicos    apresentação

  ABNT NBR 10520:2023     Citações em documentos  Citações

  ABNT NBR 6023:2025      Referências             Referências
                                                  bibliográficas

  ABNT NBR 6024:2012      Numeração progressiva   Títulos e seções
                          das seções              

  ABNT NBR 6027:2012      Sumário                 Sumário

  ABNT NBR 6028:2021      Resumo, resenha e       Resumos e resenhas
                          recensão                

  ABNT NBR 15287:2025     Projeto de pesquisa     Extensão futura para
                                                  projetos

  ABNT NBR 12225:2023     Lombada                 Quando aplicável
  -----------------------------------------------------------------------

**Importante:** não copiar integralmente normas ABNT protegidas nem
disponibilizar seu conteúdo integral sem licença. Armazenar regras
técnicas próprias, metadados, referências, trechos estritamente
necessários quando legalmente permitido e apontamentos para fontes
autorizadas. Confirmar licenças antes de incorporar documentos de
terceiros.

## 4.1. Fonte institucional principal

**Universidade Federal de Minas Gerais. Biblioteca Universitária.
*Diretrizes para normalização de trabalhos acadêmicos*. 3. ed. Belo
Horizonte: Biblioteca Universitária --- Sistema de Bibliotecas da UFMG,
2025.**

Autoria indicada no documento: Camila Mariana Aparecida da Silva, Izabel
Antonina de Araújo e Leonardo Borges Rodrigues Chagas.

O documento informa que estabelece padrões mínimos de normalização
bibliográfica para trabalhos acadêmicos e reconhece que unidades e áreas
podem ter orientações específicas.

A publicação informa autorização para reprodução parcial ou integral
mediante citação da fonte e proibição de uso com fins comerciais.
Portanto: - não reproduzir o manual dentro de um produto comercial; -
não copiar suas ilustrações, tabelas ou redação; - construir uma base
original de regras e descrições técnicas; - citar a fonte de cada
regra; - solicitar autorização quando a forma de uso exigir; - obter
orientação jurídica antes de comercializar conteúdo derivado.

## 4.2. Fontes institucionais a consultar

-   Biblioteca Universitária / Sistema de Bibliotecas da UFMG.
-   Repositório Institucional da UFMG.
-   Bibliotecas e unidades acadêmicas da UFMG, quando houver instruções
    específicas.
-   Catálogo oficial da ABNT para confirmação de edições vigentes.
-   Crossref e DataCite para metadados bibliográficos, conforme
    disponibilidade e termos de uso.
-   Sites oficiais de editoras, periódicos, universidades e órgãos
    públicos para validação de metadados.

Não presumir que uma página de terceiros é fonte normativa oficial.

------------------------------------------------------------------------

# 5. Módulos funcionais

## 5.1. Importação e identificação

Formatos: - MVP: DOCX. - Fase posterior: PDF, ODT e outros formatos,
após definição de estratégia de conversão e preservação.

Na importação: - validar extensão, MIME type e tamanho; - verificar se o
arquivo abre; - detectar documento protegido ou corrompido; - preservar
o original; - extrair estrutura OOXML; - identificar estilos, seções,
parágrafos, tabelas, imagens, notas, hyperlinks, cabeçalhos e rodapés; -
registrar metadados técnicos; - não enviar arquivos a serviços externos
sem informar o usuário.

A identificação automática do tipo de trabalho deve ser uma sugestão,
não uma decisão irreversível. O usuário confirma o perfil antes da
revisão.

## 5.2. Configuração de perfil

Campos: - instituição; - unidade acadêmica; - curso; - nível
acadêmico; - tipo de documento; - estilo de normalização; - idioma; -
instruções específicas; - edição do perfil; - data de vigência.

Tipos de documento iniciais: - TCC / monografia; - dissertação; -
tese; - projeto de pesquisa; - artigo científico; - relatório
acadêmico; - resenha crítica; - ensaio acadêmico; - trabalho de
disciplina.

Estilos: - ABNT + diretrizes institucionais; - ABNT geral; - APA; -
personalizado.

Não implementar APA ou outros estilos até que exista um conjunto de
regras validado para eles.

## 5.3. Diagnóstico

O diagnóstico deve verificar: - configuração da página; - margens; -
orientação; - tipografia; - parágrafos; - espaçamento; - títulos; -
numeração de seções; - paginação; - elementos pré-textuais; - elementos
textuais; - elementos pós-textuais; - sumário; - citações; -
referências; - tabelas; - figuras; - quadros; - legendas; - listas; -
notas de rodapé; - revisão linguística.

Cada ocorrência precisa de: - ID; - categoria; - gravidade; -
localização; - trecho ou objeto afetado; - valor encontrado; - valor
esperado, se houver; - explicação; - fonte normativa; - confiança; -
correção sugerida; - possibilidade de automação; - status.

## 5.4. Correção controlada

Ações: - aceitar correção individual; - rejeitar correção; - aceitar
correções selecionadas; - desfazer; - comparar antes e depois; -
visualizar alterações; - manter histórico.

Correções automáticas somente quando forem seguras e determinísticas.

Correções que possam alterar sentido, autoria, estrutura lógica ou
conteúdo bibliográfico devem exigir revisão humana.

## 5.5. Exportação

Entregáveis: - DOCX revisado e editável; - PDF renderizado para
conferência; - relatório de conformidade; - histórico de alterações; -
lista de pendências não resolvidas.

O PDF deve ser gerado a partir da versão revisada do documento,
preferencialmente com renderização em ambiente controlado. Conferir o
PDF final visualmente e por extração de texto antes de declarar a
exportação concluída.

------------------------------------------------------------------------

# 6. Categorias de regras do perfil UFMG

## 6.1. Categoria 01 --- Página e margens

Regras iniciais a validar contra a fonte institucional: - papel A4; -
margem superior de 3 cm; - margem esquerda de 3 cm; - margem inferior de
2 cm; - margem direita de 2 cm; - orientação retrato como padrão; -
orientação paisagem quando necessária a elementos específicos.

O sistema deve detectar configurações por seção. Não alterar páginas em
paisagem ou seções especiais sem entender a finalidade.

IDs sugeridos: - `UFMG-PAG-001` --- tamanho do papel; - `UFMG-PAG-002`
--- margem superior; - `UFMG-PAG-003` --- margem esquerda; -
`UFMG-PAG-004` --- margem inferior; - `UFMG-PAG-005` --- margem
direita; - `UFMG-PAG-006` --- orientação; - `UFMG-PAG-007` --- seções
com configuração distinta.

## 6.2. Categoria 02 --- Tipografia e parágrafos

Regras iniciais a validar: - Arial ou Times New Roman, conforme modelo
institucional; - tamanho 12 no texto principal; - entrelinha 1,5 no
texto principal; - alinhamento justificado quando aplicável; - recuo de
primeira linha conforme orientação institucional; - fonte menor em
elementos específicos; - espaçamento simples nos elementos que exigem
essa configuração.

Exceções devem ser modeladas separadamente: - notas de rodapé; -
citações longas; - legendas; - fontes de ilustrações; - referências; -
natureza do trabalho na folha de rosto; - paginação e outros elementos
específicos.

Não aplicar tamanho 12 e entrelinha 1,5 indiscriminadamente a todos os
parágrafos.

## 6.3. Categoria 03 --- Estrutura do documento

O sistema deve identificar elementos pré-textuais, textuais e
pós-textuais.

Estrutura de referência:

### Parte externa

-   capa;
-   lombada, quando aplicável.

### Elementos pré-textuais

-   folha de rosto;
-   ficha catalográfica, quando aplicável;
-   errata, opcional;
-   folha de aprovação;
-   dedicatória, opcional;
-   agradecimentos, opcionais;
-   epígrafe, opcional;
-   resumo em português;
-   resumo em língua estrangeira;
-   lista de ilustrações, quando necessária;
-   lista de tabelas, quando necessária;
-   lista de abreviaturas e siglas, quando necessária;
-   lista de símbolos, quando necessária;
-   sumário.

### Elementos textuais

-   introdução;
-   desenvolvimento;
-   conclusão ou considerações finais.

### Elementos pós-textuais

-   referências;
-   glossário, opcional;
-   apêndice, opcional;
-   anexo, opcional;
-   índice, opcional.

A obrigatoriedade e a aplicabilidade de elementos devem ser configuradas
por tipo de documento e fonte. Não marcar elementos opcionais como erro.

**Ficha catalográfica:** não presumir que seja obrigatória em todos os
TCCs de graduação. O perfil deve sinalizar a necessidade de consultar a
regra vigente do curso ou unidade.

## 6.4. Categoria 04 --- Paginação

Verificar: - contagem a partir da folha de rosto; - exibição da
numeração a partir da parte textual, conforme diretriz aplicável; -
algarismos arábicos; - posicionamento no canto superior direito, quando
previsto; - continuidade entre seções; - tratamento de páginas em
branco, paisagem e quebras de seção.

A implementação deve manipular cabeçalhos, rodapés, campos PAGE/NUMPAGES
e propriedades de seção no OOXML. Não inserir números como texto fixo.

## 6.5. Categoria 05 --- Títulos e seções

Referência inicial: NBR 6024.

Verificar: - numeração progressiva; - níveis hierárquicos; -
consistência visual entre títulos do mesmo nível; - títulos sem
numeração quando apropriado; - elementos não numerados; -
correspondência com o sumário; - uso correto de estilos do Word.

Exemplo ilustrativo:

``` text
1 INTRODUÇÃO

2 FUNDAMENTAÇÃO TEÓRICA

2.1 História do vestuário

2.1.1 Transformações sociais

3 METODOLOGIA

4 ANÁLISE DOS RESULTADOS

5 CONSIDERAÇÕES FINAIS
```

Não identificar hierarquia somente pelo tamanho da fonte. Priorizar
estilos semânticos do documento e analisar também a numeração e a
posição estrutural.

## 6.6. Categoria 06 --- Sumário

Referência inicial: NBR 6027.

Verificar: - correspondência entre títulos e entradas; - títulos
ausentes; - títulos duplicados; - numeração divergente; - hierarquia; -
páginas; - alinhamento e pontilhado; - atualização de campos
automáticos.

Preferir sumário automático e editável do Word. Não substituir por texto
estático, salvo escolha explícita do usuário.

## 6.7. Categoria 07 --- Citações

Referência inicial: NBR 10520:2023.

Reconhecer: - citações diretas curtas; - citações diretas longas; -
citações indiretas; - citação de citação (apud); - autoria individual; -
autoria múltipla; - autoria institucional; - sistema autor-data; -
sistema numérico.

Verificações: - consistência do sistema de chamada; - autor e ano; -
página ou localizador nas citações diretas quando aplicável; -
apresentação das citações longas; - aspas nas citações curtas; -
correspondência com referências; - consistência de grafia dos autores; -
uso de et al. de forma uniforme e conforme norma; - identificação de
apud e cautela quanto ao uso.

A regra de caixa alta deve refletir a NBR 10520:2023: nas chamadas entre
parênteses, os sobrenomes são apresentados em maiúsculas e minúsculas, e
não integralmente em caixa alta.

Não exigir página indiscriminadamente para toda citação indireta.
Implementar a condição normativa adequada.

## 6.8. Categoria 08 --- Referências

Referência inicial: NBR 6023:2025, cuja edição e vigência devem ser
confirmadas antes da implementação.

Criar modelos por tipo de fonte: - livro impresso; - livro digital; -
capítulo de livro; - artigo de periódico; - TCC; - monografia; -
dissertação; - tese; - site; - página institucional; - legislação; -
fotografia; - obra de arte; - filme; - documentário; - podcast; -
episódio de podcast; - vídeo; - entrevista publicada; - entrevista não
publicada; - evento; - anais; - trabalho apresentado em evento; -
conjunto de dados; - base de dados; - software; - publicação em rede
social, quando aplicável.

Verificar: - autoria; - título e subtítulo; - edição; - local; -
editora; - data; - título do periódico; - volume, número e páginas; -
DOI; - URL; - data de acesso quando aplicável; - consistência
tipográfica; - ordenação; - duplicatas; - correspondência com citações.

Não preencher campos ausentes por inferência. O sistema pode pesquisar
metadados em fontes confiáveis e apresentar candidatos para confirmação.

### Identificação bibliográfica assistida

Entradas possíveis: - DOI; - ISBN; - título; - URL; - autor e ano.

Fontes possíveis: - Crossref; - DataCite; - catálogos de bibliotecas; -
repositórios institucionais; - sites oficiais de editoras e periódicos.

Toda informação recuperada deve apresentar origem, data da consulta e
grau de correspondência. Não substituir automaticamente a referência sem
confirmação.

## 6.9. Categoria 09 --- Elementos visuais

Reconhecer: - fotografias; - ilustrações; - desenhos; - gráficos; -
quadros; - tabelas; - mapas; - diagramas; - fichas técnicas; - imagens
de pesquisa.

Verificar: - identificação; - numeração; - título ou legenda; - fonte; -
menção no corpo do texto; - correspondência com listas; - posição; -
consistência; - legibilidade; - preservação das proporções.

Distinguir tabela de quadro. Não inventar autoria ou origem de imagens.

## 6.10. Categoria 10 --- Revisão linguística

Usar IA auxiliar para sinalizar: - ortografia; - acentuação; -
concordância verbal; - concordância nominal; - regência; - pontuação; -
repetição; - ambiguidade; - coesão; - inconsistência terminológica; -
informalidade incompatível com o contexto.

O sistema deve: - mostrar o trecho original; - explicar o problema; -
sugerir a menor correção possível; - apresentar a versão sugerida; -
permitir aceitar ou rejeitar; - não reescrever parágrafos inteiros; -
não alterar argumentos; - não criar conteúdo novo.

Quando houver dúvida interpretativa, classificar como sugestão, não como
erro confirmado.

------------------------------------------------------------------------

# 7. Extensão opcional para Design de Moda

Criar a extensão `UFMG_EBA_DESIGN_MODA`, mas mantê-la desativada até que
suas regras específicas sejam validadas por fontes do curso ou
instruções fornecidas pelo usuário.

Funcionalidades especializadas: - conferência de desenhos técnicos; -
identificação de imagens de pesquisa; - legendas e fontes; - listas de
ilustrações; - tabelas de materiais; - quadros de aviamentos; - fichas
técnicas; - amostras têxteis; - moodboards e painéis visuais; -
preservação de imagens e proporções; - alerta de baixa resolução para
impressão.

Essas funcionalidades são verificações auxiliares de documentos visuais,
não regras normativas obrigatórias por si mesmas.

------------------------------------------------------------------------

# 8. Níveis de ocorrência

Utilizar quatro níveis:

  -----------------------------------------------------------------------
  Nível                   Significado             Exemplo
  ----------------------- ----------------------- -----------------------
  Crítico                 Falha técnica que       DOCX corrompido
                          impede processamento ou 
                          compromete o arquivo    

  Erro                    Não conformidade        Margem diferente do
                          objetiva e comprovada   perfil

  Atenção                 Situação condicional ou Elemento possivelmente
                          que requer confirmação  exigido pelo curso

  Sugestão                Melhoria editorial      Repetição de palavras
                          facultativa             
  -----------------------------------------------------------------------

Não classificar como erro uma regra cuja aplicabilidade não esteja
confirmada.

## 8.1. Exemplo de ocorrência

``` json
{
  "id": "finding_0001",
  "rule_id": "UFMG-PAG-002",
  "severity": "error",
  "location": {
    "page": 8,
    "section": "2",
    "paragraph": 14
  },
  "detected_value": "2.5cm",
  "expected_value": "3cm",
  "explanation": "A margem superior difere do valor configurado no perfil.",
  "suggested_action": "Alterar a margem superior da seção afetada.",
  "automation": "safe",
  "status": "pending"
}
```

Os dados são ilustrativos. O mecanismo deve armazenar localização e
valores efetivamente extraídos do arquivo.

------------------------------------------------------------------------

# 9. Modelo de dados do motor de regras

Cada regra deve possuir: - identificador único; - título; - descrição
original; - categoria; - instituição; - perfil aplicável; - tipos de
documento; - norma; - edição; - fonte; - localização da fonte; - valor
ou condição esperada; - severidade; - condições de aplicação; -
exceções; - tipo de automação; - confiança; - vigência; - data da última
verificação; - status de validação; - testes associados.

Exemplo ilustrativo:

``` json
{
  "id": "UFMG-PAG-002",
  "profile_id": "UFMG_TCC_GRADUACAO",
  "category": "page_formatting",
  "title": "Margem superior",
  "description": "Verificar a margem superior da página.",
  "expected_value": {
    "value": 3,
    "unit": "cm"
  },
  "severity": "error",
  "automation": "safe",
  "conditions": {
    "document_types": ["monograph", "tcc"]
  },
  "source": {
    "institution": "UFMG",
    "document": "Diretrizes para normalização de trabalhos acadêmicos",
    "edition": "3",
    "year": 2025,
    "norm": "ABNT NBR 14724:2024",
    "location": null
  },
  "validation": {
    "status": "pending_source_verification",
    "last_verified_at": null,
    "tests": []
  },
  "enabled": false
}
```

**Regra importante:** regras sem fonte verificada devem permanecer
desativadas ou ser exibidas como hipóteses de validação. Não marcar como
validadas apenas porque foram cadastradas.

------------------------------------------------------------------------

# 10. Arquitetura técnica recomendada

## 10.1. Stack inicial

  Camada               Tecnologia                    Responsabilidade
  -------------------- ----------------------------- ---------------------------
  Frontend             Next.js                       Aplicação web
  Linguagem frontend   TypeScript                    Tipagem e lógica
  Interface            Tailwind CSS                  Componentes visuais
  Backend              Python + FastAPI              API e processamento
  DOCX                 python-docx + lxml            Manipulação documental
  OOXML                XML e ZIP                     Preservação de estrutura
  Banco                PostgreSQL / Supabase         Usuários, perfis e regras
  PDF viewer           PDF.js                        Pré-visualização
  Renderização         LibreOffice isolado           DOCX para PDF
  Testes               pytest + testes de frontend   Qualidade e regressão

## 10.2. Arquitetura lógica

``` text
FRONTEND — NEXT.JS
    |
    v
API — FASTAPI
    |
    +--> Upload e validação
    |
    +--> Leitor DOCX / OOXML
    |
    +--> Identificador de estrutura
    |
    +--> Motor de regras determinísticas
    |
    +--> Motor de citações
    |
    +--> Motor de referências
    |
    +--> Revisor linguístico com IA
    |
    +--> Motor de correções
    |
    +--> Renderizador / exportador
    |
    v
DOCX REVISADO + PDF + RELATÓRIO
```

## 10.3. Processamento documental

O DOCX é um pacote ZIP contendo arquivos XML e outros recursos. Não
extrair apenas o texto e reconstruir um documento novo.

Preservar: - parágrafos e estilos; - runs e formatação; - imagens e
relações; - tabelas; - notas de rodapé e notas finais; - hyperlinks; -
cabeçalhos e rodapés; - campos; - numeração; - quebras de página; -
quebras de seção; - orientação; - comentários, quando possível; -
objetos incorporados, quando possível.

`python-docx` é útil para operações comuns, mas pode não cobrir todos os
recursos do Word. Utilizar `lxml` e manipulação OOXML quando necessário,
com testes específicos. Se uma estrutura não puder ser preservada com
segurança, não modificar aquele elemento e avisar o usuário.

## 10.4. Segurança

-   limitar tamanho de upload;
-   validar MIME e extensão;
-   verificar arquivos ZIP e XML malformados;
-   proteger contra ZIP bombs;
-   processar documentos em ambiente isolado;
-   não executar macros;
-   não carregar conteúdo externo automaticamente;
-   evitar logs com conteúdo sensível;
-   criptografar tráfego e armazenamento;
-   definir política de retenção;
-   permitir exclusão dos arquivos;
-   controlar permissões;
-   informar processamento externo por IA;
-   não usar trabalhos privados para treinamento sem consentimento
    explícito.

------------------------------------------------------------------------

# 11. Interface e experiência do usuário

## 11.1. Direção visual

Interface acadêmica, sofisticada, minimalista e funcional. Evitar
aparência de gerador genérico de IA.

Priorizar: - hierarquia tipográfica clara; - fundo neutro; -
contraste; - navegação objetiva; - indicadores discretos; - boa leitura
em notebook, tablet e celular; - acessibilidade.

## 11.2. Painel de projetos

Mostrar: - documentos recentes; - instituição e perfil; - status da
revisão; - data da última análise; - histórico; - pendências.

## 11.3. Tela de revisão

Três áreas principais:

**Esquerda:** navegação pela estrutura do documento.

**Centro:** visualização das páginas.

**Direita:** diagnóstico e correções.

Cada ocorrência deve permitir navegar até a página e o elemento afetado.

Filtros: - categoria; - gravidade; - status; - página; - correção
automática disponível.

## 11.4. Relatório

O relatório deve apresentar: - total de verificações; - conformidades; -
erros; - atenções; - sugestões; - itens não verificáveis; - regras não
aplicáveis; - fontes; - correções realizadas; - pendências.

Não apresentar uma nota percentual como se fosse certificação acadêmica.
Se houver indicador de progresso, explicar exatamente o denominador e as
verificações excluídas.

------------------------------------------------------------------------

# 12. Fluxo completo do usuário

1.  Criar projeto.
2.  Selecionar instituição e tipo de trabalho.
3.  Confirmar perfil UFMG --- TCC de graduação.
4.  Enviar DOCX.
5.  O sistema valida e preserva o original.
6.  O motor identifica a estrutura.
7.  O motor executa verificações determinísticas.
8.  A IA auxilia somente nas análises linguísticas e ambíguas.
9.  O sistema gera relatório.
10. O usuário revisa ocorrências.
11. O usuário aceita ou rejeita correções.
12. O motor cria uma cópia revisada.
13. O sistema renderiza e valida o resultado.
14. O usuário exporta DOCX, PDF e relatório.

------------------------------------------------------------------------

# 13. Plano de desenvolvimento

## Fase 1 --- Fundação

-   inspecionar o repositório;
-   documentar arquitetura;
-   criar modelo de dados;
-   criar banco de regras;
-   implementar perfil UFMG;
-   definir estratégia de preservação;
-   preparar testes.

## Fase 2 --- Motor documental

-   upload DOCX;
-   validação;
-   leitura OOXML;
-   identificação de seções;
-   extração de estilos;
-   detecção de parágrafos e tabelas;
-   inventário de imagens;
-   relatório estrutural.

## Fase 3 --- Motor de normalização

-   página e margens;
-   tipografia;
-   espaçamento;
-   parágrafos;
-   títulos;
-   numeração;
-   paginação;
-   sumário.

## Fase 4 --- Citações e referências

-   reconhecimento de citações;
-   reconhecimento de referências;
-   verificação cruzada;
-   identificação de metadados;
-   modelos por tipo de fonte;
-   relatório de inconsistências.

## Fase 5 --- IA auxiliar

-   revisão linguística;
-   detecção de ambiguidades;
-   classificação de referências;
-   sugestões pontuais;
-   explicações contextualizadas.

## Fase 6 --- Interface e exportação

-   painel;
-   visualização;
-   comparação;
-   aceite/rejeição;
-   histórico;
-   DOCX revisado;
-   PDF;
-   relatório.

## Fase 7 --- Expansão

-   projetos de pesquisa;
-   artigos;
-   resenhas;
-   relatórios;
-   extensões de cursos;
-   outras instituições;
-   APA e outros estilos, somente após validação.

------------------------------------------------------------------------

# 14. Plano de testes e critérios de aceite

Criar documentos de teste com: - imagens; - tabelas; - quadros; - notas
de rodapé; - hyperlinks; - orientação paisagem; - quebras de seção; -
cabeçalhos diferentes; - paginação; - sumário automático; - citações
longas; - referências incompletas; - anexos; - estilos personalizados.

Critérios obrigatórios:

1.  O original permanece intacto.
2.  A versão corrigida abre corretamente no Word ou compatível.
3.  Correções exclusivamente de formatação não alteram o texto.
4.  Imagens e relações são preservadas.
5.  Tabelas não perdem estrutura.
6.  Notas e hyperlinks permanecem.
7.  Quebras de seção não são eliminadas indevidamente.
8.  Paginação é validada após renderização.
9.  O PDF corresponde à versão revisada.
10. Toda correção possui histórico.
11. Toda regra aplicada possui fonte.
12. Regras não verificadas não são apresentadas como certezas.

Criar testes de regressão para garantir que uma correção em uma seção
não danifique outra.

------------------------------------------------------------------------

# 15. Estrutura de pastas sugerida

``` text
normaliza/
│
├── frontend/
│
├── backend/
│   ├── api/
│   ├── document_processor/
│   ├── document_analyzer/
│   ├── correction_engine/
│   ├── citation_engine/
│   ├── reference_engine/
│   ├── visual_analyzer/
│   ├── ai_reviewer/
│   ├── export_engine/
│   └── security/
│
├── rules/
│   ├── abnt/
│   │   ├── nbr_14724/
│   │   ├── nbr_10520/
│   │   ├── nbr_6023/
│   │   ├── nbr_6024/
│   │   ├── nbr_6027/
│   │   └── nbr_6028/
│   │
│   └── institutions/
│       └── ufmg/
│           └── tcc_graduacao/
│
├── profiles/
│   └── ufmg_tcc_graduacao.json
│
├── tests/
│   ├── formatting/
│   ├── citations/
│   ├── references/
│   ├── document_integrity/
│   ├── rendering/
│   └── regression/
│
└── documentation/
    ├── PRODUCT_SPEC.md
    ├── ARCHITECTURE.md
    ├── RULES_ENGINE.md
    ├── DOCUMENT_PROCESSING.md
    ├── TEST_PLAN.md
    └── ROADMAP.md
```

------------------------------------------------------------------------

# 16. Prompt de execução para Claude Code

Atue como arquiteto de software e engenheiro full-stack sênior,
especializado em processamento documental, automação, OOXML, sistemas de
regras e aplicações acadêmicas.

Você está desenvolvendo o NORMALIZA, uma plataforma de revisão técnica e
normalização acadêmica. A especificação completa está neste documento.

## Sua primeira tarefa

Antes de implementar: 1. Inspecione o ambiente e o repositório
existente. 2. Identifique tecnologias já utilizadas. 3. Não apague nem
substitua código existente sem necessidade. 4. Analise a viabilidade da
arquitetura. 5. Aponte riscos técnicos, especialmente na preservação de
DOCX. 6. Crie ou atualize a documentação do projeto. 7. Defina o modelo
de dados do motor de regras. 8. Proponha a sequência de implementação.

## Primeira entrega funcional

Implemente somente o primeiro fluxo vertical:

**Upload DOCX → validação → leitura estrutural → diagnóstico de
formatação → relatório → correções seguras autorizadas → exportação de
novo DOCX.**

Requisitos: - manter o original intacto; - preservar estrutura; -
implementar regras por módulos; - não inserir regras sem fonte; - não
inventar conteúdo; - registrar alterações; - testar a integridade; -
exibir erros de processamento com clareza.

## Forma de trabalho

Não tente desenvolver todas as normas simultaneamente.

Trabalhe por etapas pequenas, com testes e documentação. Antes de
avançar para um módulo, demonstre que o anterior funciona.

Não declare uma funcionalidade concluída sem executar os testes
correspondentes.

Se uma regra normativa não estiver validada, registre-a como pendente e
não a aplique automaticamente.

Se uma operação puder danificar o documento, não a execute
silenciosamente: interrompa aquela correção e informe a limitação.

**Resultado esperado da primeira etapa:** uma aplicação funcional capaz
de receber um DOCX, diagnosticar regras objetivas de formatação do
perfil UFMG, mostrar os problemas e gerar uma cópia corrigida sem
destruir o conteúdo original.

------------------------------------------------------------------------

# 17. Decisões estratégicas finais

1.  Começar com DOCX, não com editor próprio no navegador.
2.  Começar com UFMG --- TCC de graduação, não com todas as
    universidades.
3.  Construir o motor de regras antes de expandir a IA.
4.  Tratar referências bibliográficas como um módulo especializado.
5.  Preservar o documento original como requisito central.
6.  Separar regras obrigatórias, condicionais e sugestões.
7.  Criar perfis institucionais versionados.
8.  Não usar IA para decidir sozinha questões normativas.
9.  Não reproduzir conteúdo protegido de manuais em produto comercial
    sem autorização.
10. Expandir somente depois de validar precisão e integridade.

**Definição de sucesso:** o NORMALIZA deve ser reconhecido pela
confiabilidade das correções, pela transparência das fontes e pela
capacidade de preservar a autoria e a estrutura dos documentos
acadêmicos --- não pela quantidade de texto que consegue gerar.
