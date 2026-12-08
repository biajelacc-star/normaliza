# Protocolo de validação com trabalhos reais

Os testes sintéticos não substituem esta validação. Nada aqui foi executado ainda: nenhum trabalho real foi fornecido até 08/12/2026.

## 1. Antes de receber um trabalho

- **Autorização escrita do autor:** e-mail ou mensagem guardada fora do repositório. Ela deve dizer:
  - que o arquivo será usado só para testar o NORMALIZA;
  - que não será publicado;
  - que será apagado ao fim da rodada.
- **Anonimização** (ver `VALIDACAO_DOCUMENTOS.md`): capa, folha de rosto, agradecimentos e propriedades do arquivo.
- **Guarda:** os arquivos ficam numa pasta local fora do repositório, por exemplo `~/validacao_normaliza/rodada-01/`, **nunca** versionada nem anexada a issues públicas.

## 2. Registro de cada documento

Uma linha por documento em `registro.csv`, na mesma pasta local. A planilha não contém texto do trabalho.

| Campo | Exemplo |
|---|---|
| codigo | R01-D03 |
| origem | Word 365 / LibreOffice 7 / Google Docs |
| autorizacao | sim, 2026-12-10 |
| anonimizado_por | Bianca |
| caracteristicas | 3 níveis de título, sumário automático, 2 tabelas, 1 seção paisagem |
| versao_normaliza | (copiada do topo do relatório da bateria: perfil e commit) |

## 3. Rodada

1. **Gabarito humano:** para cada `R01-D03.docx`, criar `R01-D03.esperado.json` com o que uma pessoa conferiu no documento (modelo em `VALIDACAO_DOCUMENTOS.md`).
2. **Bateria:** rodar `python3 scripts/validate_documents.py ~/validacao_normaliza/rodada-01 --saida ~/validacao_normaliza/rodada-01/relatorio.md --json`. O relatório já registra a versão: perfil e commit.
3. **Conferência das ocorrências:**
   - abrir cada documento no NORMALIZA, de preferência no servidor de teste;
   - marcar cada ocorrência em `conferencia.csv`: `codigo, finding_id, regra, veredito (correta | falso positivo), observação`;
   - anotar em `falsos_negativos.csv` os problemas que a pessoa vê e o sistema não apontou: `codigo, regra esperada, onde, observação`.
4. **Correção e exportação:**
   - gerar uma cópia corrigida com as correções que a pessoa autorizaria;
   - abrir o DOCX corrigido no Word e no LibreOffice;
   - comparar o PDF de conferência com o original;
   - registrar em `preservacao.csv` qualquer perda: imagem, tabela, nota, quebra, número de página, estilo.

## 4. Métricas por rodada

- **Leitura:** categorias do gabarito que conferem / total conferido (pelo relatório da bateria).
- **Precisão por regra:** ocorrências corretas / ocorrências apontadas.
- **Falsos negativos por regra:** problemas que a pessoa viu e o sistema não apontou.
- **Preservação:** documentos sem perda / documentos corrigidos.
- **Integridade:** correções recusadas pela conferência de integridade, com o motivo.

Uma regra **só é candidata a ativação** depois de duas condições:
1. a conferência documental (`CONFERENCIA_REGRAS.md`) estar concluída;
2. a precisão medida aqui ser aceita por Bianca.

## 5. De problema a correção

Cada falso positivo, falso negativo ou perda de preservação vira uma tarefa com:
- **código do documento:** nunca o arquivo;
- **regra e ocorrência:** a regra e o `finding_id` envolvidos;
- **descrição do padrão que causou o erro:** por exemplo, "legenda dentro de caixa de texto";
- **um documento sintético que reproduz o padrão,** criado em `tests/fixtures/` sem conteúdo do trabalho real, e um teste de regressão que falha antes da correção e passa depois;
- **a versão em que foi corrigido.**

O trabalho real nunca entra no repositório nem nos testes.

## 6. Fim da rodada

- Apagar os arquivos reais e os documentos enviados ao servidor de teste. O servidor também apaga sozinho, pela retenção.
- Guardar só os CSVs sem texto e o relatório da bateria.
- Registrar o resumo da rodada no fim deste arquivo: data, versão, número de documentos, métricas e tarefas abertas.

## Rodadas

Nenhuma ainda.
