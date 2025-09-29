"""
Agente responsável pela geração de código backend em C#/.NET Core.
Implementa Clean Architecture com DDD, criando Controllers, Services, Repositories, etc.
"""

import os
import json
from typing import Dict, Any, List, Optional
from pathlib import Path
from shared.base_agent import BaseAgent
from shared.models import (
    TableMetadata, TableField, DataType, CRUDConfiguration, 
    GenerationResult, ProjectStructure
)


class BackendGeneratorAgent(BaseAgent):
    """
    Agente especializado na geração de código backend C#/.NET Core.
    Implementa Clean Architecture com DDD e gera todos os componentes necessários.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("BackendGenerator", config)
        self.templates_path = Path("backend_templates")
        self.output_path = Path("generated_backend")
        
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executa a geração do código backend.
        
        Args:
            input_data: Deve conter 'table_metadata' (TableMetadata) e 'config' (CRUDConfiguration)
            
        Returns:
            Dicionário com resultado da geração e arquivos criados
        """
        try:
            self.set_status("generating")
            
            if not self.validate_input(input_data):
                raise ValueError("Dados de entrada inválidos")
            
            table_metadata = input_data['table_metadata']
            crud_config = input_data.get('config', CRUDConfiguration(table_metadata))
            
            # Criar estrutura do projeto
            project_structure = await self._create_project_structure(table_metadata, crud_config)
            
            # Gerar arquivos
            generated_files = await self._generate_files(project_structure, table_metadata, crud_config)
            
            self.set_status("completed")
            
            return {
                "success": True,
                "generated_files": generated_files,
                "project_structure": project_structure,
                "message": f"Backend gerado com sucesso para a tabela '{table_metadata.name}'"
            }
            
        except Exception as e:
            self.log_error(f"Erro durante geração do backend", e)
            self.set_status("error")
            return {
                "success": False,
                "error": str(e),
                "message": "Falha na geração do backend"
            }
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Valida os dados de entrada para geração."""
        required_fields = ['table_metadata']
        
        for field in required_fields:
            if field not in input_data:
                self.log_error(f"Campo obrigatório '{field}' não encontrado")
                return False
        
        return True
    
    async def _create_project_structure(self, table_metadata: TableMetadata, 
                                      crud_config: CRUDConfiguration) -> ProjectStructure:
        """Cria a estrutura base do projeto backend."""
        project_name = f"{table_metadata.name.title()}API"
        
        structure = ProjectStructure(
            project_type="backend",
            project_name=project_name,
            base_path=str(self.output_path / project_name),
            dependencies=[
                "Microsoft.EntityFrameworkCore",
                "Microsoft.EntityFrameworkCore.Design",
                "Npgsql.EntityFrameworkCore.PostgreSQL",
                "Microsoft.AspNetCore.OpenApi",
                "Swashbuckle.AspNetCore",
                "AutoMapper",
                "FluentValidation",
                "Microsoft.AspNetCore.Authentication.JwtBearer"
            ]
        )
        
        return structure
    
    async def _generate_files(self, project_structure: ProjectStructure, 
                            table_metadata: TableMetadata, 
                            crud_config: CRUDConfiguration) -> List[str]:
        """Gera todos os arquivos necessários para o backend."""
        generated_files = []
        
        # Criar diretório do projeto
        project_path = Path(project_structure.base_path)
        project_path.mkdir(parents=True, exist_ok=True)
        
        # Gerar arquivos de configuração
        generated_files.extend(await self._generate_config_files(project_path, project_structure))
        
        # Gerar entidade
        generated_files.append(await self._generate_entity(project_path, table_metadata))
        
        # Gerar DTOs
        generated_files.extend(await self._generate_dtos(project_path, table_metadata))
        
        # Gerar Repository
        generated_files.append(await self._generate_repository(project_path, table_metadata))
        
        # Gerar Service
        generated_files.append(await self._generate_service(project_path, table_metadata, crud_config))
        
        # Gerar Controller
        generated_files.append(await self._generate_controller(project_path, table_metadata, crud_config))
        
        # Gerar DbContext
        generated_files.append(await self._generate_dbcontext(project_path, table_metadata))
        
        # Gerar Migration
        generated_files.append(await self._generate_migration(project_path, table_metadata))
        
        # Gerar Program.cs
        generated_files.append(await self._generate_program(project_path, project_structure))
        
        return generated_files
    
    async def _generate_config_files(self, project_path: Path, 
                                   project_structure: ProjectStructure) -> List[str]:
        """Gera arquivos de configuração do projeto."""
        generated_files = []
        
        # .csproj
        csproj_content = self._generate_csproj_content(project_structure)
        csproj_path = project_path / f"{project_structure.project_name}.csproj"
        csproj_path.write_text(csproj_content, encoding='utf-8')
        generated_files.append(str(csproj_path))
        
        # appsettings.json
        appsettings_content = self._generate_appsettings_content()
        appsettings_path = project_path / "appsettings.json"
        appsettings_path.write_text(json.dumps(appsettings_content, indent=2), encoding='utf-8')
        generated_files.append(str(appsettings_path))
        
        return generated_files
    
    def _generate_csproj_content(self, project_structure: ProjectStructure) -> str:
        """Gera conteúdo do arquivo .csproj."""
        dependencies_xml = "\n".join([
            f'    <PackageReference Include="{dep}" Version="latest" />'
            for dep in project_structure.dependencies
        ])
        
        return f"""<Project Sdk="Microsoft.NET.Sdk.Web">

  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>

  <ItemGroup>
{dependencies_xml}
  </ItemGroup>

</Project>"""
    
    def _generate_appsettings_content(self) -> Dict[str, Any]:
        """Gera conteúdo do appsettings.json."""
        return {
            "ConnectionStrings": {
                "DefaultConnection": "Host=localhost;Database=YourDatabase;Username=postgres;Password=yourpassword"
            },
            "Logging": {
                "LogLevel": {
                    "Default": "Information",
                    "Microsoft.AspNetCore": "Warning"
                }
            },
            "AllowedHosts": "*"
        }
    
    async def _generate_entity(self, project_path: Path, table_metadata: TableMetadata) -> str:
        """Gera a entidade principal."""
        entity_content = self._generate_entity_content(table_metadata)
        
        entities_path = project_path / "Entities"
        entities_path.mkdir(exist_ok=True)
        
        entity_file = entities_path / f"{table_metadata.name.title()}.cs"
        entity_file.write_text(entity_content, encoding='utf-8')
        
        return str(entity_file)
    
    def _generate_entity_content(self, table_metadata: TableMetadata) -> str:
        """Gera o conteúdo da entidade."""
        class_name = table_metadata.name.title()
        properties = []
        
        for field in table_metadata.fields:
            csharp_type = self._map_to_csharp_type(field.data_type)
            nullable = "?" if field.is_nullable and not field.is_primary_key else ""
            
            property_code = f"""    public {csharp_type}{nullable} {field.name.title()} {{ get; set; }}"""
            properties.append(property_code)
        
        properties_str = "\n".join(properties)
        
        return f"""using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace {class_name}API.Entities
{{
    [Table("{table_metadata.name}")]
    public class {class_name}
    {{
{properties_str}
    }}
}}"""
    
    def _map_to_csharp_type(self, data_type: DataType) -> str:
        """Mapeia tipos do sistema para tipos C#."""
        type_mapping = {
            DataType.STRING: "string",
            DataType.INTEGER: "int",
            DataType.DECIMAL: "decimal",
            DataType.BOOLEAN: "bool",
            DataType.DATE: "DateTime",
            DataType.DATETIME: "DateTime",
            DataType.TEXT: "string",
            DataType.UUID: "Guid",
            DataType.JSON: "string"
        }
        
        return type_mapping.get(data_type, "string")
    
    async def _generate_dtos(self, project_path: Path, table_metadata: TableMetadata) -> List[str]:
        """Gera DTOs para request e response."""
        generated_files = []
        
        # Request DTO
        request_dto_content = self._generate_request_dto_content(table_metadata)
        dtos_path = project_path / "DTOs"
        dtos_path.mkdir(exist_ok=True)
        
        request_dto_file = dtos_path / f"{table_metadata.name.title()}RequestDto.cs"
        request_dto_file.write_text(request_dto_content, encoding='utf-8')
        generated_files.append(str(request_dto_file))
        
        # Response DTO
        response_dto_content = self._generate_response_dto_content(table_metadata)
        response_dto_file = dtos_path / f"{table_metadata.name.title()}ResponseDto.cs"
        response_dto_file.write_text(response_dto_content, encoding='utf-8')
        generated_files.append(str(response_dto_file))
        
        return generated_files
    
    def _generate_request_dto_content(self, table_metadata: TableMetadata) -> str:
        """Gera conteúdo do DTO de request."""
        class_name = table_metadata.name.title()
        properties = []
        
        for field in table_metadata.fields:
            if field.is_primary_key and field.data_type == DataType.INTEGER:
                continue  # Pular ID auto-incremento no request
            
            csharp_type = self._map_to_csharp_type(field.data_type)
            nullable = "?" if field.is_nullable else ""
            
            property_code = f"""    public {csharp_type}{nullable} {field.name.title()} {{ get; set; }}"""
            properties.append(property_code)
        
        properties_str = "\n".join(properties)
        
        return f"""using System.ComponentModel.DataAnnotations;

namespace {class_name}API.DTOs
{{
    public class {class_name}RequestDto
    {{
{properties_str}
    }}
}}"""
    
    def _generate_response_dto_content(self, table_metadata: TableMetadata) -> str:
        """Gera conteúdo do DTO de response."""
        class_name = table_metadata.name.title()
        properties = []
        
        for field in table_metadata.fields:
            csharp_type = self._map_to_csharp_type(field.data_type)
            nullable = "?" if field.is_nullable else ""
            
            property_code = f"""    public {csharp_type}{nullable} {field.name.title()} {{ get; set; }}"""
            properties.append(property_code)
        
        properties_str = "\n".join(properties)
        
        return f"""namespace {class_name}API.DTOs
{{
    public class {class_name}ResponseDto
    {{
{properties_str}
    }}
}}"""
    
    async def _generate_repository(self, project_path: Path, table_metadata: TableMetadata) -> str:
        """Gera o repositório."""
        repository_content = self._generate_repository_content(table_metadata)
        
        repositories_path = project_path / "Repositories"
        repositories_path.mkdir(exist_ok=True)
        
        repository_file = repositories_path / f"I{table_metadata.name.title()}Repository.cs"
        repository_file.write_text(repository_content, encoding='utf-8')
        
        return str(repository_file)
    
    def _generate_repository_content(self, table_metadata: TableMetadata) -> str:
        """Gera conteúdo do repositório."""
        class_name = table_metadata.name.title()
        entity_name = class_name
        
        return f"""using {class_name}API.Entities;
using Microsoft.EntityFrameworkCore;

namespace {class_name}API.Repositories
{{
    public interface I{class_name}Repository
    {{
        Task<IEnumerable<{entity_name}>> GetAllAsync();
        Task<{entity_name}?> GetByIdAsync(int id);
        Task<{entity_name}> CreateAsync({entity_name} entity);
        Task<{entity_name}> UpdateAsync({entity_name} entity);
        Task<bool> DeleteAsync(int id);
        Task<bool> ExistsAsync(int id);
    }}
}}"""
    
    async def _generate_service(self, project_path: Path, table_metadata: TableMetadata, 
                              crud_config: CRUDConfiguration) -> str:
        """Gera o serviço."""
        service_content = self._generate_service_content(table_metadata, crud_config)
        
        services_path = project_path / "Services"
        services_path.mkdir(exist_ok=True)
        
        service_file = services_path / f"{table_metadata.name.title()}Service.cs"
        service_file.write_text(service_content, encoding='utf-8')
        
        return str(service_file)
    
    def _generate_service_content(self, table_metadata: TableMetadata, 
                                crud_config: CRUDConfiguration) -> str:
        """Gera conteúdo do serviço."""
        class_name = table_metadata.name.title()
        entity_name = class_name
        
        return f"""using {class_name}API.Entities;
using {class_name}API.Repositories;
using {class_name}API.DTOs;

namespace {class_name}API.Services
{{
    public class {class_name}Service
    {{
        private readonly I{class_name}Repository _repository;
        
        public {class_name}Service(I{class_name}Repository repository)
        {{
            _repository = repository;
        }}
        
        public async Task<IEnumerable<{entity_name}>> GetAllAsync()
        {{
            return await _repository.GetAllAsync();
        }}
        
        public async Task<{entity_name}?> GetByIdAsync(int id)
        {{
            return await _repository.GetByIdAsync(id);
        }}
        
        public async Task<{entity_name}> CreateAsync({entity_name} entity)
        {{
            return await _repository.CreateAsync(entity);
        }}
        
        public async Task<{entity_name}> UpdateAsync({entity_name} entity)
        {{
            return await _repository.UpdateAsync(entity);
        }}
        
        public async Task<bool> DeleteAsync(int id)
        {{
            return await _repository.DeleteAsync(id);
        }}
    }}
}}"""
    
    async def _generate_controller(self, project_path: Path, table_metadata: TableMetadata, 
                                 crud_config: CRUDConfiguration) -> str:
        """Gera o controller."""
        controller_content = self._generate_controller_content(table_metadata, crud_config)
        
        controllers_path = project_path / "Controllers"
        controllers_path.mkdir(exist_ok=True)
        
        controller_file = controllers_path / f"{table_metadata.name.title()}Controller.cs"
        controller_file.write_text(controller_content, encoding='utf-8')
        
        return str(controller_file)
    
    def _generate_controller_content(self, table_metadata: TableMetadata, 
                                   crud_config: CRUDConfiguration) -> str:
        """Gera conteúdo do controller."""
        class_name = table_metadata.name.title()
        entity_name = class_name
        route_name = table_metadata.name.lower()
        
        return f"""using Microsoft.AspNetCore.Mvc;
using {class_name}API.Services;
using {class_name}API.Entities;

namespace {class_name}API.Controllers
{{
    [ApiController]
    [Route("api/{crud_config.api_version}/[controller]")]
    public class {class_name}Controller : ControllerBase
    {{
        private readonly {class_name}Service _service;
        
        public {class_name}Controller({class_name}Service service)
        {{
            _service = service;
        }}
        
        [HttpGet]
        public async Task<ActionResult<IEnumerable<{entity_name}>>> GetAll()
        {{
            var items = await _service.GetAllAsync();
            return Ok(items);
        }}
        
        [HttpGet("{{id}}")]
        public async Task<ActionResult<{entity_name}>> GetById(int id)
        {{
            var item = await _service.GetByIdAsync(id);
            if (item == null)
                return NotFound();
                
            return Ok(item);
        }}
        
        [HttpPost]
        public async Task<ActionResult<{entity_name}>> Create({entity_name} entity)
        {{
            var createdItem = await _service.CreateAsync(entity);
            return CreatedAtAction(nameof(GetById), new {{ id = createdItem.Id }}, createdItem);
        }}
        
        [HttpPut("{{id}}")]
        public async Task<IActionResult> Update(int id, {entity_name} entity)
        {{
            if (id != entity.Id)
                return BadRequest();
                
            await _service.UpdateAsync(entity);
            return NoContent();
        }}
        
        [HttpDelete("{{id}}")]
        public async Task<IActionResult> Delete(int id)
        {{
            var result = await _service.DeleteAsync(id);
            if (!result)
                return NotFound();
                
            return NoContent();
        }}
    }}
}}"""
    
    async def _generate_dbcontext(self, project_path: Path, table_metadata: TableMetadata) -> str:
        """Gera o DbContext."""
        dbcontext_content = self._generate_dbcontext_content(table_metadata)
        
        data_path = project_path / "Data"
        data_path.mkdir(exist_ok=True)
        
        dbcontext_file = data_path / f"{table_metadata.name.title()}DbContext.cs"
        dbcontext_file.write_text(dbcontext_content, encoding='utf-8')
        
        return str(dbcontext_file)
    
    def _generate_dbcontext_content(self, table_metadata: TableMetadata) -> str:
        """Gera conteúdo do DbContext."""
        class_name = table_metadata.name.title()
        entity_name = class_name
        
        return f"""using Microsoft.EntityFrameworkCore;
using {class_name}API.Entities;

namespace {class_name}API.Data
{{
    public class {class_name}DbContext : DbContext
    {{
        public {class_name}DbContext(DbContextOptions<{class_name}DbContext> options) : base(options)
        {{
        }}
        
        public DbSet<{entity_name}> {entity_name}s {{ get; set; }}
        
        protected override void OnModelCreating(ModelBuilder modelBuilder)
        {{
            base.OnModelCreating(modelBuilder);
            
            // Configurações específicas da entidade podem ser adicionadas aqui
        }}
    }}
}}"""
    
    async def _generate_migration(self, project_path: Path, table_metadata: TableMetadata) -> str:
        """Gera arquivo de migration."""
        migration_content = self._generate_migration_content(table_metadata)
        
        migrations_path = project_path / "Migrations"
        migrations_path.mkdir(exist_ok=True)
        
        migration_file = migrations_path / f"Create{table_metadata.name.title()}Table.cs"
        migration_file.write_text(migration_content, encoding='utf-8')
        
        return str(migration_file)
    
    def _generate_migration_content(self, table_metadata: TableMetadata) -> str:
        """Gera conteúdo da migration."""
        class_name = table_metadata.name.title()
        table_name = table_metadata.name
        
        return f"""using Microsoft.EntityFrameworkCore.Migrations;

namespace {class_name}API.Migrations
{{
    public partial class Create{class_name}Table : Migration
    {{
        protected override void Up(MigrationBuilder migrationBuilder)
        {{
            migrationBuilder.CreateTable(
                name: "{table_name}",
                columns: table => new
                {{
                    // Colunas serão adicionadas aqui baseadas na estrutura da tabela
                }},
                constraints: table =>
                {{
                    // Constraints serão adicionadas aqui
                }});
        }}

        protected override void Down(MigrationBuilder migrationBuilder)
        {{
            migrationBuilder.DropTable(
                name: "{table_name}");
        }}
    }}
}}"""
    
    async def _generate_program(self, project_path: Path, project_structure: ProjectStructure) -> str:
        """Gera o arquivo Program.cs."""
        program_content = self._generate_program_content(project_structure)
        
        program_file = project_path / "Program.cs"
        program_file.write_text(program_content, encoding='utf-8')
        
        return str(program_file)
    
    def _generate_program_content(self, project_structure: ProjectStructure) -> str:
        """Gera conteúdo do Program.cs."""
        return f"""using Microsoft.EntityFrameworkCore;
using {project_structure.project_name}.Data;
using {project_structure.project_name}.Repositories;
using {project_structure.project_name}.Services;

var builder = WebApplication.CreateBuilder(args);

// Add services to the container.
builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

// Database
builder.Services.AddDbContext<{project_structure.project_name}DbContext>(options =>
    options.UseNpgsql(builder.Configuration.GetConnectionString("DefaultConnection")));

// Repositories and Services
builder.Services.AddScoped<I{project_structure.project_name}Repository, {project_structure.project_name}Repository>();
builder.Services.AddScoped<{project_structure.project_name}Service>();

var app = builder.Build();

// Configure the HTTP request pipeline.
if (app.Environment.IsDevelopment())
{{
    app.UseSwagger();
    app.UseSwaggerUI();
}}

app.UseHttpsRedirection();
app.UseAuthorization();
app.MapControllers();

app.Run();"""
