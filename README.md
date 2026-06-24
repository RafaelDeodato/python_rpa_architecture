# Python RPA Architecture

Template de arquitetura padrão para projetos de automação RPA em Python.

Baseado nos projetos **RE_CONT / Monthly Value Validation** e **GT / Gestão de Terceiros**, esta estrutura padroniza a organização, configuração, logging e orquestração de workflows de automação.

---

## Estrutura do Projeto

```
rpa_python_architecture/
├── main.py                                    # Ponto de entrada único
├── requirements.txt
├── .env.example                               # Template de variáveis de ambiente
├── core/                                      # Módulos compartilhados por todos os workflows
│   ├── __init__.py
│   ├── app_settings.py                        # Configurações centralizadas (env vars)
│   ├── logger.py                              # Logger dual-format (DEV/PRD)
│   └── http_client.py                         # Cliente HTTP reutilizável (base para APIs)
└── workflows/                                 # Um subdiretório por workflow
    └── example_workflow/
        ├── __init__.py
        ├── example_workflow.py                # Orquestrador: chama as tarefas em sequência
        └── tasks/                             # Funções atômicas de processamento
            ├── __init__.py
            ├── task_01_setup.py               # Cria estrutura de pastas
            ├── task_02_load_data.py           # Busca dados via API
            ├── task_03_process_data.py        # Aplica regras de negócio
            └── task_04_save_output.py         # Salva resultado em Excel
```

---

## Conceitos da Arquitetura

### 1. Ponto de Entrada — `main.py`

O `main.py` é o **único ponto de entrada** da aplicação. Sua responsabilidade é:

1. Carregar variáveis de ambiente via `load_dotenv()`
2. Criar instâncias únicas (singletons) de `LoggerFactory` e `AppSettings`
3. Determinar qual workflow executar (via argumento de linha de comando)
4. Instanciar o workflow com injeção de dependências
5. Medir e registrar o tempo total de execução

```python
WORKFLOWS = {
    "example_workflow": ExampleWorkflow,
    # Adicione novos workflows aqui
}
```

Para adicionar um novo workflow, **basta registrá-lo neste dicionário**.

---

### 2. Configuração — `core/app_settings.py`

A classe `AppSettings` centraliza o carregamento de todas as variáveis de ambiente. Nenhum outro módulo lê `os.getenv()` diretamente — tudo passa por esta classe.

**Cálculo automático do mês de referência:**

| Condição | Resultado |
|---|---|
| `_MES_REFERENCIA` preenchido | Usa o valor informado |
| Dia do mês >= 25 | Usa o mês atual |
| Dia do mês < 25 | Usa o mês anterior |

Isso garante que o robô sempre processe o mês correto sem configuração manual no dia-a-dia.

---

### 3. Logging — `core/logger.py`

O `LoggerFactory` escreve em dois destinos simultaneamente a cada execução:

| Destino | Formato | Local |
|---|---|---|
| Console | Colorido, legível | stdout |
| Arquivo | Texto simples, mesmo formato | `logs/YYYYMMDD_HHMMSS.txt` |

A pasta `logs/` é criada automaticamente na raiz do projeto e está no `.gitignore`.

**Uso com dados extras:**

```python
logger.info("Arquivo gerado", caminho="output/resultado.xlsx", registros=150)
# [2024-01-15 10:30:00] [INFO] Arquivo gerado | {'caminho': 'output/resultado.xlsx', 'registros': 150}
```

**Métodos disponíveis:** `info()`, `warning()`, `error()`, `exception()`

---

### 4. Cliente HTTP — `core/http_client.py`

O `HttpClient` é uma base reutilizável para consumir qualquer API REST. Ele encapsula:
- Sessão persistente (`requests.Session`)
- Autenticação via Bearer token (opcional)
- Métodos `get()` e `post()` com retorno JSON já deserializado

O exemplo do workflow usa a API pública [JSONPlaceholder](https://jsonplaceholder.typicode.com) — sem necessidade de cadastro ou chave.

Para integrar uma API específica do projeto, crie um cliente especializado em `core/` que herda ou compõe o `HttpClient`:

```python
# core/minha_api_client.py
from core.http_client import HttpClient

class MinhaApiClient:
    def __init__(self, base_url: str, api_key: str):
        self._client = HttpClient(base_url=base_url, api_key=api_key)

    def buscar_pedidos(self, mes: str) -> list[dict]:
        return self._client.get("/pedidos", params={"mes": mes})

    def criar_registro(self, payload: dict) -> dict:
        return self._client.post("/registros", payload=payload)
```

---

### 5. Workflows — `workflows/<nome>/<nome>_workflow.py`

Cada workflow é uma **classe orquestradora** com dois métodos:

- `__init__(self, logger, settings)` — recebe dependências por injeção
- `execute(self)` — chama as tarefas em sequência, passando resultados entre elas

O workflow **não contém lógica de negócio**. Ele apenas decide a ordem de execução e passa dados de uma tarefa para a próxima:

```python
def execute(self):
    pastas    = criar_estrutura_pastas(self.logger, self.settings)
    dados     = carregar_dados(self.logger, self.settings)
    resultado = processar_dados(self.logger, self.settings, dados)
    salvar_resultado(self.logger, self.settings, resultado, pastas)
```

**Padrão de saída antecipada:** se uma tarefa retornar vazio, o workflow loga um aviso e interrompe a execução — sem lançar exceções para o `main.py`.

---

### 6. Tarefas — `workflows/<nome>/tasks/task_NN_*.py`

Tarefas são **funções puras** com assinatura padronizada:

```python
def minha_tarefa(
    logger: LoggerFactory,
    settings: AppSettings,
    dados_anteriores: pd.DataFrame,  # parâmetros opcionais da tarefa anterior
) -> pd.DataFrame:                   # retorno tipado
    try:
        # lógica da tarefa
        return resultado
    except Exception as e:
        logger.exception(f"Erro: {e}")
        return pd.DataFrame()        # retorno vazio sinaliza falha ao workflow
```

**Convenções de nomenclatura:**
- Arquivos: `task_NN_descricao.py` (NN = número de ordem)
- Funções: verbos em português no infinitivo (`carregar_dados`, `processar_dados`)

**Fluxo de dados entre tarefas:**

```
task_01_setup        → dict        { "base": Path, "input": Path, "output": Path }
task_02_load_data    → DataFrame   (dados brutos vindos da API)
task_03_process_data → DataFrame   (dados com regras de negócio aplicadas)
task_04_save_output  → list[str]   (caminhos dos arquivos gerados)
```

---

### 7. Estrutura de Pastas de Execução

Os arquivos gerados durante a execução são organizados por data:

```
files/
└── 2024/
    └── 01/
        └── 15012024/
            ├── input/    ← arquivos de entrada baixados
            └── output/   ← arquivos gerados pelo workflow
```

---

## Configuração e Instalação

### 1. Copiar variáveis de ambiente

```bash
cp .env.example .env
```

Edite o `.env` com os valores do seu projeto.

### 2. Instalar dependências

```bash
pip install -r requirements.txt
```

### 3. Executar

```bash
python main.py example_workflow
```

O nome do workflow é passado como argumento. Para ver os workflows disponíveis:

```bash
python main.py --help
```

---

## Como Adicionar um Novo Workflow

### Passo 1 — Criar a estrutura de arquivos

```
workflows/
└── meu_novo_workflow/
    ├── __init__.py
    ├── meu_novo_workflow.py
    └── tasks/
        ├── __init__.py
        ├── task_01_carregar.py
        ├── task_02_processar.py
        └── task_03_exportar.py
```

### Passo 2 — Implementar o orquestrador

```python
# workflows/meu_novo_workflow/meu_novo_workflow.py
from core.logger import LoggerFactory
from core.app_settings import AppSettings
from .tasks.task_01_carregar import carregar
from .tasks.task_02_processar import processar
from .tasks.task_03_exportar import exportar


class MeuNovoWorkflow:
    def __init__(self, logger: LoggerFactory, settings: AppSettings):
        self.logger = logger
        self.settings = settings

    def execute(self):
        dados = carregar(self.logger, self.settings)
        if dados.empty:
            return

        resultado = processar(self.logger, self.settings, dados)
        exportar(self.logger, self.settings, resultado)
```

### Passo 3 — Registrar no `main.py`

```python
from workflows.meu_novo_workflow.meu_novo_workflow import MeuNovoWorkflow

WORKFLOWS = {
    "example_workflow": ExampleWorkflow,
    "meu_novo_workflow": MeuNovoWorkflow,   # ← adicione aqui
}
```

### Passo 4 — Executar

```bash
python main.py meu_novo_workflow
```

---

## Variáveis de Ambiente

O workflow é selecionado por argumento de linha de comando, não por variável de ambiente:

```bash
python main.py <nome-do-workflow>
```

| Variável | Descrição | Padrão |
|---|---|---|
| `_ENVIRONMENT` | `DEV` ou `PRD` | `DEV` |
| `_MES_REFERENCIA` | Mês de referência `YYYY-MM` (calculado automaticamente se vazio) | — |
| `_API_URL` | URL base da API externa | `https://jsonplaceholder.typicode.com` |
| `_API_KEY` | Bearer token da API (deixar vazio se não requer autenticação) | — |

---

## Tratamento de Erros

| Cenário | Comportamento |
|---|---|
| Erro em tarefa | Try-except local: loga o erro e retorna vazio |
| Retorno vazio de tarefa crítica | Workflow loga warning e interrompe (`return`) |
| Erro não tratado no workflow | Propagado ao `main.py`, logado como `exception` |
| Colisão de arquivo de saída | Salva com sufixo `_WARNING` no nome |

---

## Dependências

| Biblioteca | Versão | Uso |
|---|---|---|
| `pandas` | 3.0.0 | Processamento de dados |
| `python-dotenv` | 1.2.1 | Carregamento de variáveis de ambiente |
| `python-dateutil` | 2.9.0 | Cálculo de mês de referência |
| `openpyxl` | 3.1.5 | Geração e formatação de arquivos Excel |
| `requests` | 2.32.5 | Chamadas HTTP para APIs externas |

---

## Projetos que Usam Esta Arquitetura

- **RE_CONT / Monthly Value Validation** — Validação de valores mensais com integração Pipefy e BigQuery
- **GT / Gestão de Terceiros** — Auditoria RPA com Document AI, OCR (Tesseract), múltiplos workflows e multi-cliente
