# API do Sistema de Geração de CRUD

## Visão Geral

O sistema de geração de CRUD com agentes de IA pode ser usado tanto via linha de comando quanto programaticamente. Este documento descreve as interfaces disponíveis.

## Uso via Linha de Comando

### Comandos Disponíveis

#### 1. Modo Interativo
```bash
python main.py --interactive
```
Inicia o modo interativo onde você pode configurar e gerar CRUDs através de prompts.

#### 2. Listar Tabelas
```bash
python main.py --list-tables \
  --host localhost \
  --port 5432 \
  --database crud_generator \
  --username postgres \
  --password sua_senha
```

#### 3. Preview de Tabela
```bash
python main.py --preview usuarios \
  --host localhost \
  --port 5432 \
  --database crud_generator \
  --username postgres \
  --password sua_senha
```

#### 4. Gerar CRUD
```bash
python main.py --table usuarios \
  --host localhost \
  --port 5432 \
  --database crud_generator \
  --username postgres \
  --password sua_senha \
  --pagination \
  --filtering \
  --sorting \
  --search \
  --api-version v1
```

### Parâmetros de Conexão

| Parâmetro | Descrição | Padrão | Obrigatório |
|-----------|-----------|--------|-------------|
| `--host` | Host do banco de dados | localhost | Sim |
| `--port` | Porta do banco de dados | 5432 | Não |
| `--database` | Nome do banco de dados | - | Sim |
| `--username` | Usuário do banco | - | Sim |
| `--password` | Senha do banco | - | Sim |
| `--schema` | Schema do banco | public | Não |

### Parâmetros de Geração

| Parâmetro | Descrição | Padrão |
|-----------|-----------|--------|
| `--table` | Nome da tabela para gerar CRUD | - |
| `--api-version` | Versão da API | v1 |
| `--pagination` | Habilitar paginação | False |
| `--filtering` | Habilitar filtros | False |
| `--sorting` | Habilitar ordenação | False |
| `--search` | Habilitar busca | False |

## Uso Programático

### 1. DatabaseAnalyzerAgent

```python
from database_analyzer.database_analyzer_agent import DatabaseAnalyzerAgent
from shared.models import DatabaseConnection

# Configurar conexão
connection = DatabaseConnection(
    host="localhost",
    port=5432,
    database="crud_generator",
    username="postgres",
    password="postgres"
)

# Criar agente
analyzer = DatabaseAnalyzerAgent()

# Analisar tabela
result = await analyzer.execute({
    "connection": connection,
    "table_name": "usuarios"
})

if result["success"]:
    table_metadata = result["table_metadata"]
    print(f"Tabela: {table_metadata.name}")
    print(f"Campos: {len(table_metadata.fields)}")
```

### 2. BackendGeneratorAgent

```python
from backend_generator.backend_generator_agent import BackendGeneratorAgent
from shared.models import TableMetadata, CRUDConfiguration

# Configurar metadados da tabela
table_metadata = TableMetadata(name="usuarios")

# Configurar CRUD
crud_config = CRUDConfiguration(
    table_metadata=table_metadata,
    enable_pagination=True,
    enable_filtering=True,
    api_version="v1"
)

# Criar agente
generator = BackendGeneratorAgent()

# Gerar backend
result = await generator.execute({
    "table_metadata": table_metadata,
    "config": crud_config
})

if result["success"]:
    print(f"Arquivos gerados: {len(result['generated_files'])}")
```

### 3. FrontendGeneratorAgent

```python
from frontend_generator.frontend_generator_agent import FrontendGeneratorAgent
from shared.models import TableMetadata, CRUDConfiguration

# Configurar metadados da tabela
table_metadata = TableMetadata(name="usuarios")

# Configurar CRUD
crud_config = CRUDConfiguration(
    table_metadata=table_metadata,
    enable_pagination=True,
    enable_filtering=True,
    enable_sorting=True,
    enable_search=True
)

# Criar agente
generator = FrontendGeneratorAgent()

# Gerar frontend
result = await generator.execute({
    "table_metadata": table_metadata,
    "config": crud_config
})

if result["success"]:
    print(f"Arquivos gerados: {len(result['generated_files'])}")
```

### 4. OrchestratorAgent (Recomendado)

```python
from orchestrator_agent.orchestrator_agent import OrchestratorAgent
from shared.models import DatabaseConnection, CRUDConfiguration

# Configurar conexão
connection = DatabaseConnection(
    host="localhost",
    port=5432,
    database="crud_generator",
    username="postgres",
    password="postgres"
)

# Configurar CRUD
crud_config = CRUDConfiguration(
    table_metadata=TableMetadata(name="usuarios"),
    enable_pagination=True,
    enable_filtering=True,
    enable_sorting=True,
    enable_search=True
)

# Criar orquestrador
orchestrator = OrchestratorAgent()

# Gerar CRUD completo
result = await orchestrator.execute({
    "connection": connection,
    "table_name": "usuarios",
    "config": crud_config
})

if result["success"]:
    summary = result["summary"]
    print(f"Backend: {summary['backend_files']} arquivos")
    print(f"Frontend: {summary['frontend_files']} arquivos")
    print(f"Duração: {summary.get('duration_seconds', 0):.2f}s")
```

## Modelos de Dados

### DatabaseConnection

```python
@dataclass
class DatabaseConnection:
    host: str
    port: int
    database: str
    username: str
    password: str
    schema: str = "public"
    ssl_mode: str = "prefer"
    connection_timeout: int = 30
```

### TableMetadata

```python
@dataclass
class TableMetadata:
    name: str
    schema: str = "public"
    fields: List[TableField] = field(default_factory=list)
    primary_keys: List[str] = field(default_factory=list)
    foreign_keys: List[Dict[str, str]] = field(default_factory=list)
    indexes: List[Dict[str, Any]] = field(default_factory=list)
    description: Optional[str] = None
    row_count: Optional[int] = None
```

### CRUDConfiguration

```python
@dataclass
class CRUDConfiguration:
    table_metadata: TableMetadata
    enable_pagination: bool = True
    enable_filtering: bool = True
    enable_sorting: bool = True
    enable_search: bool = True
    enable_export: bool = False
    enable_import: bool = False
    custom_validations: List[Dict[str, Any]] = field(default_factory=list)
    api_version: str = "v1"
    authentication_required: bool = True
    authorization_roles: List[str] = field(default_factory=list)
```

## Tratamento de Erros

### Tipos de Erro Comuns

1. **Erro de Conexão com Banco**
   ```python
   try:
       result = await orchestrator.execute(input_data)
   except ConnectionError as e:
       print(f"Erro de conexão: {e}")
   ```

2. **Erro de Validação**
   ```python
   if not result["success"]:
       print(f"Erro: {result['error']}")
   ```

3. **Erro de Geração**
   ```python
   if not result["success"]:
       print(f"Falha na geração: {result['error']}")
   ```

### Logs e Debugging

```python
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)

# Usar agente com logs
analyzer = DatabaseAnalyzerAgent()
analyzer.log_info("Iniciando análise...")
```

## Exemplos Avançados

### 1. Múltiplas Tabelas

```python
async def gerar_crud_multiplas_tabelas():
    connection = DatabaseConnection(...)
    orchestrator = OrchestratorAgent()
    
    # Listar tabelas
    tables = await orchestrator.list_available_tables(connection)
    
    for table_name in tables:
        result = await orchestrator.execute({
            "connection": connection,
            "table_name": table_name,
            "config": CRUDConfiguration(
                table_metadata=TableMetadata(name=table_name)
            )
        })
        
        if result["success"]:
            print(f"? {table_name}: {result['summary']['backend_files']} backend + {result['summary']['frontend_files']} frontend")
        else:
            print(f"? {table_name}: {result['error']}")
```

### 2. Configurações Customizadas

```python
# Configuração avançada
crud_config = CRUDConfiguration(
    table_metadata=TableMetadata(name="produtos"),
    enable_pagination=True,
    enable_filtering=True,
    enable_sorting=True,
    enable_search=True,
    enable_export=True,
    api_version="v2",
    authentication_required=True,
    authorization_roles=["admin", "manager"],
    custom_validations=[
        {
            "field": "preco",
            "type": "min_value",
            "value": 0.01,
            "message": "Preço deve ser maior que zero"
        },
        {
            "field": "nome",
            "type": "required",
            "message": "Nome é obrigatório"
        }
    ]
)
```

### 3. Monitoramento de Progresso

```python
async def gerar_com_monitoramento():
    orchestrator = OrchestratorAgent()
    
    # Iniciar geração
    task = asyncio.create_task(orchestrator.execute(input_data))
    
    # Monitorar progresso
    while not task.done():
        status = orchestrator.get_session_status()
        if status:
            print(f"Status: {status['status']}")
            print(f"Passos: {len(status['steps_completed'])}/4")
        
        await asyncio.sleep(1)
    
    result = await task
    return result
```

## Configurações de Ambiente

### Variáveis de Ambiente

```bash
# Banco de dados
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=crud_generator
export DB_USER=postgres
export DB_PASSWORD=postgres

# Geração
export BACKEND_OUTPUT_PATH=generated_backend
export FRONTEND_OUTPUT_PATH=generated_frontend
export API_VERSION=v1

# Logs
export LOG_LEVEL=INFO
export LOG_FILE=crud_generator.log
```

### Arquivo .env

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=crud_generator
DB_USER=postgres
DB_PASSWORD=postgres
BACKEND_OUTPUT_PATH=generated_backend
FRONTEND_OUTPUT_PATH=generated_frontend
API_VERSION=v1
LOG_LEVEL=INFO
```

## Suporte e Troubleshooting

### Problemas Comuns

1. **Erro de Conexão com PostgreSQL**
   - Verificar se o PostgreSQL está rodando
   - Verificar credenciais
   - Verificar firewall/porta

2. **Erro de Dependências**
   - Executar `pip install -r requirements.txt`
   - Verificar versão do Python

3. **Erro de Permissões**
   - Verificar permissões de escrita nos diretórios
   - Executar com usuário apropriado

### Logs de Debug

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Suporte

Para suporte adicional:
- Consulte a documentação em `docs/`
- Verifique os exemplos em `examples/`
- Abra uma issue no GitHub
