"""
Agente responsável pela análise e mapeamento de tabelas do banco de dados PostgreSQL.
Conecta ao banco, extrai metadados e retorna JSON estruturado com informações da tabela.
"""

import asyncio
import asyncpg
import json
from typing import Dict, Any, List, Optional
from shared.base_agent import BaseAgent
from shared.models import (
    TableMetadata, TableField, DataType, FieldConstraint, 
    DatabaseConnection, GenerationResult
)


class DatabaseAnalyzerAgent(BaseAgent):
    """
    Agente especializado em análise de banco de dados PostgreSQL.
    Extrai metadados de tabelas e gera JSON estruturado para outros agentes.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("DatabaseAnalyzer", config)
        self.connection_pool: Optional[asyncpg.Pool] = None
        
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executa a análise do banco de dados.
        
        Args:
            input_data: Deve conter 'connection' (DatabaseConnection) e 'table_name' (str)
            
        Returns:
            Dicionário com metadados da tabela e resultado da operação
        """
        try:
            self.set_status("analyzing")
            
            if not self.validate_input(input_data):
                raise ValueError("Dados de entrada inválidos")
            
            connection_config = input_data['connection']
            table_name = input_data['table_name']
            
            # Conectar ao banco
            await self._connect_to_database(connection_config)
            
            # Analisar tabela
            table_metadata = await self._analyze_table(table_name)
            
            # Gerar JSON estruturado
            json_result = self._generate_structured_json(table_metadata)
            
            self.set_status("completed")
            
            return {
                "success": True,
                "table_metadata": table_metadata,
                "structured_json": json_result,
                "message": f"Análise da tabela '{table_name}' concluída com sucesso"
            }
            
        except Exception as e:
            self.log_error(f"Erro durante análise do banco de dados", e)
            self.set_status("error")
            return {
                "success": False,
                "error": str(e),
                "message": "Falha na análise do banco de dados"
            }
        finally:
            await self._close_connection()
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Valida os dados de entrada para análise."""
        required_fields = ['connection', 'table_name']
        
        for field in required_fields:
            if field not in input_data:
                self.log_error(f"Campo obrigatório '{field}' não encontrado")
                return False
        
        # Validar configuração de conexão
        connection = input_data['connection']
        required_connection_fields = ['host', 'port', 'database', 'username', 'password']
        
        for field in required_connection_fields:
            if field not in connection:
                self.log_error(f"Campo obrigatório de conexão '{field}' não encontrado")
                return False
        
        return True
    
    async def _connect_to_database(self, connection_config: DatabaseConnection) -> None:
        """Estabelece conexão com o banco PostgreSQL."""
        try:
            connection_string = (
                f"postgresql://{connection_config.username}:{connection_config.password}"
                f"@{connection_config.host}:{connection_config.port}"
                f"/{connection_config.database}"
            )
            
            self.connection_pool = await asyncpg.create_pool(
                connection_string,
                min_size=1,
                max_size=5,
                command_timeout=connection_config.connection_timeout
            )
            
            self.log_info("Conexão com banco de dados estabelecida")
            
        except Exception as e:
            self.log_error("Falha ao conectar com banco de dados", e)
            raise
    
    async def _analyze_table(self, table_name: str) -> TableMetadata:
        """Analisa uma tabela específica e extrai seus metadados."""
        async with self.connection_pool.acquire() as conn:
            # Buscar informações básicas da tabela
            table_info = await conn.fetchrow("""
                SELECT 
                    schemaname,
                    tablename,
                    tableowner,
                    hasindexes,
                    hasrules,
                    hastriggers
                FROM pg_tables 
                WHERE tablename = $1 AND schemaname = 'public'
            """, table_name)
            
            if not table_info:
                raise ValueError(f"Tabela '{table_name}' não encontrada")
            
            # Buscar colunas da tabela
            columns_info = await conn.fetch("""
                SELECT 
                    c.column_name,
                    c.data_type,
                    c.is_nullable,
                    c.column_default,
                    c.character_maximum_length,
                    c.numeric_precision,
                    c.numeric_scale,
                    c.udt_name,
                    col_description(pgc.oid, c.ordinal_position) as description
                FROM information_schema.columns c
                JOIN pg_class pgc ON pgc.relname = c.table_name
                WHERE c.table_name = $1 AND c.table_schema = 'public'
                ORDER BY c.ordinal_position
            """, table_name)
            
            # Buscar chaves primárias
            primary_keys = await conn.fetch("""
                SELECT kcu.column_name
                FROM information_schema.table_constraints tc
                JOIN information_schema.key_column_usage kcu
                    ON tc.constraint_name = kcu.constraint_name
                WHERE tc.table_name = $1 
                    AND tc.constraint_type = 'PRIMARY KEY'
                    AND tc.table_schema = 'public'
            """, table_name)
            
            # Buscar chaves estrangeiras
            foreign_keys = await conn.fetch("""
                SELECT 
                    kcu.column_name,
                    ccu.table_name AS foreign_table_name,
                    ccu.column_name AS foreign_column_name
                FROM information_schema.table_constraints AS tc
                JOIN information_schema.key_column_usage AS kcu
                    ON tc.constraint_name = kcu.constraint_name
                JOIN information_schema.constraint_column_usage AS ccu
                    ON ccu.constraint_name = tc.constraint_name
                WHERE tc.constraint_type = 'FOREIGN KEY' 
                    AND tc.table_name = $1
                    AND tc.table_schema = 'public'
            """, table_name)
            
            # Buscar contagem de registros
            row_count = await conn.fetchval(f"SELECT COUNT(*) FROM {table_name}")
            
            # Processar campos
            fields = []
            for col in columns_info:
                field = TableField(
                    name=col['column_name'],
                    data_type=self._map_postgres_type(col['data_type'], col['udt_name']),
                    is_nullable=col['is_nullable'] == 'YES',
                    max_length=col['character_maximum_length'],
                    default_value=col['column_default'],
                    description=col['description']
                )
                fields.append(field)
            
            # Marcar chaves primárias
            pk_columns = [pk['column_name'] for pk in primary_keys]
            for field in fields:
                if field.name in pk_columns:
                    field.is_primary_key = True
                    field.constraints.append(FieldConstraint.PRIMARY_KEY)
            
            # Marcar chaves estrangeiras
            fk_mapping = {fk['column_name']: (fk['foreign_table_name'], fk['foreign_column_name']) 
                         for fk in foreign_keys}
            for field in fields:
                if field.name in fk_mapping:
                    field.is_foreign_key = True
                    field.foreign_table, field.foreign_field = fk_mapping[field.name]
                    field.constraints.append(FieldConstraint.FOREIGN_KEY)
            
            return TableMetadata(
                name=table_name,
                schema=table_info['schemaname'],
                fields=fields,
                primary_keys=pk_columns,
                foreign_keys=[{
                    'column': fk['column_name'],
                    'foreign_table': fk['foreign_table_name'],
                    'foreign_column': fk['foreign_column_name']
                } for fk in foreign_keys],
                row_count=row_count
            )
    
    def _map_postgres_type(self, data_type: str, udt_name: str) -> DataType:
        """Mapeia tipos do PostgreSQL para tipos do sistema."""
        type_mapping = {
            'character varying': DataType.STRING,
            'varchar': DataType.STRING,
            'character': DataType.STRING,
            'char': DataType.STRING,
            'text': DataType.TEXT,
            'integer': DataType.INTEGER,
            'bigint': DataType.INTEGER,
            'smallint': DataType.INTEGER,
            'numeric': DataType.DECIMAL,
            'decimal': DataType.DECIMAL,
            'real': DataType.DECIMAL,
            'double precision': DataType.DECIMAL,
            'boolean': DataType.BOOLEAN,
            'bool': DataType.BOOLEAN,
            'date': DataType.DATE,
            'timestamp': DataType.DATETIME,
            'timestamp with time zone': DataType.DATETIME,
            'timestamp without time zone': DataType.DATETIME,
            'uuid': DataType.UUID,
            'json': DataType.JSON,
            'jsonb': DataType.JSON
        }
        
        return type_mapping.get(data_type, DataType.STRING)
    
    def _generate_structured_json(self, table_metadata: TableMetadata) -> Dict[str, Any]:
        """Gera JSON estruturado com metadados da tabela."""
        return {
            "table": {
                "name": table_metadata.name,
                "schema": table_metadata.schema,
                "description": table_metadata.description,
                "row_count": table_metadata.row_count
            },
            "fields": [
                {
                    "name": field.name,
                    "type": field.data_type.value,
                    "nullable": field.is_nullable,
                    "primary_key": field.is_primary_key,
                    "foreign_key": field.is_foreign_key,
                    "max_length": field.max_length,
                    "default_value": field.default_value,
                    "constraints": [c.value for c in field.constraints],
                    "foreign_table": field.foreign_table,
                    "foreign_field": field.foreign_field,
                    "description": field.description
                }
                for field in table_metadata.fields
            ],
            "primary_keys": table_metadata.primary_keys,
            "foreign_keys": table_metadata.foreign_keys,
            "indexes": table_metadata.indexes
        }
    
    async def _close_connection(self) -> None:
        """Fecha a conexão com o banco de dados."""
        if self.connection_pool:
            await self.connection_pool.close()
            self.log_info("Conexão com banco de dados fechada")
    
    async def list_tables(self, connection_config: DatabaseConnection) -> List[str]:
        """Lista todas as tabelas disponíveis no banco."""
        try:
            await self._connect_to_database(connection_config)
            
            async with self.connection_pool.acquire() as conn:
                tables = await conn.fetch("""
                    SELECT tablename 
                    FROM pg_tables 
                    WHERE schemaname = 'public'
                    ORDER BY tablename
                """)
                
                return [table['tablename'] for table in tables]
                
        except Exception as e:
            self.log_error("Erro ao listar tabelas", e)
            raise
        finally:
            await self._close_connection()
