# Guia de Instalação e Configuração

## Pré-requisitos

### Software Necessário
- **Python 3.8+** (recomendado: Python 3.11)
- **PostgreSQL 12+** (para análise de banco de dados)
- **Node.js 16+** (para desenvolvimento frontend)
- **.NET Core 8.0** (para desenvolvimento backend)
- **Git** (para controle de versão)

### Contas e Serviços
- Acesso a um banco PostgreSQL
- Credenciais de banco de dados
- Conexão de rede com o banco

## Instalação

### 1. Clone do Repositório

```bash
git clone https://github.com/seu-usuario/agents_ia.git
cd agents_ia
```

### 2. Ambiente Virtual Python

```bash
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### 3. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 4. Configuração de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
# Configurações do Banco de Dados
DB_HOST=localhost
DB_PORT=5432
DB_NAME=seu_banco
DB_USER=postgres
DB_PASSWORD=sua_senha
DB_SCHEMA=public

# Configurações de Geração
BACKEND_OUTPUT_PATH=generated_backend
FRONTEND_OUTPUT_PATH=generated_frontend
API_VERSION=v1

# Configurações de Log
LOG_LEVEL=INFO
LOG_FILE=crud_generator.log
```

## Configuração do Banco de Dados

### 1. Instalar PostgreSQL

**Windows:**
- Baixe o instalador do [site oficial](https://www.postgresql.org/download/windows/)
- Execute o instalador e siga as instruções
- Anote a senha do usuário `postgres`

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

**macOS:**
```bash
brew install postgresql
brew services start postgresql
```

### 2. Configurar Banco de Dados

```sql
-- Conectar como superusuário
psql -U postgres

-- Criar banco de dados
CREATE DATABASE crud_generator;

-- Criar usuário (opcional)
CREATE USER crud_user WITH PASSWORD 'sua_senha';
GRANT ALL PRIVILEGES ON DATABASE crud_generator TO crud_user;

-- Conectar ao banco
\c crud_generator

-- Criar tabela de exemplo
CREATE TABLE usuarios (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ativo BOOLEAN DEFAULT TRUE
);

-- Inserir dados de exemplo
INSERT INTO usuarios (nome, email) VALUES 
('João Silva', 'joao@email.com'),
('Maria Santos', 'maria@email.com'),
('Pedro Oliveira', 'pedro@email.com');
```

## Uso Básico

### 1. Modo Interativo

```bash
python main.py --interactive
```

Este comando iniciará o modo interativo onde você pode:
- Configurar conexão com banco
- Listar tabelas disponíveis
- Visualizar estrutura de tabelas
- Configurar opções do CRUD
- Gerar código automaticamente

### 2. Linha de Comando

**Listar tabelas:**
```bash
python main.py --list-tables \
  --host localhost \
  --port 5432 \
  --database crud_generator \
  --username postgres \
  --password sua_senha
```

**Preview de tabela:**
```bash
python main.py --preview usuarios \
  --host localhost \
  --port 5432 \
  --database crud_generator \
  --username postgres \
  --password sua_senha
```

**Gerar CRUD:**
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
  --search
```

### 3. Uso Programático

```python
import asyncio
from shared.models import DatabaseConnection, CRUDConfiguration
from orchestrator_agent.orchestrator_agent import OrchestratorAgent

async def gerar_crud():
    # Configurar conexão
    connection = DatabaseConnection(
        host="localhost",
        port=5432,
        database="crud_generator",
        username="postgres",
        password="sua_senha"
    )
    
    # Configurar CRUD
    config = CRUDConfiguration(
        table_metadata=TableMetadata(name="usuarios"),
        enable_pagination=True,
        enable_filtering=True,
        enable_sorting=True,
        enable_search=True
    )
    
    # Gerar CRUD
    orchestrator = OrchestratorAgent()
    result = await orchestrator.execute({
        "connection": connection,
        "table_name": "usuarios",
        "config": config
    })
    
    if result["success"]:
        print("CRUD gerado com sucesso!")
        print(f"Arquivos: {result['summary']['backend_files']} backend + {result['summary']['frontend_files']} frontend")
    else:
        print(f"Erro: {result['error']}")

# Executar
asyncio.run(gerar_crud())
```

## Estrutura de Arquivos Gerados

### Backend (.NET Core)
```
generated_backend/
??? UsuariosAPI.csproj
??? Program.cs
??? appsettings.json
??? Entities/
?   ??? Usuario.cs
??? DTOs/
?   ??? UsuarioRequestDto.cs
?   ??? UsuarioResponseDto.cs
??? Controllers/
?   ??? UsuarioController.cs
??? Services/
?   ??? UsuarioService.cs
??? Repositories/
?   ??? IUsuarioRepository.cs
??? Data/
?   ??? UsuarioDbContext.cs
??? Migrations/
    ??? CreateUsuarioTable.cs
```

### Frontend (Vue.js 3)
```
generated_frontend/
??? package.json
??? vite.config.js
??? index.html
??? src/
?   ??? main.js
?   ??? App.vue
?   ??? components/
?   ?   ??? UsuarioForm.vue
?   ?   ??? UsuarioTable.vue
?   ?   ??? UsuarioFilter.vue
?   ??? pages/
?   ?   ??? UsuarioList.vue
?   ?   ??? UsuarioForm.vue
?   ??? stores/
?   ?   ??? usuario_store.js
?   ??? services/
?   ?   ??? UsuarioService.js
?   ??? router/
?       ??? index.js
```

## Executando os Projetos Gerados

### Backend (.NET Core)

```bash
cd generated_backend/UsuariosAPI
dotnet restore
dotnet build
dotnet run
```

O backend estará disponível em:
- API: `http://localhost:5000`
- Swagger: `http://localhost:5000/swagger`

### Frontend (Vue.js 3)

```bash
cd generated_frontend
npm install
npm run dev
```

O frontend estará disponível em:
- Aplicação: `http://localhost:3000`

## Configurações Avançadas

### 1. Personalizar Templates

Crie templates customizados em:
- `backend_templates/` - Templates C#/.NET
- `frontend_templates/` - Templates Vue.js

### 2. Configurações de Banco

Edite `config.py` para configurações globais:

```python
DEFAULT_DATABASE_CONFIG = {
    "host": "seu_host",
    "port": 5432,
    "database": "seu_banco",
    "username": "seu_usuario",
    "password": "sua_senha",
    "schema": "public",
    "ssl_mode": "require"  # Para conexões seguras
}
```

### 3. Validações Customizadas

```python
crud_config = CRUDConfiguration(
    table_metadata=TableMetadata(name="usuarios"),
    custom_validations=[
        {
            "field": "email",
            "type": "email",
            "message": "Email deve ser válido"
        },
        {
            "field": "idade",
            "type": "min_value",
            "value": 18,
            "message": "Idade deve ser maior que 18"
        }
    ]
)
```

## Solução de Problemas

### Erro de Conexão com Banco

```bash
# Verificar se PostgreSQL está rodando
sudo systemctl status postgresql

# Testar conexão
psql -h localhost -U postgres -d crud_generator
```

### Erro de Dependências Python

```bash
# Atualizar pip
python -m pip install --upgrade pip

# Reinstalar dependências
pip install -r requirements.txt --force-reinstall
```

### Erro de Permissões

```bash
# Dar permissões de escrita
chmod -R 755 generated_backend/
chmod -R 755 generated_frontend/
```

### Logs de Debug

```bash
# Executar com logs detalhados
python main.py --interactive --log-level DEBUG
```

## Suporte

Para suporte e dúvidas:
- Abra uma issue no GitHub
- Consulte a documentação em `docs/`
- Verifique os exemplos em `examples/`

## Contribuição

Para contribuir com o projeto:
1. Fork o repositório
2. Crie uma branch para sua feature
3. Faça commit das mudanças
4. Abra um Pull Request
