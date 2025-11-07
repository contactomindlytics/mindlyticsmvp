"""
Modelo de AttachmentLink (Enlace de adjunto).
"""

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import CompanyOwnedModel


class AttachmentLink(CompanyOwnedModel):
    """Modelo de enlace de adjunto."""
    
    __tablename__ = "attachment_links"
    
    # Campos
    url: Mapped[str] = mapped_column(
        String(1000),
        nullable=False,
        comment="URL del adjunto"
    )
    
    source: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Fuente del adjunto (google_drive, dropbox, etc.)"
    )
    
    # Foreign Keys
    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    task_id: Mapped[int] = mapped_column(
        ForeignKey("tasks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID de la tarea asociada"
    )
    
    # Relaciones
    company: Mapped["Company"] = relationship(
        "Company",
        back_populates="attachment_links",
        lazy="select"
    )
    
    task: Mapped["Task"] = relationship(
        "Task",
        back_populates="attachment_links",
        lazy="select"
    )
    
    def __repr__(self) -> str:
        return f"<AttachmentLink(id={self.id}, task_id={self.task_id}, source='{self.source}')>"