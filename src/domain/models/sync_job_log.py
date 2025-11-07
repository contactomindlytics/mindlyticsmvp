"""
Modelo de SyncJobLog (Log de trabajo de sincronización).
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import CompanyOwnedModel


class SyncJobLog(CompanyOwnedModel):
    """Modelo de log de trabajo de sincronización."""
    
    __tablename__ = "sync_job_logs"
    
    # Campos
    job_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Tipo de trabajo de sincronización"
    )
    
    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="Estado del trabajo (pending, running, completed, failed)"
    )
    
    details: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Detalles del trabajo (JSON)"
    )
    
    started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Fecha de inicio del trabajo"
    )
    
    ended_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Fecha de finalización del trabajo"
    )
    
    # Foreign Keys
    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Relaciones
    company: Mapped["Company"] = relationship(
        "Company",
        back_populates="sync_job_logs",
        lazy="select"
    )
    
    def __repr__(self) -> str:
        return f"<SyncJobLog(id={self.id}, job_type='{self.job_type}', status='{self.status}')>"