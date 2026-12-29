# RPA Contratos

Automação em Python para consultar contratos no Contraktor, extrair dados de PDFs e preencher um modelo do Excel. O operador escolhe o tamanho do lote e acompanha o progresso pela interface gráfica ou pelo terminal.

**[Demonstração local](#demonstração-local) · [Configuração](#configuração) · [Execução](#execução) · [Estrutura do código](#estrutura-do-código)**

## Do contrato à planilha

O robô substitui a sequência manual de buscar cada contrato, abrir o PDF e transcrever os campos para o Excel. Ao final, gera uma planilha com os dados extraídos e outra com o resultado de cada consulta.

| Etapa | Como funciona |
| --- | --- |
| Seleção | O pandas lê a planilha de entrada e filtra os contratos vigentes ainda pendentes. |
| Consulta | O Selenium abre o Chrome em segundo plano, pesquisa pelo número do contrato e solicita o PDF. |
| Extração | O PyPDF2 lê o texto. Expressões regulares localizam campos como nome, telefone e endereço. |
| Transformação | O robô abrevia nomes, converte estados em siglas e separa o DDD do telefone. |
| Exportação | O openpyxl preenche uma cópia do modelo. A planilha de resultados registra o status por contrato. |

A interface em Tkinter executa o processamento em uma thread separada e exibe mensagens, progresso e estimativa de tempo restante.

## Instalação

Use Python 3.10 ou superior com Tkinter. Para consultar a plataforma, instale também o Google Chrome. No CachyOS, abra o terminal na pasta que contém `main.py` e execute os comandos abaixo. Eles funcionam tanto no Fish quanto no Bash.

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py --help
```

## Demonstração local

Experimente a seleção de contratos sem conta, navegador ou dados reais. O exemplo cria uma planilha temporária com três registros fictícios e usa o filtro do próprio projeto. Ao terminar, remove a planilha temporária.

```bash
.venv/bin/python -c '
from pathlib import Path
from tempfile import TemporaryDirectory
import pandas as pd
from config import CONFIG
from models.excel_processor import ExcelProcessor

with TemporaryDirectory() as pasta:
    entrada = Path(pasta) / "exemplo.xlsx"
    dados = pd.DataFrame([
        ["DEMO-01", "Vigente", "NÃO", "NÃO"],
        ["DEMO-02", "Encerrado", "NÃO", "NÃO"],
        ["DEMO-03", "Vigente", "NÃO", "SIM"],
    ], columns=["Numeração", "STATUS", "CADASTRADO PLUXXE?", "Processado RPA"])
    dados.to_excel(entrada, sheet_name="CONSOLIDADO", startrow=1, index=False)
    CONFIG["EXCEL_ESTEIRA"] = str(entrada)
    fila = ExcelProcessor.ler_contratos_pendentes()
    assert fila == ["DEMO-01"], fila
    print("Fila selecionada:", fila)
'
```

**Resultado esperado** — apenas `DEMO-01` entra na fila. O segundo contrato está encerrado e o terceiro já foi processado. A demonstração termina antes do login.

## Configuração

Para executar o fluxo completo, copie o modelo de configuração. O comando preserva um arquivo local já existente.

```bash
cp -n .env.example .env
```

Edite o `.env` na raiz do projeto. Variáveis definidas no sistema têm prioridade. Para um executável empacotado, mantenha o arquivo ao lado do executável.

| Variável | Preenchimento |
| --- | --- |
| `CONTRAKTOR_EMAIL`, `CONTRAKTOR_PASSWORD` | Credenciais de uma conta autorizada. |
| `CODIGO_CLIENTE` | Identificador numérico usado na planilha e no nome da exportação. |
| `CODIGO_VENDEDOR`, `TIPO_PEDIDO`, `PRODUTO` | Parâmetros obrigatórios do processo. |
| `RPA_BASE_DIR` | Pasta base dos dados. O padrão é `./dados`, relativo à pasta do projeto. |
| `LOGO_PATH` | Imagem opcional para a exportação. Deixe em branco para omitir. |

### Planilhas e pastas

Os caminhos abaixo são relativos a `RPA_BASE_DIR`. Cada variável também aceita um caminho absoluto. A aplicação cria as pastas de saída. Forneça as duas primeiras planilhas antes de iniciar.

| Variável | Caminho padrão | Uso |
| --- | --- | --- |
| `EXCEL_ESTEIRA` | `entrada/contratos.xlsx` | Origem da fila de contratos |
| `EXCEL_PLUXXE` | `modelos/modelo.xlsx` | Modelo para preenchimento |
| `DOWNLOAD_FOLDER` | `downloads/` | Pasta exclusiva para PDFs temporários |
| `EXCEL_CONTRATOS` | `saida/resultados.xlsx` | Resultados por contrato na aba `#RPA` |
| `PLUXXE_FOLDER` | `saida/planilhas/` | Exportações por cliente e data |
| `COMPILADO_FOLDER` | `saida/compilados/` | Destino da rotina separada de compilação |

**Entrada.** A aba `CONSOLIDADO` deve conter os quatro cabeçalhos da demonstração na **linha 2**. O filtro exige `STATUS` igual a `Vigente` e os dois indicadores iguais a `NÃO`. Preserve a grafia e a acentuação.

**Modelo.** Crie a aba `Dados dos Beneficiários`. A busca pela primeira linha livre começa em **A7**. Os valores são gravados na ordem definida em [preparar_dados_para_planilha](models/pdf_processor.py). Confira se as colunas do modelo seguem essa ordem.

## Execução

Para abrir a interface gráfica, execute o comando abaixo e escolha o limite de contratos na janela.

```bash
.venv/bin/python main.py
```

Para processar **um contrato real** pelo terminal, use uma conta autorizada e execute o comando abaixo. Remover `--limit 1` permite processar toda a fila.

```bash
.venv/bin/python main.py --nogui --limit 1
```

> Na versão atual, `--nogui --test` encerra antes do login, apesar da descrição em `--help`. Para testar a seleção sem acessar a plataforma, use a demonstração local.

### Conferência dos resultados

- Confira a quantidade de linhas e os campos preenchidos em `exportacao_<cliente>_<DDMMAA>.xlsx`. Exportações adicionais no mesmo dia recebem um sufixo numérico.
- Compare a exportação com a planilha de resultados. O status de sucesso sozinho não confirma que a linha foi gravada.
- A planilha de resultados é separada da entrada. Atualize os indicadores da fila antes de repetir o lote para evitar reprocessamento.

## Limites e cuidados

- A extração depende de PDFs com texto selecionável e campos compatíveis. A versão atual não inclui OCR para documentos digitalizados.
- Use uma pasta de downloads exclusiva. O robô procura PDFs recém-chegados e pode excluir o arquivo após a leitura.
- Execute uma instância por pasta base. O processamento usa o arquivo compartilhado `temporarios/trabalho.xlsx`.
- Mantenha credenciais, documentos e registros de execução fora do Git. Publique apenas o modelo `.env.example` e use dados fictícios em demonstrações.

## Estrutura do código

| Componente | Responsabilidade |
| --- | --- |
| [main.py](main.py) | Entrada pela interface ou pela linha de comando |
| [config/](config/) | Configurações, validação de caminhos e seletores do navegador |
| [controllers/contraktor_bot.py](controllers/contraktor_bot.py) | Login, processamento do lote e acompanhamento dos contratos |
| [models/](models/) | Leitura de PDFs, transformação dos campos e manipulação de planilhas |
| [views/contraktor_ui.py](views/contraktor_ui.py) | Interface gráfica e atualização do progresso |
| [utils/](utils/) | Funções auxiliares de navegação e tratamento de dados |
