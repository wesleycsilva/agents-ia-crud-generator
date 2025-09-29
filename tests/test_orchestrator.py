"""
Testes para o OrchestratorAgent.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from shared.models import DatabaseConnection, TableMetadata, CRUDConfiguration
from orchestrator_agent.orchestrator_agent import OrchestratorAgent


class TestOrchestratorAgent:
    """Testes para o OrchestratorAgent."""
    
    @pytest.fixture
    def agent(self):
        """Cria instância do agente para testes."""
        return OrchestratorAgent()
    
    @pytest.fixture
    def mock_connection(self):
        """Cria mock de conexão com banco."""
        return DatabaseConnection(
            host="localhost",
            port=5432,
            database="test_db",
            username="test_user",
            password="test_pass"
        )
    
    @pytest.fixture
    def sample_table_metadata(self):
        """Cria metadados de tabela de exemplo."""
        from shared.models import TableField, DataType
        
        fields = [
            TableField(
                name="id",
                data_type=DataType.INTEGER,
                is_nullable=False,
                is_primary_key=True
            ),
            TableField(
                name="nome",
                data_type=DataType.STRING,
                is_nullable=False,
                max_length=100
            )
        ]
        
        return TableMetadata(
            name="usuarios",
            schema="public",
            fields=fields,
            primary_keys=["id"],
            foreign_keys=[]
        )
    
    @pytest.fixture
    def sample_crud_config(self, sample_table_metadata):
        """Cria configuração de CRUD de exemplo."""
        return CRUDConfiguration(
            table_metadata=sample_table_metadata,
            enable_pagination=True,
            enable_filtering=True,
            enable_sorting=True,
            enable_search=True
        )
    
    def test_agent_initialization(self, agent):
        """Testa inicialização do agente."""
        assert agent.name == "Orchestrator"
        assert agent.status == "idle"
        assert agent.generation_session is None
        assert agent.database_analyzer is not None
        assert agent.backend_generator is not None
        assert agent.frontend_generator is not None
    
    def test_validate_input_success(self, agent, mock_connection):
        """Testa validação de entrada com dados válidos."""
        input_data = {
            "connection": mock_connection,
            "table_name": "usuarios"
        }
        
        assert agent.validate_input(input_data) is True
    
    def test_validate_input_missing_connection(self, agent):
        """Testa validação de entrada sem conexão."""
        input_data = {
            "table_name": "usuarios"
        }
        
        assert agent.validate_input(input_data) is False
    
    def test_validate_input_missing_table_name(self, agent, mock_connection):
        """Testa validação de entrada sem nome da tabela."""
        input_data = {
            "connection": mock_connection
        }
        
        assert agent.validate_input(input_data) is False
    
    @pytest.mark.asyncio
    async def test_execute_success(self, agent, mock_connection, sample_table_metadata, sample_crud_config):
        """Testa execução bem-sucedida do orquestrador."""
        # Mock dos agentes
        agent.database_analyzer.execute = AsyncMock(return_value={
            "success": True,
            "table_metadata": sample_table_metadata,
            "structured_json": {}
        })
        
        agent.backend_generator.execute = AsyncMock(return_value={
            "success": True,
            "generated_files": ["file1.cs", "file2.cs"],
            "project_structure": {}
        })
        
        agent.frontend_generator.execute = AsyncMock(return_value={
            "success": True,
            "generated_files": ["file1.vue", "file2.vue"],
            "project_structure": {}
        })
        
        input_data = {
            "connection": mock_connection,
            "table_name": "usuarios",
            "config": sample_crud_config
        }
        
        result = await agent.execute(input_data)
        
        assert result["success"] is True
        assert "session" in result
        assert "summary" in result
        assert result["session"]["status"] == "completed"
        assert len(result["session"]["steps_completed"]) == 4
    
    @pytest.mark.asyncio
    async def test_execute_database_analysis_error(self, agent, mock_connection, sample_crud_config):
        """Testa execução com erro na análise do banco."""
        agent.database_analyzer.execute = AsyncMock(return_value={
            "success": False,
            "error": "Database connection failed"
        })
        
        input_data = {
            "connection": mock_connection,
            "table_name": "usuarios",
            "config": sample_crud_config
        }
        
        result = await agent.execute(input_data)
        
        assert result["success"] is False
        assert "Database connection failed" in result["error"]
    
    @pytest.mark.asyncio
    async def test_execute_backend_generation_error(self, agent, mock_connection, sample_table_metadata, sample_crud_config):
        """Testa execução com erro na geração do backend."""
        agent.database_analyzer.execute = AsyncMock(return_value={
            "success": True,
            "table_metadata": sample_table_metadata,
            "structured_json": {}
        })
        
        agent.backend_generator.execute = AsyncMock(return_value={
            "success": False,
            "error": "Backend generation failed"
        })
        
        input_data = {
            "connection": mock_connection,
            "table_name": "usuarios",
            "config": sample_crud_config
        }
        
        result = await agent.execute(input_data)
        
        assert result["success"] is False
        assert "Backend generation failed" in result["error"]
    
    @pytest.mark.asyncio
    async def test_execute_frontend_generation_error(self, agent, mock_connection, sample_table_metadata, sample_crud_config):
        """Testa execução com erro na geração do frontend."""
        agent.database_analyzer.execute = AsyncMock(return_value={
            "success": True,
            "table_metadata": sample_table_metadata,
            "structured_json": {}
        })
        
        agent.backend_generator.execute = AsyncMock(return_value={
            "success": True,
            "generated_files": ["file1.cs"],
            "project_structure": {}
        })
        
        agent.frontend_generator.execute = AsyncMock(return_value={
            "success": False,
            "error": "Frontend generation failed"
        })
        
        input_data = {
            "connection": mock_connection,
            "table_name": "usuarios",
            "config": sample_crud_config
        }
        
        result = await agent.execute(input_data)
        
        assert result["success"] is False
        assert "Frontend generation failed" in result["error"]
    
    @pytest.mark.asyncio
    async def test_list_available_tables(self, agent, mock_connection):
        """Testa listagem de tabelas disponíveis."""
        agent.database_analyzer.list_tables = AsyncMock(return_value=["usuarios", "produtos", "pedidos"])
        
        tables = await agent.list_available_tables(mock_connection)
        
        assert len(tables) == 3
        assert "usuarios" in tables
        assert "produtos" in tables
        assert "pedidos" in tables
    
    @pytest.mark.asyncio
    async def test_get_table_preview(self, agent, mock_connection, sample_table_metadata):
        """Testa obtenção de preview de tabela."""
        agent.database_analyzer.execute = AsyncMock(return_value={
            "success": True,
            "table_metadata": sample_table_metadata,
            "structured_json": {"table": {"name": "usuarios"}}
        })
        
        result = await agent.get_table_preview(mock_connection, "usuarios")
        
        assert result["success"] is True
        assert "table_metadata" in result
        assert "structured_json" in result
        assert result["table_metadata"].name == "usuarios"
    
    def test_get_session_status(self, agent):
        """Testa obtenção de status da sessão."""
        # Sem sessão ativa
        assert agent.get_session_status() is None
        
        # Com sessão ativa
        agent.generation_session = {
            "session_id": "test_session",
            "status": "running"
        }
        
        status = agent.get_session_status()
        assert status["session_id"] == "test_session"
        assert status["status"] == "running"
    
    def test_get_agent_status(self, agent):
        """Testa obtenção de status de todos os agentes."""
        status = agent.get_agent_status()
        
        assert "orchestrator" in status
        assert "database_analyzer" in status
        assert "backend_generator" in status
        assert "frontend_generator" in status
        
        for agent_name, agent_status in status.items():
            assert "name" in agent_status
            assert "status" in agent_status
    
    @pytest.mark.asyncio
    async def test_validate_generation_success(self, agent):
        """Testa validação de geração bem-sucedida."""
        backend_result = {
            "success": True,
            "generated_files": ["file1.cs", "file2.cs"]
        }
        
        frontend_result = {
            "success": True,
            "generated_files": ["file1.vue", "file2.vue"]
        }
        
        validation = await agent._validate_generation(backend_result, frontend_result)
        
        assert validation["backend_valid"] is True
        assert validation["frontend_valid"] is True
        assert validation["validation_passed"] is True
        assert validation["backend_files_count"] == 2
        assert validation["frontend_files_count"] == 2
        assert validation["total_files"] == 4
    
    @pytest.mark.asyncio
    async def test_validate_generation_failure(self, agent):
        """Testa validação de geração com falha."""
        backend_result = {
            "success": False,
            "generated_files": []
        }
        
        frontend_result = {
            "success": True,
            "generated_files": ["file1.vue"]
        }
        
        validation = await agent._validate_generation(backend_result, frontend_result)
        
        assert validation["backend_valid"] is False
        assert validation["frontend_valid"] is True
        assert validation["validation_passed"] is False
        assert validation["backend_files_count"] == 0
        assert validation["frontend_files_count"] == 1
        assert validation["total_files"] == 1
    
    def test_generate_summary(self, agent):
        """Testa geração de resumo da sessão."""
        # Sem sessão
        summary = agent._generate_summary()
        assert summary == {}
        
        # Com sessão
        from datetime import datetime
        agent.generation_session = {
            "session_id": "test_session",
            "status": "completed",
            "started_at": datetime.now(),
            "completed_at": datetime.now(),
            "steps_completed": ["step1", "step2"],
            "results": {
                "backend": {"generated_files": ["file1.cs"]},
                "frontend": {"generated_files": ["file1.vue"]}
            }
        }
        
        summary = agent._generate_summary()
        assert summary["session_id"] == "test_session"
        assert summary["status"] == "completed"
        assert summary["steps_completed"] == 2
        assert summary["total_steps"] == 4
        assert summary["backend_files"] == 1
        assert summary["frontend_files"] == 1
