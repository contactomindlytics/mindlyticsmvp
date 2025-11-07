"""
Esquemas para Task.
"""

from datetime import datetime
from typing import Optional

from pydantic import Field

from .base import BaseCreateSchema, BaseUpdateSchema, CompanyOwnedSchema


class TaskCreate(BaseCreateSchema):
    """Esquema para crear una tarea."""
    
    company_id: int = Field(..., description="ID de la empresa")
    project_id: int = Field(..., description="ID del proyecto")
    title: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Título de la tarea"
    )
    due_date: Optional[datetime] = Field(
        default=None,
        description="Fecha de vencimiento"
    )
    assignee_id: Optional[int] = Field(
        default=None,
        description="ID del usuario asignado"
    )
    status: str = Field(
        default="pending",
        pattern="^(pending|in_progress|completed|cancelled)$",
        description="Estado de la tarea"
    )
    priority: str = Field(
        default="medium",
        pattern="^(low|medium|high|urgent)$",
        description="Prioridad de la tarea"
    )


class TaskUpdate(BaseUpdateSchema):
    """Esquema para actualizar una tarea."""
    
    title: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=500,
        description="Título de la tarea"
    )
    due_date: Optional[datetime] = Field(
        default=None,
        description="Fecha de vencimiento"
    )
    assignee_id: Optional[int] = Field(
        default=None,
        description="ID del usuario asignado"
    )
    status: Optional[str] = Field(
        default=None,
        pattern="^(pending|in_progress|completed|cancelled)$",
        description="Estado de la tarea"
    )
    priority: Optional[str] = Field(
        default=None,
        pattern="^(low|medium|high|urgent)$",
        description="Prioridad de la tarea"
    )


class TaskRead(CompanyOwnedSchema):
    """Esquema para leer una tarea."""
    
    project_id: int
    title: str
    due_date: Optional[datetime]
    assignee_id: Optional[int]
    status: str
    priority: str


class TaskReadWithRelations(TaskRead):
    """Esquema para leer una tarea con relaciones."""
    
    project_name: Optional[str] = None
    assignee_name: Optional[str] = None
    comments_count: int = 0
    attachments_count: int = 0