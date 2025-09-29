"""
Arquivo principal do sistema de geração de CRUD com agentes de IA.
Interface de linha de comando e API para interação com o sistema.
"""

import asyncio
import json
import argparse
from typing import Dict, Any, Optional
from pathlib import Path

from shared.models import DatabaseConnection, CRUDConfiguration, TableMetadata
from orchestrator_agent.orchestrator_agent import OrchestratorAgent
from config import get_config


class CRUDGeneratorCLI:
    """Interface de linha de comando para o gerador de CRUD."""
    
    def __init__(self):
        self.orchestrator = OrchestratorAgent()
        self.config = get_config()
    
    async def list_tables(self, connection: DatabaseConnection) -> None:
        """Lista tabelas disponíveis no banco."""
        try:
            print("?? Buscando tabelas disponíveis...")
            tables = await self.orchestrator.list_available_tables(connection)
            
            if not tables:
                print("? Nenhuma tabela encontrada no banco de dados.")
                return
            
            print(f"? Encontradas {len(tables)} tabelas:")
            for i, table in enumerate(tables, 1):
                print(f"  {i}. {table}")
                
        except Exception as e:
            print(f"? Erro ao listar tabelas: {e}")
    
    async def preview_table(self, connection: DatabaseConnection, table_name: str) -> None:
        """Mostra preview de uma tabela específica."""
        try:
            print(f"?? Analisando tabela '{table_name}'...")
            result = await self.orchestrator.get_table_preview(connection, table_name)
            
            if not result["success"]:
                print(f"? Erro ao analisar tabela: {result.get('error', 'Erro desconhecido')}")
                return
            
            table_metadata = result["table_metadata"]
            print(f"? Tabela '{table_name}' analisada com sucesso!")
            print(f"?? Campos encontrados: {len(table_metadata.fields)}")
            print(f"?? Chaves primárias: {', '.join(table_metadata.primary_keys)}")
            print(f"?? Chaves estrangeiras: {len(table_metadata.foreign_keys)}")
            
            print("\n?? Estrutura da tabela:")
            for field in table_metadata.fields:
                pk_marker = " ??" if field.is_primary_key else ""
                fk_marker = " ??" if field.is_foreign_key else ""
                nullable_marker = " ?" if not field.is_nullable else ""
                print(f"  ? {field.name} ({field.data_type.value}){pk_marker}{fk_marker}{nullable_marker}")
                
        except Exception as e:
            print(f"? Erro ao analisar tabela: {e}")
    
    async def generate_crud(self, connection: DatabaseConnection, table_name: str, 
                          crud_config: Optional[CRUDConfiguration] = None) -> None:
        """Gera CRUD completo para uma tabela."""
        try:
            print(f"?? Iniciando geração de CRUD para tabela '{table_name}'...")
            
            input_data = {
                "connection": connection,
                "table_name": table_name,
                "config": crud_config
            }
            
            result = await self.orchestrator.execute(input_data)
            
            if not result["success"]:
                print(f"? Erro na geração: {result.get('error', 'Erro desconhecido')}")
                return
            
            session = result["session"]
            summary = result["summary"]
            
            print("? Geração de CRUD concluída com sucesso!")
            print(f"?? Sessão: {summary['session_id']}")
            print(f"??  Duração: {summary.get('duration_seconds', 0):.2f} segundos")
            print(f"?? Arquivos backend: {summary['backend_files']}")
            print(f"?? Arquivos frontend: {summary['frontend_files']}")
            print(f"?? Total de arquivos: {summary['backend_files'] + summary['frontend_files']}")
            
            # Mostrar arquivos gerados
            backend_files = session["results"].get("backend", {}).get("generated_files", [])
            frontend_files = session["results"].get("frontend", {}).get("generated_files", [])
            
            if backend_files:
                print("\n?? Arquivos Backend gerados:")
                for file_path in backend_files:
                    print(f"  ? {file_path}")
            
            if frontend_files:
                print("\n?? Arquivos Frontend gerados:")
                for file_path in frontend_files:
                    print(f"  ? {file_path}")
                    
        except Exception as e:
            print(f"? Erro na geração de CRUD: {e}")
    
    async def interactive_mode(self) -> None:
        """Modo interativo para geração de CRUD."""
        print("?? Modo Interativo - Gerador de CRUD")
        print("=" * 50)
        
        # Configuração de conexão
        print("\n?? Configuração do Banco de Dados:")
        host = input("Host (localhost): ").strip() or "localhost"
        port = input("Porta (5432): ").strip() or "5432"
        database = input("Nome do banco: ").strip()
        username = input("Usuário: ").strip()
        password = input("Senha: ").strip()
        
        if not all([database, username, password]):
            print("? Configurações de banco incompletas.")
            return
        
        connection = DatabaseConnection(
            host=host,
            port=int(port),
            database=database,
            username=username,
            password=password
        )
        
        # Listar tabelas
        await self.list_tables(connection)
        
        # Selecionar tabela
        table_name = input("\n?? Digite o nome da tabela: ").strip()
        if not table_name:
            print("? Nome da tabela é obrigatório.")
            return
        
        # Preview da tabela
        await self.preview_table(connection, table_name)
        
        # Configurações do CRUD
        print("\n??  Configurações do CRUD:")
        enable_pagination = input("Habilitar paginação? (s/N): ").strip().lower() == 's'
        enable_filtering = input("Habilitar filtros? (s/N): ").strip().lower() == 's'
        enable_sorting = input("Habilitar ordenação? (s/N): ").strip().lower() == 's'
        enable_search = input("Habilitar busca? (s/N): ").strip().lower() == 's'
        
        # Criar configuração
        crud_config = CRUDConfiguration(
            table_metadata=TableMetadata(name=table_name),  # Será substituído pela análise
            enable_pagination=enable_pagination,
            enable_filtering=enable_filtering,
            enable_sorting=enable_sorting,
            enable_search=enable_search
        )
        
        # Confirmar geração
        confirm = input(f"\n?? Gerar CRUD para '{table_name}'? (s/N): ").strip().lower()
        if confirm == 's':
            await self.generate_crud(connection, table_name, crud_config)
        else:
            print("? Geração cancelada.")


def create_connection_from_args(args) -> DatabaseConnection:
    """Cria configuração de conexão a partir dos argumentos da linha de comando."""
    return DatabaseConnection(
        host=args.host,
        port=args.port,
        database=args.database,
        username=args.username,
        password=args.password,
        schema=args.schema
    )


def create_crud_config_from_args(args) -> CRUDConfiguration:
    """Cria configuração de CRUD a partir dos argumentos da linha de comando."""
    return CRUDConfiguration(
        table_metadata=TableMetadata(name=args.table),
        enable_pagination=args.pagination,
        enable_filtering=args.filtering,
        enable_sorting=args.sorting,
        enable_search=args.search,
        api_version=args.api_version
    )


async def main():
    """Função principal."""
    parser = argparse.ArgumentParser(description="Gerador de CRUD com Agentes de IA")
    
    # Argumentos de conexão
    parser.add_argument("--host", default="localhost", help="Host do banco de dados")
    parser.add_argument("--port", type=int, default=5432, help="Porta do banco de dados")
    parser.add_argument("--database", help="Nome do banco de dados")
    parser.add_argument("--username", help="Usuário do banco de dados")
    parser.add_argument("--password", help="Senha do banco de dados")
    parser.add_argument("--schema", default="public", help="Schema do banco de dados")
    
    # Argumentos de geração
    parser.add_argument("--table", help="Nome da tabela para gerar CRUD")
    parser.add_argument("--api-version", default="v1", help="Versão da API")
    parser.add_argument("--pagination", action="store_true", help="Habilitar paginação")
    parser.add_argument("--filtering", action="store_true", help="Habilitar filtros")
    parser.add_argument("--sorting", action="store_true", help="Habilitar ordenação")
    parser.add_argument("--search", action="store_true", help="Habilitar busca")
    
    # Comandos
    parser.add_argument("--list-tables", action="store_true", help="Listar tabelas disponíveis")
    parser.add_argument("--preview", help="Preview de uma tabela específica")
    parser.add_argument("--interactive", action="store_true", help="Modo interativo")
    
    args = parser.parse_args()
    
    cli = CRUDGeneratorCLI()
    
    try:
        if args.interactive:
            await cli.interactive_mode()
        elif args.list_tables:
            if not all([args.database, args.username, args.password]):
                print("? --database, --username e --password são obrigatórios para listar tabelas")
                return
            connection = create_connection_from_args(args)
            await cli.list_tables(connection)
        elif args.preview:
            if not all([args.database, args.username, args.password]):
                print("? --database, --username e --password são obrigatórios para preview")
                return
            connection = create_connection_from_args(args)
            await cli.preview_table(connection, args.preview)
        elif args.table:
            if not all([args.database, args.username, args.password]):
                print("? --database, --username e --password são obrigatórios para gerar CRUD")
                return
            connection = create_connection_from_args(args)
            crud_config = create_crud_config_from_args(args)
            await cli.generate_crud(connection, args.table, crud_config)
        else:
            parser.print_help()
            
    except KeyboardInterrupt:
        print("\n? Operação cancelada pelo usuário.")
    except Exception as e:
        print(f"? Erro inesperado: {e}")


if __name__ == "__main__":
    asyncio.run(main())
