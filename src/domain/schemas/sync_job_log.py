"""
Esquemas para SyncJobLog.
"""

from datetime import datetime
from typing import Dict, Optional

from pydantic import Field

from .base import BaseCreateSchema, BaseUpdateSchema, CompanyOwnedSchema


class SyncJobLogCreate(BaseCreateSchema):
    """Esquema para crear un log de trabajo de sincronización."""
    
    company_id: int = Field(..., description="ID de la empresa")
    job_type: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Tipo de trabajo de sincronización"
    )
    status: str = Field(
        default="running",
        pattern="^(running|completed|failed|cancelled)$",
        description="Estado del trabajo"
    )
    details: Optional[Dict] = Field(
        default_factory=dict,
        description="Detalles adicionales del trabajo"
    )
    started_at: datetime = Field(
        ...,
        description="Fecha y hora de inicio"
    )
    ended_at: Optional[datetime] = Field(
        default=None,
        description="Fecha y hora de finalización"
    )


class SyncJobLogUpdate(BaseUpdateSchema):
    """Esquema para actualizar un log de trabajo de sincronización."""
    
    status: Optional[str] = Field(
        default=None,
        pattern="^(running|completed|failed|cancelled)$",
        description="Estado del trabajo"
    )
    details: Optional[Dict] = Field(
        default=None,
        description="Detalles adicionales del trabajo"
    )
    ended_at: Optional[datetime] = Field(
        default=None,
        description="Fecha y hora de finalización"
    )


class SyncJobLogRead(CompanyOwnedSchema):
    """Esquema para leer un log de trabajo de sincronización."""
    
    job_type: str
    status: str
    details: Optional[Dict]
    started_at: datetime
    ended_at: Optional[datetime]


class SyncJobLogReadWithDuration(SyncJobLogRead):
    """Esquema para leer un log con duración calculada."""
    
    duration_seconds: Optional[int] = None