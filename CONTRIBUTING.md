# Guia de Contribuição

Obrigado por considerar contribuir para o Sistema de Geração de CRUD com Agentes de IA! Este documento fornece diretrizes para contribuições.

## Como Contribuir

### 1. Fork e Clone

```bash
# Fork o repositório no GitHub
# Clone seu fork
git clone https://github.com/seu-usuario/agents_ia.git
cd agents_ia

# Adicione o repositório original como upstream
git remote add upstream https://github.com/original/agents_ia.git
```

### 2. Configurar Ambiente de Desenvolvimento

```bash
# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows

# Instalar dependências
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Se existir

# Instalar pre-commit hooks
pre-commit install
```

### 3. Criar Branch

```bash
# Atualizar main
git checkout main
git pull upstream main

# Criar branch para sua feature
git checkout -b feature/nome-da-feature
# ou
git checkout -b fix/nome-do-bug
```

### 4. Desenvolvimento

- Siga as convenções de código existentes
- Escreva testes para novas funcionalidades
- Atualize documentação quando necessário
- Mantenha commits pequenos e focados

### 5. Testes

```bash
# Executar todos os testes
pytest

# Executar testes com cobertura
pytest --cov=. --cov-report=html

# Executar linting
flake8 .
black --check .

# Executar testes de segurança
bandit -r .
safety check
```

### 6. Commit e Push

```bash
# Adicionar arquivos
git add .

# Commit com mensagem descritiva
git commit -m "feat: adiciona suporte a MySQL"

# Push para seu fork
git push origin feature/nome-da-feature
```

### 7. Pull Request

1. Vá para o repositório original no GitHub
2. Clique em "New Pull Request"
3. Selecione sua branch
4. Preencha o template do PR
5. Aguarde revisão

## Convenções de Código

### Python

- Use Black para formatação (linha de 88 caracteres)
- Use flake8 para linting
- Siga PEP 8
- Use type hints quando possível
- Documente funções e classes

### Estrutura de Commits

Use o padrão Conventional Commits:

```
tipo(escopo): descrição

Corpo da mensagem (opcional)

Rodapé (opcional)
```

Tipos:
- `feat`: nova funcionalidade
- `fix`: correção de bug
- `docs`: mudanças na documentação
- `style`: formatação, ponto e vírgula, etc.
- `refactor`: refatoração de código
- `test`: adição ou correção de testes
- `chore`: mudanças em ferramentas, configurações, etc.

### Estrutura de Arquivos

```
agents_ia/
??? agents/                    # Agentes especializados
??? database_analyzer/         # Análise de banco
??? backend_generator/         # Geração backend
??? frontend_generator/        # Geração frontend
??? project_configurator/      # Configuração
??? validation_agent/          # Validação
??? orchestrator_agent/        # Coordenação
??? shared/                    # Modelos compartilhados
??? tests/                     # Testes
??? docs/                      # Documentação
??? examples/                  # Exemplos
```

## Tipos de Contribuição

### ?? Reportar Bugs

1. Verifique se o bug já foi reportado
2. Use o template de issue
3. Inclua informações detalhadas:
   - Versão do Python
   - Sistema operacional
   - Passos para reproduzir
   - Logs de erro
   - Screenshots (se aplicável)

### ?? Sugerir Funcionalidades

1. Verifique se a funcionalidade já foi sugerida
2. Use o template de feature request
3. Descreva o problema que resolve
4. Explique a solução proposta
5. Considere alternativas

### ?? Melhorar Documentação

- Corrija erros de digitação
- Adicione exemplos
- Melhore clareza
- Traduza para outros idiomas

### ?? Melhorar Código

- Refatorar código existente
- Otimizar performance
- Melhorar testabilidade
- Adicionar testes

### ?? Adicionar Testes

- Testes unitários
- Testes de integração
- Testes de performance
- Testes de segurança

## Processo de Revisão

### Para Contribuidores

1. **Aguarde feedback**: Mantenedores revisarão seu PR
2. **Responda a comentários**: Faça as mudanças solicitadas
3. **Mantenha PR atualizado**: Rebase se necessário
4. **Seja paciente**: Revisões podem levar tempo

### Para Mantenedores

1. **Revise código**: Verifique qualidade e funcionalidade
2. **Execute testes**: Certifique-se de que todos passam
3. **Teste localmente**: Execute o código se possível
4. **Forneça feedback**: Seja construtivo e específico
5. **Merge quando pronto**: Use squash and merge quando apropriado

## Padrões de Qualidade

### Cobertura de Testes

- Mínimo: 80%
- Ideal: 90%+
- Novas funcionalidades: 100%

### Performance

- Código deve ser eficiente
- Evite vazamentos de memória
- Use profiling quando necessário

### Segurança

- Valide todas as entradas
- Use bibliotecas seguras
- Evite vulnerabilidades conhecidas

### Acessibilidade

- Código deve ser legível
- Documentação clara
- Exemplos funcionais

## Comunicação

### Canais

- **GitHub Issues**: Bugs e funcionalidades
- **GitHub Discussions**: Perguntas e discussões
- **Pull Requests**: Revisão de código

### Etiqueta

- Seja respeitoso e construtivo
- Use linguagem clara e concisa
- Forneça contexto suficiente
- Seja paciente com iniciantes

## Reconhecimento

Contribuidores serão reconhecidos:

- Na seção de agradecimentos do README
- No arquivo CONTRIBUTORS.md
- Em releases do projeto

## Perguntas?

Se você tem dúvidas sobre como contribuir:

1. Verifique a documentação existente
2. Procure em issues similares
3. Abra uma issue de discussão
4. Entre em contato com mantenedores

## Obrigado!

Sua contribuição é muito valorizada. Juntos, podemos tornar este projeto ainda melhor! ??
