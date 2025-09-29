"""
Agente responsável pela configuração e integração dos projetos gerados.
Configura dependências, conexões e ambiente de desenvolvimento.
"""

import json
import subprocess
import os
from typing import Dict, Any, List, Optional
from pathlib import Path
from shared.base_agent import BaseAgent
from shared.models import ProjectStructure, GenerationResult


class ProjectConfiguratorAgent(BaseAgent):
    """
    Agente especializado em configuração de projetos.
    Integra backend e frontend, configura dependências e ambiente.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("ProjectConfigurator", config)
        self.config_templates = self._load_config_templates()
        
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executa configuração dos projetos.
        
        Args:
            input_data: Deve conter 'backend_result' e 'frontend_result'
            
        Returns:
            Dicionário com resultado da configuração
        """
        try:
            self.set_status("configuring")
            
            if not self.validate_input(input_data):
                raise ValueError("Dados de entrada inválidos")
            
            backend_result = input_data.get('backend_result', {})
            frontend_result = input_data.get('frontend_result', {})
            
            # Configurar backend
            backend_config = await self._configure_backend(backend_result)
            
            # Configurar frontend
            frontend_config = await self._configure_frontend(frontend_result)
            
            # Configurar integração
            integration_config = await self._configure_integration(backend_result, frontend_result)
            
            # Gerar documentação
            docs_config = await self._generate_documentation(backend_result, frontend_result)
            
            # Gerar scripts de execução
            scripts_config = await self._generate_scripts(backend_result, frontend_result)
            
            self.set_status("completed")
            
            return {
                "success": True,
                "backend_config": backend_config,
                "frontend_config": frontend_config,
                "integration_config": integration_config,
                "documentation": docs_config,
                "scripts": scripts_config,
                "message": "Configuração dos projetos concluída com sucesso"
            }
            
        except Exception as e:
            self.log_error(f"Erro durante configuração", e)
            self.set_status("error")
            return {
                "success": False,
                "error": str(e),
                "message": "Falha na configuração dos projetos"
            }
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Valida os dados de entrada para configuração."""
        # Configuração é opcional - pode ser chamada sem dados específicos
        return True
    
    def _load_config_templates(self) -> Dict[str, Any]:
        """Carrega templates de configuração."""
        return {
            "docker_compose": {
                "version": "3.8",
                "services": {
                    "backend": {
                        "build": "./generated_backend",
                        "ports": ["5000:5000"],
                        "environment": {
                            "ASPNETCORE_ENVIRONMENT": "Development",
                            "ConnectionStrings__DefaultConnection": "Host=postgres;Database=crud_db;Username=postgres;Password=postgres"
                        },
                        "depends_on": ["postgres"]
                    },
                    "frontend": {
                        "build": "./generated_frontend",
                        "ports": ["3000:3000"],
                        "environment": {
                            "VITE_API_URL": "http://localhost:5000"
                        },
                        "depends_on": ["backend"]
                    },
                    "postgres": {
                        "image": "postgres:15",
                        "environment": {
                            "POSTGRES_DB": "crud_db",
                            "POSTGRES_USER": "postgres",
                            "POSTGRES_PASSWORD": "postgres"
                        },
                        "ports": ["5432:5432"],
                        "volumes": ["postgres_data:/var/lib/postgresql/data"]
                    }
                },
                "volumes": {
                    "postgres_data": {}
                }
            },
            "makefile": {
                "install": "install-backend install-frontend",
                "install-backend": "cd generated_backend && dotnet restore",
                "install-frontend": "cd generated_frontend && npm install",
                "build": "build-backend build-frontend",
                "build-backend": "cd generated_backend && dotnet build",
                "build-frontend": "cd generated_frontend && npm run build",
                "run": "run-backend run-frontend",
                "run-backend": "cd generated_backend && dotnet run",
                "run-frontend": "cd generated_frontend && npm run dev",
                "test": "test-backend test-frontend",
                "test-backend": "cd generated_backend && dotnet test",
                "test-frontend": "cd generated_frontend && npm run test"
            }
        }
    
    async def _configure_backend(self, backend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Configura projeto backend."""
        config = {
            "success": True,
            "steps": [],
            "files_created": [],
            "errors": []
        }
        
        try:
            generated_files = backend_result.get("generated_files", [])
            if not generated_files:
                config["errors"].append("Nenhum arquivo backend encontrado")
                config["success"] = False
                return config
            
            # Encontrar diretório do projeto
            project_dir = self._find_project_directory(generated_files, "backend")
            if not project_dir:
                config["errors"].append("Diretório do projeto backend não encontrado")
                config["success"] = False
                return config
            
            # Configurar appsettings.Development.json
            dev_config = await self._create_development_config(project_dir)
            if dev_config:
                config["files_created"].append(dev_config)
                config["steps"].append("Configuração de desenvolvimento criada")
            
            # Configurar Dockerfile
            dockerfile = await self._create_backend_dockerfile(project_dir)
            if dockerfile:
                config["files_created"].append(dockerfile)
                config["steps"].append("Dockerfile do backend criado")
            
            # Configurar .dockerignore
            dockerignore = await self._create_dockerignore(project_dir, "backend")
            if dockerignore:
                config["files_created"].append(dockerignore)
                config["steps"].append(".dockerignore do backend criado")
            
            # Configurar scripts de build
            build_script = await self._create_build_script(project_dir, "backend")
            if build_script:
                config["files_created"].append(build_script)
                config["steps"].append("Script de build criado")
            
        except Exception as e:
            config["errors"].append(f"Erro na configuração do backend: {str(e)}")
            config["success"] = False
        
        return config
    
    async def _configure_frontend(self, frontend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Configura projeto frontend."""
        config = {
            "success": True,
            "steps": [],
            "files_created": [],
            "errors": []
        }
        
        try:
            generated_files = frontend_result.get("generated_files", [])
            if not generated_files:
                config["errors"].append("Nenhum arquivo frontend encontrado")
                config["success"] = False
                return config
            
            # Encontrar diretório do projeto
            project_dir = self._find_project_directory(generated_files, "frontend")
            if not project_dir:
                config["errors"].append("Diretório do projeto frontend não encontrado")
                config["success"] = False
                return config
            
            # Configurar .env
            env_file = await self._create_env_file(project_dir)
            if env_file:
                config["files_created"].append(env_file)
                config["steps"].append("Arquivo .env criado")
            
            # Configurar Dockerfile
            dockerfile = await self._create_frontend_dockerfile(project_dir)
            if dockerfile:
                config["files_created"].append(dockerfile)
                config["steps"].append("Dockerfile do frontend criado")
            
            # Configurar .dockerignore
            dockerignore = await self._create_dockerignore(project_dir, "frontend")
            if dockerignore:
                config["files_created"].append(dockerignore)
                config["steps"].append(".dockerignore do frontend criado")
            
            # Configurar scripts de build
            build_script = await self._create_build_script(project_dir, "frontend")
            if build_script:
                config["files_created"].append(build_script)
                config["steps"].append("Script de build criado")
            
        except Exception as e:
            config["errors"].append(f"Erro na configuração do frontend: {str(e)}")
            config["success"] = False
        
        return config
    
    async def _configure_integration(self, backend_result: Dict[str, Any], 
                                   frontend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Configura integração entre backend e frontend."""
        config = {
            "success": True,
            "steps": [],
            "files_created": [],
            "errors": []
        }
        
        try:
            # Criar docker-compose.yml
            docker_compose = await self._create_docker_compose(backend_result, frontend_result)
            if docker_compose:
                config["files_created"].append(docker_compose)
                config["steps"].append("docker-compose.yml criado")
            
            # Criar Makefile
            makefile = await self._create_makefile(backend_result, frontend_result)
            if makefile:
                config["files_created"].append(makefile)
                config["steps"].append("Makefile criado")
            
            # Criar README.md
            readme = await self._create_readme(backend_result, frontend_result)
            if readme:
                config["files_created"].append(readme)
                config["steps"].append("README.md criado")
            
            # Criar .gitignore
            gitignore = await self._create_gitignore()
            if gitignore:
                config["files_created"].append(gitignore)
                config["steps"].append(".gitignore criado")
            
        except Exception as e:
            config["errors"].append(f"Erro na configuração de integração: {str(e)}")
            config["success"] = False
        
        return config
    
    async def _generate_documentation(self, backend_result: Dict[str, Any], 
                                    frontend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Gera documentação dos projetos."""
        config = {
            "success": True,
            "steps": [],
            "files_created": [],
            "errors": []
        }
        
        try:
            # Criar documentação da API
            api_docs = await self._create_api_documentation(backend_result)
            if api_docs:
                config["files_created"].append(api_docs)
                config["steps"].append("Documentação da API criada")
            
            # Criar documentação do frontend
            frontend_docs = await self._create_frontend_documentation(frontend_result)
            if frontend_docs:
                config["files_created"].append(frontend_docs)
                config["steps"].append("Documentação do frontend criada")
            
            # Criar guia de desenvolvimento
            dev_guide = await self._create_development_guide(backend_result, frontend_result)
            if dev_guide:
                config["files_created"].append(dev_guide)
                config["steps"].append("Guia de desenvolvimento criado")
            
        except Exception as e:
            config["errors"].append(f"Erro na geração de documentação: {str(e)}")
            config["success"] = False
        
        return config
    
    async def _generate_scripts(self, backend_result: Dict[str, Any], 
                              frontend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Gera scripts de execução e desenvolvimento."""
        config = {
            "success": True,
            "steps": [],
            "files_created": [],
            "errors": []
        }
        
        try:
            # Script de inicialização
            init_script = await self._create_init_script(backend_result, frontend_result)
            if init_script:
                config["files_created"].append(init_script)
                config["steps"].append("Script de inicialização criado")
            
            # Script de desenvolvimento
            dev_script = await self._create_dev_script(backend_result, frontend_result)
            if dev_script:
                config["files_created"].append(dev_script)
                config["steps"].append("Script de desenvolvimento criado")
            
            # Script de deploy
            deploy_script = await self._create_deploy_script(backend_result, frontend_result)
            if deploy_script:
                config["files_created"].append(deploy_script)
                config["steps"].append("Script de deploy criado")
            
        except Exception as e:
            config["errors"].append(f"Erro na geração de scripts: {str(e)}")
            config["success"] = False
        
        return config
    
    def _find_project_directory(self, files: List[str], project_type: str) -> Optional[str]:
        """Encontra diretório do projeto baseado nos arquivos gerados."""
        if not files:
            return None
        
        # Pegar o diretório comum de todos os arquivos
        common_path = os.path.commonpath(files)
        
        if project_type == "backend":
            # Procurar por arquivo .csproj
            for file_path in files:
                if file_path.endswith('.csproj'):
                    return os.path.dirname(file_path)
        elif project_type == "frontend":
            # Procurar por package.json
            for file_path in files:
                if 'package.json' in file_path:
                    return os.path.dirname(file_path)
        
        return common_path
    
    async def _create_development_config(self, project_dir: str) -> Optional[str]:
        """Cria arquivo de configuração de desenvolvimento."""
        config_content = {
            "ConnectionStrings": {
                "DefaultConnection": "Host=localhost;Database=crud_dev;Username=postgres;Password=postgres"
            },
            "Logging": {
                "LogLevel": {
                    "Default": "Information",
                    "Microsoft.AspNetCore": "Warning"
                }
            },
            "AllowedHosts": "*",
            "Cors": {
                "AllowedOrigins": ["http://localhost:3000", "http://localhost:3001"]
            }
        }
        
        config_file = os.path.join(project_dir, "appsettings.Development.json")
        
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_content, f, indent=2)
            return config_file
        except Exception as e:
            self.log_error(f"Erro ao criar configuração de desenvolvimento: {e}")
            return None
    
    async def _create_backend_dockerfile(self, project_dir: str) -> Optional[str]:
        """Cria Dockerfile para o backend."""
        dockerfile_content = """FROM mcr.microsoft.com/dotnet/aspnet:8.0 AS base
WORKDIR /app
EXPOSE 5000

FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src
COPY *.csproj ./
RUN dotnet restore
COPY . .
RUN dotnet build -c Release -o /app/build

FROM build AS publish
RUN dotnet publish -c Release -o /app/publish

FROM base AS final
WORKDIR /app
COPY --from=publish /app/publish .
ENTRYPOINT ["dotnet", "YourProject.dll"]
"""
        
        dockerfile_path = os.path.join(project_dir, "Dockerfile")
        
        try:
            with open(dockerfile_path, 'w', encoding='utf-8') as f:
                f.write(dockerfile_content)
            return dockerfile_path
        except Exception as e:
            self.log_error(f"Erro ao criar Dockerfile do backend: {e}")
            return None
    
    async def _create_frontend_dockerfile(self, project_dir: str) -> Optional[str]:
        """Cria Dockerfile para o frontend."""
        dockerfile_content = """FROM node:18-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
"""
        
        dockerfile_path = os.path.join(project_dir, "Dockerfile")
        
        try:
            with open(dockerfile_path, 'w', encoding='utf-8') as f:
                f.write(dockerfile_content)
            return dockerfile_path
        except Exception as e:
            self.log_error(f"Erro ao criar Dockerfile do frontend: {e}")
            return None
    
    async def _create_dockerignore(self, project_dir: str, project_type: str) -> Optional[str]:
        """Cria .dockerignore para o projeto."""
        if project_type == "backend":
            dockerignore_content = """bin/
obj/
*.user
*.suo
*.cache
*.dll
*.exe
.vs/
.vscode/
.git/
.gitignore
README.md
Dockerfile
.dockerignore
"""
        else:  # frontend
            dockerignore_content = """node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*
.git/
.gitignore
README.md
Dockerfile
.dockerignore
.env
.nyc_output
coverage/
"""
        
        dockerignore_path = os.path.join(project_dir, ".dockerignore")
        
        try:
            with open(dockerignore_path, 'w', encoding='utf-8') as f:
                f.write(dockerignore_content)
            return dockerignore_path
        except Exception as e:
            self.log_error(f"Erro ao criar .dockerignore: {e}")
            return None
    
    async def _create_env_file(self, project_dir: str) -> Optional[str]:
        """Cria arquivo .env para o frontend."""
        env_content = """VITE_API_URL=http://localhost:5000
VITE_APP_NAME=CRUD Application
VITE_APP_VERSION=1.0.0
"""
        
        env_path = os.path.join(project_dir, ".env")
        
        try:
            with open(env_path, 'w', encoding='utf-8') as f:
                f.write(env_content)
            return env_path
        except Exception as e:
            self.log_error(f"Erro ao criar arquivo .env: {e}")
            return None
    
    async def _create_build_script(self, project_dir: str, project_type: str) -> Optional[str]:
        """Cria script de build para o projeto."""
        if project_type == "backend":
            script_content = """#!/bin/bash
echo "Building backend..."
dotnet restore
dotnet build
echo "Backend build completed!"
"""
            script_name = "build.sh"
        else:  # frontend
            script_content = """#!/bin/bash
echo "Building frontend..."
npm install
npm run build
echo "Frontend build completed!"
"""
            script_name = "build.sh"
        
        script_path = os.path.join(project_dir, script_name)
        
        try:
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(script_content)
            
            # Tornar executável no Unix
            if os.name != 'nt':
                os.chmod(script_path, 0o755)
            
            return script_path
        except Exception as e:
            self.log_error(f"Erro ao criar script de build: {e}")
            return None
    
    async def _create_docker_compose(self, backend_result: Dict[str, Any], 
                                   frontend_result: Dict[str, Any]) -> Optional[str]:
        """Cria docker-compose.yml para integração."""
        compose_content = self.config_templates["docker_compose"]
        
        # Personalizar com base nos projetos gerados
        backend_dir = self._find_project_directory(backend_result.get("generated_files", []), "backend")
        frontend_dir = self._find_project_directory(frontend_result.get("generated_files", []), "frontend")
        
        if backend_dir:
            compose_content["services"]["backend"]["build"] = f"./{backend_dir}"
        
        if frontend_dir:
            compose_content["services"]["frontend"]["build"] = f"./{frontend_dir}"
        
        compose_path = "docker-compose.yml"
        
        try:
            with open(compose_path, 'w', encoding='utf-8') as f:
                json.dump(compose_content, f, indent=2)
            return compose_path
        except Exception as e:
            self.log_error(f"Erro ao criar docker-compose.yml: {e}")
            return None
    
    async def _create_makefile(self, backend_result: Dict[str, Any], 
                             frontend_result: Dict[str, Any]) -> Optional[str]:
        """Cria Makefile para comandos de desenvolvimento."""
        makefile_content = self.config_templates["makefile"]
        
        # Personalizar com base nos projetos gerados
        backend_dir = self._find_project_directory(backend_result.get("generated_files", []), "backend")
        frontend_dir = self._find_project_directory(frontend_result.get("generated_files", []), "frontend")
        
        if backend_dir:
            makefile_content["install-backend"] = f"cd {backend_dir} && dotnet restore"
            makefile_content["build-backend"] = f"cd {backend_dir} && dotnet build"
            makefile_content["run-backend"] = f"cd {backend_dir} && dotnet run"
            makefile_content["test-backend"] = f"cd {backend_dir} && dotnet test"
        
        if frontend_dir:
            makefile_content["install-frontend"] = f"cd {frontend_dir} && npm install"
            makefile_content["build-frontend"] = f"cd {frontend_dir} && npm run build"
            makefile_content["run-frontend"] = f"cd {frontend_dir} && npm run dev"
            makefile_content["test-frontend"] = f"cd {frontend_dir} && npm run test"
        
        makefile_path = "Makefile"
        
        try:
            with open(makefile_path, 'w', encoding='utf-8') as f:
                for target, command in makefile_content.items():
                    f.write(f"{target}:\n\t{command}\n\n")
            return makefile_path
        except Exception as e:
            self.log_error(f"Erro ao criar Makefile: {e}")
            return None
    
    async def _create_readme(self, backend_result: Dict[str, Any], 
                           frontend_result: Dict[str, Any]) -> Optional[str]:
        """Cria README.md para o projeto."""
        readme_content = """# CRUD Application

Este projeto foi gerado automaticamente pelo sistema de geração de CRUD com agentes de IA.

## Estrutura do Projeto

- `generated_backend/` - API backend em C#/.NET Core
- `generated_frontend/` - Interface frontend em Vue.js 3/Vuetify

## Pré-requisitos

- .NET Core 8.0
- Node.js 18+
- PostgreSQL 15+

## Instalação

### Usando Docker (Recomendado)

```bash
docker-compose up --build
```

### Instalação Manual

1. **Backend:**
   ```bash
   cd generated_backend
   dotnet restore
   dotnet run
   ```

2. **Frontend:**
   ```bash
   cd generated_frontend
   npm install
   npm run dev
   ```

## Uso

- Backend API: http://localhost:5000
- Frontend: http://localhost:3000
- Swagger UI: http://localhost:5000/swagger

## Comandos Úteis

```bash
# Instalar dependências
make install

# Construir projetos
make build

# Executar em desenvolvimento
make run

# Executar testes
make test
```

## Desenvolvimento

Para desenvolvimento local, execute os projetos separadamente:

1. Inicie o banco PostgreSQL
2. Execute o backend: `make run-backend`
3. Execute o frontend: `make run-frontend`

## Deploy

Para deploy em produção, use os Dockerfiles incluídos ou configure seu ambiente de preferência.

## Suporte

Para suporte e dúvidas, consulte a documentação em `docs/` ou abra uma issue no repositório.
"""
        
        readme_path = "README.md"
        
        try:
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write(readme_content)
            return readme_path
        except Exception as e:
            self.log_error(f"Erro ao criar README.md: {e}")
            return None
    
    async def _create_gitignore(self) -> Optional[str]:
        """Cria .gitignore para o projeto."""
        gitignore_content = """# Backend
bin/
obj/
*.user
*.suo
*.cache
*.dll
*.exe
.vs/
.vscode/

# Frontend
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*
dist/
.env

# Database
*.db
*.sqlite

# Logs
*.log

# OS
.DS_Store
Thumbs.db

# IDE
.idea/
.vscode/settings.json
"""
        
        gitignore_path = ".gitignore"
        
        try:
            with open(gitignore_path, 'w', encoding='utf-8') as f:
                f.write(gitignore_content)
            return gitignore_path
        except Exception as e:
            self.log_error(f"Erro ao criar .gitignore: {e}")
            return None
    
    async def _create_api_documentation(self, backend_result: Dict[str, Any]) -> Optional[str]:
        """Cria documentação da API."""
        # Implementação básica - pode ser expandida
        return None
    
    async def _create_frontend_documentation(self, frontend_result: Dict[str, Any]) -> Optional[str]:
        """Cria documentação do frontend."""
        # Implementação básica - pode ser expandida
        return None
    
    async def _create_development_guide(self, backend_result: Dict[str, Any], 
                                      frontend_result: Dict[str, Any]) -> Optional[str]:
        """Cria guia de desenvolvimento."""
        # Implementação básica - pode ser expandida
        return None
    
    async def _create_init_script(self, backend_result: Dict[str, Any], 
                                frontend_result: Dict[str, Any]) -> Optional[str]:
        """Cria script de inicialização."""
        script_content = """#!/bin/bash
echo "?? Inicializando CRUD Application..."

# Verificar dependências
echo "?? Verificando dependências..."

# Inicializar banco de dados
echo "??? Inicializando banco de dados..."
# Adicionar comandos de inicialização do banco

# Instalar dependências
echo "?? Instalando dependências..."
make install

# Construir projetos
echo "?? Construindo projetos..."
make build

echo "? Inicialização concluída!"
echo "?? Acesse: http://localhost:3000"
"""
        
        script_path = "init.sh"
        
        try:
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(script_content)
            
            if os.name != 'nt':
                os.chmod(script_path, 0o755)
            
            return script_path
        except Exception as e:
            self.log_error(f"Erro ao criar script de inicialização: {e}")
            return None
    
    async def _create_dev_script(self, backend_result: Dict[str, Any], 
                               frontend_result: Dict[str, Any]) -> Optional[str]:
        """Cria script de desenvolvimento."""
        script_content = """#!/bin/bash
echo "??? Iniciando ambiente de desenvolvimento..."

# Executar em paralelo
echo "?? Iniciando backend e frontend..."
make run-backend &
make run-frontend &

echo "? Ambiente de desenvolvimento iniciado!"
echo "?? Frontend: http://localhost:3000"
echo "?? Backend: http://localhost:5000"
echo "?? Swagger: http://localhost:5000/swagger"
"""
        
        script_path = "dev.sh"
        
        try:
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(script_content)
            
            if os.name != 'nt':
                os.chmod(script_path, 0o755)
            
            return script_path
        except Exception as e:
            self.log_error(f"Erro ao criar script de desenvolvimento: {e}")
            return None
    
    async def _create_deploy_script(self, backend_result: Dict[str, Any], 
                                  frontend_result: Dict[str, Any]) -> Optional[str]:
        """Cria script de deploy."""
        script_content = """#!/bin/bash
echo "?? Fazendo deploy da aplicação..."

# Build para produção
echo "?? Construindo para produção..."
make build

# Usar Docker Compose para deploy
echo "?? Iniciando containers..."
docker-compose up -d

echo "? Deploy concluído!"
echo "?? Aplicação disponível em: http://localhost:3000"
"""
        
        script_path = "deploy.sh"
        
        try:
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(script_content)
            
            if os.name != 'nt':
                os.chmod(script_path, 0o755)
            
            return script_path
        except Exception as e:
            self.log_error(f"Erro ao criar script de deploy: {e}")
            return None
