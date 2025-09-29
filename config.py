"""
Configurações globais do sistema de geração de CRUD.
"""

import os
from typing import Dict, Any

# Configurações de banco de dados padrão
DEFAULT_DATABASE_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "database": os.getenv("DB_NAME", "crud_generator"),
    "username": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "postgres"),
    "schema": "public",
    "ssl_mode": "prefer",
    "connection_timeout": 30
}

# Configurações de geração
GENERATION_CONFIG = {
    "backend": {
        "output_path": "generated_backend",
        "api_version": "v1",
        "enable_swagger": True,
        "enable_cors": True,
        "authentication_required": False
    },
    "frontend": {
        "output_path": "generated_frontend",
        "theme": "light",
        "language": "pt-BR",
        "enable_pwa": False
    }
}

# Configurações de logging
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "crud_generator.log"
}

# Configurações de templates
TEMPLATE_CONFIG = {
    "backend_templates_path": "backend_templates",
    "frontend_templates_path": "frontend_templates",
    "custom_templates_enabled": True
}

def get_config(section: str = None) -> Dict[str, Any]:
    """
    Retorna configurações do sistema.
    
    Args:
        section: Seção específica das configurações (opcional)
        
    Returns:
        Dicionário com as configurações
    """
    config = {
        "database": DEFAULT_DATABASE_CONFIG,
        "generation": GENERATION_CONFIG,
        "logging": LOGGING_CONFIG,
        "templates": TEMPLATE_CONFIG
    }
    
    if section:
        return config.get(section, {})
    
    return config
