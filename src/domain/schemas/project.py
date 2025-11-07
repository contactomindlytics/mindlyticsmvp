"""
Esquemas para Project.
"""

from typing import Optional

from pydantic import Field

from .base import BaseCreateSchema, BaseUpdateSchema, CompanyOwnedSchema


class ProjectCreate(BaseCreateSchema):
    """Esquema para crear un proyecto."""
    
    company_id: int = Field(..., description="ID de la empresa")
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Nombre del proyecto"
    )
    client_alias: Optional[str] = Field(
        default=None,
        max_length=255,
        description="Alias del cliente para el proyecto"
    )
    status: str = Field(
        default="active",
        pattern="^(active|completed|paused|cancelled)$",
        description="Estado del proyecto"
    )


class ProjectUpdate(BaseUpdateSchema):
    """Esquema para actualizar un proyecto."""
    
    name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="Nombre del proyecto"
    )
    client_alias: Optional[str] = Field(
        default=None,
        max_length=255,
        description="Alias del cliente para el proyecto"
    )
    status: Optional[str] = Field(
        default=None,
        pattern="^(active|completed|paused|cancelled)$",
        description="Estado del proyecto"
    )


class ProjectRead(CompanyOwnedSchema):
    """Esquema para leer un proyecto."""
    
    name: str
    client_alias: Optional[str]
    status: str


class ProjectReadWithStats(ProjectRead):
    """Esquema para leer un proyecto con estadísticas."""
    
    tasks_count: int = 0
    completed_tasks_count: int = 0
    pending_tasks_count: int = 0