# Sistema de Geração de CRUD com Agentes de IA

Este projeto implementa um sistema inteligente para geração automática de CRUDs completos, utilizando agentes de IA especializados para análise de banco de dados e geração de código tanto para backend (C#/.NET Core) quanto frontend (Vue.js 3/Vuetify).

## Arquitetura de Agentes

### 1. DatabaseAnalyzerAgent
- **Responsabilidade**: Conectar ao PostgreSQL e analisar estrutura das tabelas
- **Funcionalidades**:
  - Conexão segura com banco de dados
  - Mapeamento de colunas, tipos, chaves primárias e relacionamentos
  - Geração de JSON estruturado com metadados da tabela

### 2. BackendGeneratorAgent
- **Responsabilidade**: Geração do código backend em C#/.NET Core
- **Funcionalidades**:
  - Criação de entidades seguindo DDD
  - Geração de Controllers, Services e Repositories
  - Criação de DTOs e migrations
  - Implementação de Clean Architecture

### 3. FrontendGeneratorAgent
- **Responsabilidade**: Geração do código frontend em Vue.js 3/Vuetify
- **Funcionalidades**:
  - Criação de páginas de listagem e formulários
  - Componentes reutilizáveis
  - Integração com API backend
  - Interface responsiva e moderna

### 4. ProjectConfiguratorAgent
- **Responsabilidade**: Configuração e integração dos projetos
- **Funcionalidades**:
  - Configuração de dependências
  - Setup de conexões entre frontend e backend
  - Configuração de ambiente

### 5. ValidationAgent
- **Responsabilidade**: Validação e qualidade do código gerado
- **Funcionalidades**:
  - Verificação de sintaxe
  - Validação de padrões de código
  - Testes de integração

### 6. OrchestratorAgent
- **Responsabilidade**: Coordenação geral do fluxo
- **Funcionalidades**:
  - Orquestração dos demais agentes
  - Gerenciamento de estado
  - Interface principal do sistema

## Fluxo de Funcionamento

1. **Seleção de Tabela**: Interface mostra tabelas disponíveis no banco
2. **Configuração**: Usuário define funcionalidades (filtros, validações, etc.)
3. **Análise**: DatabaseAnalyzerAgent mapeia a estrutura da tabela
4. **Geração Backend**: BackendGeneratorAgent cria código C#/.NET Core
5. **Geração Frontend**: FrontendGeneratorAgent cria código Vue.js/Vuetify
6. **Configuração**: ProjectConfiguratorAgent integra os projetos
7. **Validação**: ValidationAgent verifica qualidade do código
8. **Entrega**: Sistema entrega CRUD completo e funcional

## Tecnologias Utilizadas

- **Backend**: C# 8.0+, .NET Core 6+, Entity Framework Core, PostgreSQL
- **Frontend**: Vue.js 3, Vuetify 3, TypeScript
- **IA**: Python com frameworks de processamento de linguagem natural
- **Banco**: PostgreSQL
- **Arquitetura**: Clean Architecture, DDD, Repository Pattern

## Instalação e Uso

### Instalação Rápida

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/agents_ia.git
cd agents_ia

# Crie ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows

# Instale dependências
pip install -r requirements.txt

# Execute o modo interativo
python main.py --interactive
```

### Uso com Docker

```bash
# Usar Docker Compose (inclui PostgreSQL)
docker-compose up --build

# Ou apenas a aplicação
docker build -t crud-generator .
docker run -it crud-generator
```

### Exemplo de Uso

```python
from shared.models import DatabaseConnection, CRUDConfiguration
from orchestrator_agent.orchestrator_agent import OrchestratorAgent

# Configurar conexão
connection = DatabaseConnection(
    host="localhost",
    port=5432,
    database="seu_banco",
    username="postgres",
    password="sua_senha"
)

# Gerar CRUD
orchestrator = OrchestratorAgent()
result = await orchestrator.execute({
    "connection": connection,
    "table_name": "usuarios"
})

print(f"Arquivos gerados: {result['summary']['backend_files']} backend + {result['summary']['frontend_files']} frontend")
```

## Estrutura do Projeto

```
agents_ia/
??? agents/                    # Agentes especializados
??? database_analyzer/         # Análise de banco de dados
??? backend_generator/         # Geração de código C#/.NET
??? frontend_generator/        # Geração de código Vue.js
??? project_configurator/      # Configuração de projetos
??? validation_agent/          # Validação de código
??? orchestrator_agent/        # Coordenação geral
??? shared/                    # Modelos e classes base
??? tests/                     # Testes automatizados
??? docs/                      # Documentação
??? examples/                  # Exemplos de uso
??? generated_backend/         # Projetos backend gerados
??? generated_frontend/        # Projetos frontend gerados
??? main.py                    # Interface principal
??? config.py                  # Configurações
??? requirements.txt           # Dependências Python
```

## Funcionalidades

### ? Implementado
- [x] Análise de banco PostgreSQL
- [x] Geração de código C#/.NET Core com Clean Architecture
- [x] Geração de código Vue.js 3 + Vuetify
- [x] Sistema de agentes coordenados
- [x] Validação de código gerado
- [x] Configuração automática de projetos
- [x] Interface de linha de comando
- [x] Modo interativo
- [x] Suporte a Docker
- [x] Testes automatizados
- [x] Documentação completa

### ?? Próximas Funcionalidades
- [ ] Interface web para geração
- [ ] Suporte a outros SGBDs (MySQL, SQL Server)
- [ ] Suporte a outros frameworks (React, Angular)
- [ ] Geração de testes automatizados
- [ ] Deploy automático em nuvem
- [ ] Métricas e analytics
- [ ] Templates customizáveis
- [ ] Integração com CI/CD

## Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para detalhes.

## Suporte

- ?? [Documentação Completa](docs/)
- ?? [Reportar Bug](https://github.com/seu-usuario/agents_ia/issues)
- ?? [Solicitar Feature](https://github.com/seu-usuario/agents_ia/issues)
- ?? [Discussões](https://github.com/seu-usuario/agents_ia/discussions)

## Agradecimentos

- Agradecimentos à comunidade Python
- Agradecimentos à comunidade .NET
- Agradecimentos à comunidade Vue.js
- Agradecimentos à comunidade PostgreSQL
