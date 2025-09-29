"""
Testes para o DatabaseAnalyzerAgent.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from shared.models import DatabaseConnection, TableMetadata, TableField, DataType
from database_analyzer.database_analyzer_agent import DatabaseAnalyzerAgent


class TestDatabaseAnalyzerAgent:
    """Testes para o DatabaseAnalyzerAgent."""
    
    @pytest.fixture
    def agent(self):
        """Cria instância do agente para testes."""
        return DatabaseAnalyzerAgent()
    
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
            ),
            TableField(
                name="email",
                data_type=DataType.STRING,
                is_nullable=False,
                max_length=255
            ),
            TableField(
                name="data_criacao",
                data_type=DataType.DATETIME,
                is_nullable=False
            )
        ]
        
        return TableMetadata(
            name="usuarios",
            schema="public",
            fields=fields,
            primary_keys=["id"],
            foreign_keys=[],
            row_count=100
        )
    
    def test_agent_initialization(self, agent):
        """Testa inicialização do agente."""
        assert agent.name == "DatabaseAnalyzer"
        assert agent.status == "idle"
        assert agent.connection_pool is None
    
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
    
    def test_validate_input_invalid_connection(self, agent):
        """Testa validação de entrada com conexão inválida."""
        input_data = {
            "connection": {"invalid": "connection"},
            "table_name": "usuarios"
        }
        
        assert agent.validate_input(input_data) is False
    
    @pytest.mark.asyncio
    async def test_execute_success(self, agent, mock_connection, sample_table_metadata):
        """Testa execução bem-sucedida do agente."""
        # Mock da conexão
        agent._connect_to_database = AsyncMock()
        agent._analyze_table = AsyncMock(return_value=sample_table_metadata)
        agent._close_connection = AsyncMock()
        
        input_data = {
            "connection": mock_connection,
            "table_name": "usuarios"
        }
        
        result = await agent.execute(input_data)
        
        assert result["success"] is True
        assert "table_metadata" in result
        assert "structured_json" in result
        assert result["table_metadata"].name == "usuarios"
    
    @pytest.mark.asyncio
    async def test_execute_validation_error(self, agent, mock_connection):
        """Testa execução com erro de validação."""
        input_data = {
            "connection": mock_connection
            # Missing table_name
        }
        
        result = await agent.execute(input_data)
        
        assert result["success"] is False
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_execute_database_error(self, agent, mock_connection):
        """Testa execução com erro de banco de dados."""
        agent._connect_to_database = AsyncMock(side_effect=Exception("Connection failed"))
        agent._close_connection = AsyncMock()
        
        input_data = {
            "connection": mock_connection,
            "table_name": "usuarios"
        }
        
        result = await agent.execute(input_data)
        
        assert result["success"] is False
        assert "Connection failed" in result["error"]
    
    def test_map_postgres_type(self, agent):
        """Testa mapeamento de tipos PostgreSQL."""
        assert agent._map_postgres_type("character varying", "varchar") == DataType.STRING
        assert agent._map_postgres_type("integer", "int4") == DataType.INTEGER
        assert agent._map_postgres_type("boolean", "bool") == DataType.BOOLEAN
        assert agent._map_postgres_type("timestamp", "timestamp") == DataType.DATETIME
        assert agent._map_postgres_type("uuid", "uuid") == DataType.UUID
        assert agent._map_postgres_type("unknown_type", "unknown") == DataType.STRING
    
    def test_generate_structured_json(self, agent, sample_table_metadata):
        """Testa geração de JSON estruturado."""
        json_result = agent._generate_structured_json(sample_table_metadata)
        
        assert "table" in json_result
        assert "fields" in json_result
        assert "primary_keys" in json_result
        assert "foreign_keys" in json_result
        
        assert json_result["table"]["name"] == "usuarios"
        assert len(json_result["fields"]) == 4
        assert json_result["primary_keys"] == ["id"]
    
    @pytest.mark.asyncio
    async def test_list_tables_success(self, agent, mock_connection):
        """Testa listagem de tabelas com sucesso."""
        agent._connect_to_database = AsyncMock()
        agent._close_connection = AsyncMock()
        
        # Mock do pool de conexão
        mock_pool = AsyncMock()
        mock_conn = AsyncMock()
        mock_conn.fetch = AsyncMock(return_value=[
            {"tablename": "usuarios"},
            {"tablename": "produtos"},
            {"tablename": "pedidos"}
        ])
        mock_pool.acquire = AsyncMock(return_value=mock_conn)
        agent.connection_pool = mock_pool
        
        tables = await agent.list_tables(mock_connection)
        
        assert len(tables) == 3
        assert "usuarios" in tables
        assert "produtos" in tables
        assert "pedidos" in tables
    
    @pytest.mark.asyncio
    async def test_list_tables_error(self, agent, mock_connection):
        """Testa listagem de tabelas com erro."""
        agent._connect_to_database = AsyncMock(side_effect=Exception("Connection failed"))
        agent._close_connection = AsyncMock()
        
        with pytest.raises(Exception, match="Connection failed"):
            await agent.list_tables(mock_connection)
    
    def test_get_status(self, agent):
        """Testa obtenção de status do agente."""
        status = agent.get_status()
        
        assert "name" in status
        assert "status" in status
        assert "created_at" in status
        assert "config" in status
        assert status["name"] == "DatabaseAnalyzer"
    
    def test_set_status(self, agent):
        """Testa atualização de status do agente."""
        agent.set_status("processing")
        assert agent.status == "processing"
        
        agent.set_status("completed")
        assert agent.status == "completed"
