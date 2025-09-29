"""
Classe base para todos os agentes do sistema de geração de CRUD.
Define a interface comum e funcionalidades básicas.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging
from datetime import datetime


class BaseAgent(ABC):
    """
    Classe base abstrata para todos os agentes do sistema.
    Define a interface comum e funcionalidades básicas.
    """
    
    def __init__(self, name: str, config: Optional[Dict[str, Any]] = None):
        """
        Inicializa o agente com nome e configurações.
        
        Args:
            name: Nome do agente
            config: Configurações específicas do agente
        """
        self.name = name
        self.config = config or {}
        self.logger = self._setup_logger()
        self.status = "idle"
        self.created_at = datetime.now()
        
    def _setup_logger(self) -> logging.Logger:
        """Configura o logger específico do agente."""
        logger = logging.getLogger(f"agent.{self.name}")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                f'%(asctime)s - {self.name} - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
    
    @abstractmethod
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executa a tarefa principal do agente.
        
        Args:
            input_data: Dados de entrada para processamento
            
        Returns:
            Resultado do processamento
        """
        pass
    
    @abstractmethod
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """
        Valida os dados de entrada.
        
        Args:
            input_data: Dados a serem validados
            
        Returns:
            True se válido, False caso contrário
        """
        pass
    
    def get_status(self) -> Dict[str, Any]:
        """Retorna o status atual do agente."""
        return {
            "name": self.name,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "config": self.config
        }
    
    def set_status(self, status: str) -> None:
        """Atualiza o status do agente."""
        self.status = status
        self.logger.info(f"Status alterado para: {status}")
    
    def log_info(self, message: str) -> None:
        """Registra uma mensagem de informação."""
        self.logger.info(message)
    
    def log_error(self, message: str, exception: Optional[Exception] = None) -> None:
        """Registra uma mensagem de erro."""
        if exception:
            self.logger.error(f"{message}: {str(exception)}", exc_info=True)
        else:
            self.logger.error(message)
    
    def log_warning(self, message: str) -> None:
        """Registra uma mensagem de aviso."""
        self.logger.warning(message)
