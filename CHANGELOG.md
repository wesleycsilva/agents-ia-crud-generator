# Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Unreleased]

### Adicionado
- Sistema completo de geração de CRUD com agentes de IA
- Suporte a PostgreSQL para análise de banco de dados
- Geração de código C#/.NET Core com Clean Architecture
- Geração de código Vue.js 3 + Vuetify
- Sistema de validação de código gerado
- Configuração automática de projetos
- Interface de linha de comando
- Modo interativo
- Suporte a Docker
- Testes automatizados
- Documentação completa

## [1.0.0] - 2024-09-29

### Adicionado
- **DatabaseAnalyzerAgent**: Análise e mapeamento de tabelas PostgreSQL
  - Conexão assíncrona com banco de dados
  - Extração de metadados de tabelas
  - Mapeamento de tipos e relacionamentos
  - Geração de JSON estruturado

- **BackendGeneratorAgent**: Geração de código C#/.NET Core
  - Entidades com mapeamento ORM
  - Controllers RESTful
  - Services com lógica de negócio
  - Repositories para acesso a dados
  - DTOs para transferência de dados
  - Migrations do Entity Framework
  - Configuração de Dependency Injection

- **FrontendGeneratorAgent**: Geração de código Vue.js 3
  - Componentes reutilizáveis
  - Páginas de listagem e formulários
  - Sistema de roteamento
  - Gerenciamento de estado com Pinia
  - Integração com API backend
  - Interface responsiva com Vuetify

- **OrchestratorAgent**: Coordenação geral do sistema
  - Orquestração de todos os agentes
  - Gerenciamento de sessões
  - Controle de fluxo e tratamento de erros
  - Interface unificada

- **ValidationAgent**: Validação de código gerado
  - Verificação de sintaxe
  - Validação de padrões de código
  - Testes de integração
  - Score de qualidade

- **ProjectConfiguratorAgent**: Configuração de projetos
  - Configuração de dependências
  - Setup de Docker
  - Scripts de execução
  - Documentação automática

### Funcionalidades
- Interface de linha de comando completa
- Modo interativo para geração
- Suporte a configurações customizadas
- Validação de entrada robusta
- Sistema de logs estruturado
- Tratamento de erros abrangente

### Documentação
- README completo com exemplos
- Documentação de arquitetura
- Guia de instalação detalhado
- Documentação de API
- Exemplos de uso
- Guia de contribuição

### Testes
- Testes unitários para todos os agentes
- Testes de integração
- Cobertura de código > 80%
- Configuração de CI/CD

### DevOps
- Dockerfile para containerização
- Docker Compose para desenvolvimento
- GitHub Actions para CI/CD
- Configuração de linting e formatação

## [0.1.0] - 2024-09-28

### Adicionado
- Estrutura inicial do projeto
- Classes base para agentes
- Modelos de dados compartilhados
- Configurações básicas

---

## Tipos de Mudanças

- **Adicionado** para novas funcionalidades
- **Alterado** para mudanças em funcionalidades existentes
- **Depreciado** para funcionalidades que serão removidas
- **Removido** para funcionalidades removidas
- **Corrigido** para correções de bugs
- **Segurança** para correções de vulnerabilidades
