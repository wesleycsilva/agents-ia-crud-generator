"""
Agente coordenador responsável por orquestrar todo o fluxo de geração de CRUD.
Gerencia a comunicação entre todos os agentes e controla o processo completo.
"""

import asyncio
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from shared.base_agent import BaseAgent
from shared.models import (
    TableMetadata, CRUDConfiguration, GenerationResult, 
    DatabaseConnection, ProjectStructure
)
from database_analyzer.database_analyzer_agent import DatabaseAnalyzerAgent
from backend_generator.backend_generator_agent import BackendGeneratorAgent
from frontend_generator.frontend_generator_agent import FrontendGeneratorAgent


class OrchestratorAgent(BaseAgent):
    """
    Agente coordenador principal do sistema de geração de CRUD.
    Orquestra todos os outros agentes e gerencia o fluxo completo.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("Orchestrator", config)
        self.database_analyzer = DatabaseAnalyzerAgent()
        self.backend_generator = BackendGeneratorAgent()
        self.frontend_generator = FrontendGeneratorAgent()
        self.generation_session = None
        
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executa o fluxo completo de geração de CRUD.
        
        Args:
            input_data: Deve conter 'connection' (DatabaseConnection), 'table_name' (str) e 'config' (CRUDConfiguration)
            
        Returns:
            Dicionário com resultado completo da geração
        """
        try:
            self.set_status("orchestrating")
            
            if not self.validate_input(input_data):
                raise ValueError("Dados de entrada inválidos")
            
            # Iniciar sessão de geração
            self.generation_session = {
                "session_id": f"gen_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "started_at": datetime.now(),
                "status": "running",
                "steps_completed": [],
                "results": {}
            }
            
            self.log_info(f"Iniciando sessão de geração: {self.generation_session['session_id']}")
            
            # Passo 1: Análise do banco de dados
            table_metadata = await self._analyze_database(input_data)
            self.generation_session["steps_completed"].append("database_analysis")
            self.generation_session["results"]["table_metadata"] = table_metadata
            
            # Passo 2: Geração do backend
            backend_result = await self._generate_backend(table_metadata, input_data.get('config'))
            self.generation_session["steps_completed"].append("backend_generation")
            self.generation_session["results"]["backend"] = backend_result
            
            # Passo 3: Geração do frontend
            frontend_result = await self._generate_frontend(table_metadata, input_data.get('config'))
            self.generation_session["steps_completed"].append("frontend_generation")
            self.generation_session["results"]["frontend"] = frontend_result
            
            # Passo 4: Validação final
            validation_result = await self._validate_generation(backend_result, frontend_result)
            self.generation_session["steps_completed"].append("validation")
            self.generation_session["results"]["validation"] = validation_result
            
            # Finalizar sessão
            self.generation_session["status"] = "completed"
            self.generation_session["completed_at"] = datetime.now()
            
            self.set_status("completed")
            
            return {
                "success": True,
                "session": self.generation_session,
                "message": "Geração de CRUD concluída com sucesso",
                "summary": self._generate_summary()
            }
            
        except Exception as e:
            self.log_error(f"Erro durante orquestração", e)
            self.set_status("error")
            
            if self.generation_session:
                self.generation_session["status"] = "error"
                self.generation_session["error"] = str(e)
                self.generation_session["completed_at"] = datetime.now()
            
            return {
                "success": False,
                "error": str(e),
                "session": self.generation_session,
                "message": "Falha na geração de CRUD"
            }
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Valida os dados de entrada para orquestração."""
        required_fields = ['connection', 'table_name']
        
        for field in required_fields:
            if field not in input_data:
                self.log_error(f"Campo obrigatório '{field}' não encontrado")
                return False
        
        return True
    
    async def _analyze_database(self, input_data: Dict[str, Any]) -> TableMetadata:
        """Executa análise do banco de dados."""
        self.log_info("Iniciando análise do banco de dados...")
        
        try:
            result = await self.database_analyzer.execute(input_data)
            
            if not result["success"]:
                raise Exception(f"Falha na análise do banco: {result.get('error', 'Erro desconhecido')}")
            
            self.log_info("Análise do banco de dados concluída com sucesso")
            return result["table_metadata"]
            
        except Exception as e:
            self.log_error("Erro na análise do banco de dados", e)
            raise
    
    async def _generate_backend(self, table_metadata: TableMetadata, 
                              crud_config: Optional[CRUDConfiguration]) -> Dict[str, Any]:
        """Executa geração do backend."""
        self.log_info("Iniciando geração do backend...")
        
        try:
            if not crud_config:
                crud_config = CRUDConfiguration(table_metadata)
            
            input_data = {
                "table_metadata": table_metadata,
                "config": crud_config
            }
            
            result = await self.backend_generator.execute(input_data)
            
            if not result["success"]:
                raise Exception(f"Falha na geração do backend: {result.get('error', 'Erro desconhecido')}")
            
            self.log_info("Geração do backend concluída com sucesso")
            return result
            
        except Exception as e:
            self.log_error("Erro na geração do backend", e)
            raise
    
    async def _generate_frontend(self, table_metadata: TableMetadata, 
                               crud_config: Optional[CRUDConfiguration]) -> Dict[str, Any]:
        """Executa geração do frontend."""
        self.log_info("Iniciando geração do frontend...")
        
        try:
            if not crud_config:
                crud_config = CRUDConfiguration(table_metadata)
            
            input_data = {
                "table_metadata": table_metadata,
                "config": crud_config
            }
            
            result = await self.frontend_generator.execute(input_data)
            
            if not result["success"]:
                raise Exception(f"Falha na geração do frontend: {result.get('error', 'Erro desconhecido')}")
            
            self.log_info("Geração do frontend concluída com sucesso")
            return result
            
        except Exception as e:
            self.log_error("Erro na geração do frontend", e)
            raise
    
    async def _validate_generation(self, backend_result: Dict[str, Any], 
                                 frontend_result: Dict[str, Any]) -> Dict[str, Any]:
        """Executa validação final da geração."""
        self.log_info("Iniciando validação final...")
        
        try:
            validation_result = {
                "backend_valid": backend_result["success"],
                "frontend_valid": frontend_result["success"],
                "backend_files_count": len(backend_result.get("generated_files", [])),
                "frontend_files_count": len(frontend_result.get("generated_files", [])),
                "total_files": len(backend_result.get("generated_files", [])) + len(frontend_result.get("generated_files", [])),
                "validation_passed": backend_result["success"] and frontend_result["success"],
                "warnings": [],
                "errors": []
            }
            
            # Validações específicas
            if validation_result["backend_files_count"] == 0:
                validation_result["warnings"].append("Nenhum arquivo backend foi gerado")
            
            if validation_result["frontend_files_count"] == 0:
                validation_result["warnings"].append("Nenhum arquivo frontend foi gerado")
            
            if not validation_result["validation_passed"]:
                validation_result["errors"].append("Falha na validação de um ou mais componentes")
            
            self.log_info("Validação final concluída")
            return validation_result
            
        except Exception as e:
            self.log_error("Erro na validação final", e)
            return {
                "validation_passed": False,
                "errors": [str(e)],
                "warnings": []
            }
    
    def _generate_summary(self) -> Dict[str, Any]:
        """Gera resumo da sessão de geração."""
        if not self.generation_session:
            return {}
        
        duration = None
        if "completed_at" in self.generation_session:
            duration = (self.generation_session["completed_at"] - 
                       self.generation_session["started_at"]).total_seconds()
        
        return {
            "session_id": self.generation_session["session_id"],
            "status": self.generation_session["status"],
            "duration_seconds": duration,
            "steps_completed": len(self.generation_session["steps_completed"]),
            "total_steps": 4,
            "backend_files": len(self.generation_session["results"].get("backend", {}).get("generated_files", [])),
            "frontend_files": len(self.generation_session["results"].get("frontend", {}).get("generated_files", [])),
            "table_name": self.generation_session["results"].get("table_metadata", {}).get("name", "N/A")
        }
    
    async def list_available_tables(self, connection: DatabaseConnection) -> List[str]:
        """Lista tabelas disponíveis no banco de dados."""
        try:
            self.log_info("Listando tabelas disponíveis...")
            tables = await self.database_analyzer.list_tables(connection)
            self.log_info(f"Encontradas {len(tables)} tabelas")
            return tables
        except Exception as e:
            self.log_error("Erro ao listar tabelas", e)
            raise
    
    async def get_table_preview(self, connection: DatabaseConnection, table_name: str) -> Dict[str, Any]:
        """Obtém preview de uma tabela específica."""
        try:
            self.log_info(f"Obtendo preview da tabela '{table_name}'...")
            
            input_data = {
                "connection": connection,
                "table_name": table_name
            }
            
            result = await self.database_analyzer.execute(input_data)
            
            if not result["success"]:
                raise Exception(f"Falha ao obter preview: {result.get('error', 'Erro desconhecido')}")
            
            return {
                "success": True,
                "table_metadata": result["table_metadata"],
                "structured_json": result["structured_json"]
            }
            
        except Exception as e:
            self.log_error(f"Erro ao obter preview da tabela '{table_name}'", e)
            raise
    
    def get_session_status(self) -> Optional[Dict[str, Any]]:
        """Retorna status da sessão atual."""
        return self.generation_session
    
    def get_agent_status(self) -> Dict[str, Any]:
        """Retorna status de todos os agentes."""
        return {
            "orchestrator": self.get_status(),
            "database_analyzer": self.database_analyzer.get_status(),
            "backend_generator": self.backend_generator.get_status(),
            "frontend_generator": self.frontend_generator.get_status()
        }
