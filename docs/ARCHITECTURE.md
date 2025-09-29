# Arquitetura do Sistema de Geração de CRUD com Agentes de IA

## Visão Geral

Este sistema implementa uma arquitetura baseada em agentes de IA para geração automática de CRUDs completos, combinando análise inteligente de banco de dados com geração de código para backend (C#/.NET Core) e frontend (Vue.js 3/Vuetify).

## Arquitetura de Agentes

### 1. DatabaseAnalyzerAgent

**Responsabilidade**: Análise e mapeamento de estruturas de banco de dados PostgreSQL.

**Funcionalidades Principais**:
- Conexão segura com PostgreSQL usando asyncpg
- Extração de metadados de tabelas (colunas, tipos, constraints)
- Mapeamento de relacionamentos (chaves primárias e estrangeiras)
- Geração de JSON estruturado para outros agentes
- Suporte a múltiplos schemas

**Tecnologias**:
- `asyncpg` para conexão assíncrona
- `psycopg2` como fallback
- Consultas SQL otimizadas para metadados

**Fluxo de Trabalho**:
1. Estabelece conexão com banco
2. Executa consultas de metadados
3. Mapeia tipos PostgreSQL para tipos do sistema
4. Identifica relacionamentos e constraints
5. Gera JSON estruturado com informações completas

### 2. BackendGeneratorAgent

**Responsabilidade**: Geração de código backend seguindo Clean Architecture e DDD.

**Funcionalidades Principais**:
- Geração de entidades com mapeamento ORM
- Criação de Controllers com endpoints RESTful
- Implementação de Services com lógica de negócio
- Geração de Repositories para acesso a dados
- Criação de DTOs para transferência de dados
- Geração de migrations do Entity Framework
- Configuração de Dependency Injection
- Implementação de validações e tratamento de erros

**Arquitetura Gerada**:
```
Backend/
??? Entities/           # Entidades de domínio
??? DTOs/              # Data Transfer Objects
??? Controllers/       # Controladores REST
??? Services/          # Serviços de negócio
??? Repositories/      # Repositórios de dados
??? Data/             # DbContext e configurações
??? Migrations/       # Migrações do banco
??? Program.cs        # Configuração da aplicação
```

**Tecnologias**:
- .NET Core 8.0
- Entity Framework Core
- PostgreSQL (Npgsql)
- Swagger/OpenAPI
- AutoMapper
- FluentValidation

### 3. FrontendGeneratorAgent

**Responsabilidade**: Geração de interfaces modernas e responsivas em Vue.js 3.

**Funcionalidades Principais**:
- Criação de componentes reutilizáveis
- Páginas de listagem com tabelas avançadas
- Formulários dinâmicos baseados na estrutura da tabela
- Sistema de roteamento com Vue Router
- Gerenciamento de estado com Pinia
- Integração com API backend via Axios
- Interface responsiva com Vuetify
- Suporte a filtros, busca e paginação

**Arquitetura Gerada**:
```
Frontend/
??? src/
?   ??? components/    # Componentes reutilizáveis
?   ??? pages/        # Páginas da aplicação
?   ??? stores/       # Stores do Pinia
?   ??? services/     # Serviços de API
?   ??? router/       # Configuração de rotas
?   ??? App.vue       # Componente principal
??? package.json      # Dependências
??? vite.config.js    # Configuração do Vite
```

**Tecnologias**:
- Vue.js 3 (Composition API)
- Vuetify 3 (Material Design)
- Pinia (Gerenciamento de estado)
- Vue Router 4
- Axios (HTTP client)
- Vite (Build tool)

### 4. OrchestratorAgent

**Responsabilidade**: Coordenação geral do fluxo de geração.

**Funcionalidades Principais**:
- Orquestração de todos os agentes
- Gerenciamento de sessões de geração
- Controle de fluxo e tratamento de erros
- Validação final dos resultados
- Interface unificada para o sistema
- Monitoramento de status dos agentes

**Fluxo de Orquestração**:
1. Validação de entrada
2. Início de sessão de geração
3. Análise do banco de dados
4. Geração do backend
5. Geração do frontend
6. Validação final
7. Finalização da sessão

## Padrões de Design Implementados

### 1. Agent Pattern
Cada agente é uma unidade independente com responsabilidades específicas, comunicando-se através de interfaces bem definidas.

### 2. Strategy Pattern
Diferentes estratégias de geração podem ser aplicadas baseadas no tipo de tabela ou configurações.

### 3. Template Method Pattern
Templates reutilizáveis para geração de código, permitindo customização e extensibilidade.

### 4. Observer Pattern
Sistema de notificações para acompanhar o progresso da geração.

### 5. Factory Pattern
Criação dinâmica de componentes baseada na estrutura da tabela.

## Fluxo de Dados

```mermaid
graph TD
    A[Usuário] --> B[OrchestratorAgent]
    B --> C[DatabaseAnalyzerAgent]
    C --> D[Estrutura da Tabela]
    D --> E[BackendGeneratorAgent]
    D --> F[FrontendGeneratorAgent]
    E --> G[Código C#/.NET]
    F --> H[Código Vue.js]
    G --> I[Validação]
    H --> I
    I --> J[CRUD Completo]
```

## Configurações e Customizações

### Configurações de Banco
- Host, porta, credenciais
- Schema específico
- Configurações de SSL
- Timeout de conexão

### Configurações de Geração
- Versão da API
- Funcionalidades habilitadas (paginação, filtros, etc.)
- Autenticação e autorização
- Validações customizadas
- Temas e idiomas

### Templates Customizáveis
- Templates de código backend
- Templates de componentes frontend
- Estilos e layouts personalizados
- Configurações específicas por projeto

## Extensibilidade

### Novos Agentes
O sistema foi projetado para fácil adição de novos agentes:
- Herdar de `BaseAgent`
- Implementar interface padrão
- Registrar no `OrchestratorAgent`

### Novos Tipos de Banco
Suporte a outros SGBDs pode ser adicionado:
- Implementar novo `DatabaseAnalyzerAgent`
- Mapear tipos específicos do banco
- Adaptar consultas de metadados

### Novas Tecnologias
Suporte a outras tecnologias de frontend/backend:
- Criar novos agentes de geração
- Implementar templates específicos
- Configurar dependências e build

## Monitoramento e Logs

### Sistema de Logs
- Logs estruturados por agente
- Níveis de log configuráveis
- Rastreamento de sessões
- Métricas de performance

### Status dos Agentes
- Status em tempo real
- Histórico de execuções
- Detalhes de erros
- Métricas de uso

## Segurança

### Conexões de Banco
- Credenciais seguras
- Conexões criptografadas
- Timeout de segurança
- Validação de entrada

### Geração de Código
- Validação de entrada
- Sanitização de dados
- Prevenção de injeção
- Código seguro por padrão

## Performance

### Otimizações
- Conexões assíncronas
- Processamento paralelo
- Cache de templates
- Lazy loading de componentes

### Escalabilidade
- Agentes independentes
- Processamento distribuído
- Pool de conexões
- Recursos configuráveis

## Testes

### Estratégia de Testes
- Testes unitários por agente
- Testes de integração
- Testes de performance
- Testes de regressão

### Cobertura
- Cobertura de código > 80%
- Testes de casos extremos
- Validação de templates
- Testes de conectividade

## Manutenção

### Atualizações
- Versionamento semântico
- Migração de configurações
- Compatibilidade retroativa
- Documentação de mudanças

### Debugging
- Logs detalhados
- Modo debug
- Rastreamento de erros
- Ferramentas de diagnóstico
