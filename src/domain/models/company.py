"""
Modelo de Company (Empresa).
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import BaseModel


class Company(BaseModel):
    """Modelo de empresa."""
    
    __tablename__ = "companies"
    
    # Campos
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Nombre de la empresa"
    )
    
    # Relaciones (lazy loading para evitar imports circulares)
    users: Mapped[list["User"]] = relationship(
        "User",
        back_populates="company",
        lazy="select"
    )
    
    projects: Mapped[list["Project"]] = relationship(
        "Project",
        back_populates="company",
        lazy="select"
    )
    
    tasks: Mapped[list["Task"]] = relationship(
        "Task",
        back_populates="company",
        lazy="select"
    )
    
    comments: Mapped[list["Comment"]] = relationship(
        "Comment",
        back_populates="company",
        lazy="select"
    )
    
    attachment_links: Mapped[list["AttachmentLink"]] = relationship(
        "AttachmentLink",
        back_populates="company",
        lazy="select"
    )
    
    integration_accounts: Mapped[list["IntegrationAccount"]] = relationship(
        "IntegrationAccount",
        back_populates="company",
        lazy="select"
    )
    
    chat_messages: Mapped[list["ChatMessage"]] = relationship(
        "ChatMessage",
        back_populates="company",
        lazy="select"
    )
    
    ai_runs: Mapped[list["AIRun"]] = relationship(
        "AIRun",
        back_populates="company",
        lazy="select"
    )
    
    sync_job_logs: Mapped[list["SyncJobLog"]] = relationship(
        "SyncJobLog",
        back_populates="company",
        lazy="select"
    )
    
    def __repr__(self) -> str:
        return f"<Company(id={self.id}, name='{self.name}')>"