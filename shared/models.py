"""
Modelos de dados compartilhados entre os agentes.
Define as estruturas de dados comuns do sistema.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum


class DataType(Enum):
    """Tipos de dados suportados pelo sistema."""
    STRING = "string"
    INTEGER = "integer"
    DECIMAL = "decimal"
    BOOLEAN = "boolean"
    DATE = "date"
    DATETIME = "datetime"
    TEXT = "text"
    UUID = "uuid"
    JSON = "json"


class FieldConstraint(Enum):
    """Tipos de restrições de campo."""
    PRIMARY_KEY = "primary_key"
    FOREIGN_KEY = "foreign_key"
    UNIQUE = "unique"
    NOT_NULL = "not_null"
    AUTO_INCREMENT = "auto_increment"
    DEFAULT = "default"


@dataclass
class TableField:
    """Representa um campo de uma tabela do banco de dados."""
    name: str
    data_type: DataType
    is_nullable: bool = True
    is_primary_key: bool = False
    is_foreign_key: bool = False
    max_length: Optional[int] = None
    default_value: Optional[str] = None
    constraints: List[FieldConstraint] = field(default_factory=list)
    foreign_table: Optional[str] = None
    foreign_field: Optional[str] = None
    description: Optional[str] = None


@dataclass
class TableMetadata:
    """Metadados completos de uma tabela do banco de dados."""
    name: str
    schema: str = "public"
    fields: List[TableField] = field(default_factory=list)
    primary_keys: List[str] = field(default_factory=list)
    foreign_keys: List[Dict[str, str]] = field(default_factory=list)
    indexes: List[Dict[str, Any]] = field(default_factory=list)
    description: Optional[str] = None
    row_count: Optional[int] = None


@dataclass
class CRUDConfiguration:
    """Configurações para geração do CRUD."""
    table_metadata: TableMetadata
    enable_pagination: bool = True
    enable_filtering: bool = True
    enable_sorting: bool = True
    enable_search: bool = True
    enable_export: bool = False
    enable_import: bool = False
    custom_validations: List[Dict[str, Any]] = field(default_factory=list)
    api_version: str = "v1"
    authentication_required: bool = True
    authorization_roles: List[str] = field(default_factory=list)


@dataclass
class GenerationResult:
    """Resultado da geração de código por um agente."""
    agent_name: str
    success: bool
    generated_files: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    execution_time: Optional[float] = None


@dataclass
class ProjectStructure:
    """Estrutura de um projeto gerado."""
    project_type: str  # "backend" ou "frontend"
    project_name: str
    base_path: str
    files: List[Dict[str, str]] = field(default_factory=list)  # {path: content}
    dependencies: List[str] = field(default_factory=list)
    configuration: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DatabaseConnection:
    """Configuração de conexão com banco de dados."""
    host: str
    port: int
    database: str
    username: str
    password: str
    schema: str = "public"
    ssl_mode: str = "prefer"
    connection_timeout: int = 30
