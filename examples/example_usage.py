"""
Exemplo de uso do sistema de geração de CRUD com agentes de IA.
Demonstra como utilizar os agentes para gerar CRUD completo.
"""

import asyncio
import sys
from pathlib import Path

# Adicionar o diretório raiz ao path
sys.path.append(str(Path(__file__).parent.parent))

from shared.models import DatabaseConnection, CRUDConfiguration, TableMetadata
from orchestrator_agent.orchestrator_agent import OrchestratorAgent


async def exemplo_basico():
    """Exemplo básico de geração de CRUD."""
    print("?? Exemplo Básico - Geração de CRUD")
    print("=" * 50)
    
    # Configuração de conexão com banco
    connection = DatabaseConnection(
        host="localhost",
        port=5432,
        database="exemplo_db",
        username="postgres",
        password="postgres"
    )
    
    # Nome da tabela para gerar CRUD
    table_name = "usuarios"
    
    # Configuração do CRUD
    crud_config = CRUDConfiguration(
        table_metadata=TableMetadata(name=table_name),
        enable_pagination=True,
        enable_filtering=True,
        enable_sorting=True,
        enable_search=True,
        api_version="v1"
    )
    
    # Criar orquestrador
    orchestrator = OrchestratorAgent()
    
    try:
        # Listar tabelas disponíveis
        print("?? Listando tabelas disponíveis...")
        tables = await orchestrator.list_available_tables(connection)
        print(f"Tabelas encontradas: {tables}")
        
        # Preview da tabela
        print(f"\n?? Analisando tabela '{table_name}'...")
        preview = await orchestrator.get_table_preview(connection, table_name)
        if preview["success"]:
            metadata = preview["table_metadata"]
            print(f"Campos: {len(metadata.fields)}")
            print(f"Chaves primárias: {metadata.primary_keys}")
        
        # Gerar CRUD completo
        print(f"\n?? Gerando CRUD para '{table_name}'...")
        result = await orchestrator.execute({
            "connection": connection,
            "table_name": table_name,
            "config": crud_config
        })
        
        if result["success"]:
            summary = result["summary"]
            print("? Geração concluída com sucesso!")
            print(f"Arquivos backend: {summary['backend_files']}")
            print(f"Arquivos frontend: {summary['frontend_files']}")
            print(f"Duração: {summary.get('duration_seconds', 0):.2f}s")
        else:
            print(f"? Erro na geração: {result.get('error')}")
            
    except Exception as e:
        print(f"? Erro: {e}")


async def exemplo_avancado():
    """Exemplo avançado com configurações personalizadas."""
    print("\n?? Exemplo Avançado - Configurações Personalizadas")
    print("=" * 60)
    
    # Configuração de conexão
    connection = DatabaseConnection(
        host="localhost",
        port=5432,
        database="sistema_vendas",
        username="postgres",
        password="postgres"
    )
    
    # Configuração avançada do CRUD
    crud_config = CRUDConfiguration(
        table_metadata=TableMetadata(name="produtos"),
        enable_pagination=True,
        enable_filtering=True,
        enable_sorting=True,
        enable_search=True,
        enable_export=True,
        enable_import=False,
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
                "message": "Nome do produto é obrigatório"
            }
        ]
    )
    
    orchestrator = OrchestratorAgent()
    
    try:
        # Verificar status dos agentes
        print("?? Status dos agentes:")
        status = orchestrator.get_agent_status()
        for agent_name, agent_status in status.items():
            print(f"  {agent_name}: {agent_status['status']}")
        
        # Gerar CRUD com configurações avançadas
        print(f"\n?? Gerando CRUD avançado para 'produtos'...")
        result = await orchestrator.execute({
            "connection": connection,
            "table_name": "produtos",
            "config": crud_config
        })
        
        if result["success"]:
            session = result["session"]
            print("? Geração avançada concluída!")
            
            # Mostrar detalhes da sessão
            print(f"Sessão: {session['session_id']}")
            print(f"Status: {session['status']}")
            print(f"Passos completados: {len(session['steps_completed'])}")
            
            # Mostrar arquivos gerados
            backend_files = session["results"].get("backend", {}).get("generated_files", [])
            frontend_files = session["results"].get("frontend", {}).get("generated_files", [])
            
            print(f"\n?? Arquivos Backend ({len(backend_files)}):")
            for file_path in backend_files[:5]:  # Mostrar apenas os primeiros 5
                print(f"  ? {file_path}")
            if len(backend_files) > 5:
                print(f"  ... e mais {len(backend_files) - 5} arquivos")
            
            print(f"\n?? Arquivos Frontend ({len(frontend_files)}):")
            for file_path in frontend_files[:5]:  # Mostrar apenas os primeiros 5
                print(f"  ? {file_path}")
            if len(frontend_files) > 5:
                print(f"  ... e mais {len(frontend_files) - 5} arquivos")
                
        else:
            print(f"? Erro na geração: {result.get('error')}")
            
    except Exception as e:
        print(f"? Erro: {e}")


async def exemplo_multiplas_tabelas():
    """Exemplo de geração de CRUD para múltiplas tabelas."""
    print("\n?? Exemplo Múltiplas Tabelas")
    print("=" * 40)
    
    connection = DatabaseConnection(
        host="localhost",
        port=5432,
        database="ecommerce",
        username="postgres",
        password="postgres"
    )
    
    # Lista de tabelas para gerar CRUD
    tabelas = ["clientes", "produtos", "pedidos", "itens_pedido"]
    
    orchestrator = OrchestratorAgent()
    
    try:
        # Listar tabelas disponíveis
        print("?? Tabelas disponíveis no banco:")
        available_tables = await orchestrator.list_available_tables(connection)
        print(f"  {available_tables}")
        
        # Gerar CRUD para cada tabela
        for tabela in tabelas:
            if tabela in available_tables:
                print(f"\n?? Gerando CRUD para '{tabela}'...")
                
                crud_config = CRUDConfiguration(
                    table_metadata=TableMetadata(name=tabela),
                    enable_pagination=True,
                    enable_filtering=True,
                    enable_sorting=True,
                    enable_search=True
                )
                
                result = await orchestrator.execute({
                    "connection": connection,
                    "table_name": tabela,
                    "config": crud_config
                })
                
                if result["success"]:
                    summary = result["summary"]
                    print(f"  ? {tabela}: {summary['backend_files']} backend + {summary['frontend_files']} frontend")
                else:
                    print(f"  ? {tabela}: {result.get('error')}")
            else:
                print(f"  ??  Tabela '{tabela}' não encontrada no banco")
                
    except Exception as e:
        print(f"? Erro: {e}")


async def main():
    """Executa todos os exemplos."""
    print("?? Sistema de Geração de CRUD com Agentes de IA")
    print("=" * 60)
    
    # Executar exemplos
    await exemplo_basico()
    await exemplo_avancado()
    await exemplo_multiplas_tabelas()
    
    print("\n? Todos os exemplos executados!")


if __name__ == "__main__":
    asyncio.run(main())
