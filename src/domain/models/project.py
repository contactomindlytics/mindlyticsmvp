"""
Modelo de Project (Proyecto).
"""

from typing import Optional

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import CompanyOwnedModel


class Project(CompanyOwnedModel):
    """Modelo de proyecto."""
    
    __tablename__ = "projects"
    
    # Campos
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Nombre del proyecto"
    )
    
    client_alias: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        comment="Alias del cliente para el proyecto"
    )
    
    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="active",
        comment="Estado del proyecto (active, completed, paused, cancelled)"
    )
    
    # Relaciones
    company: Mapped["Company"] = relationship(
        "Company",
        back_populates="projects",
        lazy="select"
    )
    
    tasks: Mapped[list["Task"]] = relationship(
        "Task",
        back_populates="project",
        lazy="select",
        cascade="all, delete-orphan"
    )
    
    # Foreign Keys
    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    def __repr__(self) -> str:
        return f"<Project(id={self.id}, name='{self.name}', status='{self.status}')>"