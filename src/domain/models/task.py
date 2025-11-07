"""
Modelo de Task (Tarea).
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, String, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import CompanyOwnedModel


class Task(CompanyOwnedModel):
    """Modelo de tarea."""
    
    __tablename__ = "tasks"
    __table_args__ = (
        Index("ix_tasks_company_id_due_date", "company_id", "due_date"),
    )
    
    # Campos
    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        comment="Título de la tarea"
    )
    
    due_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        index=False,
        comment="Fecha de vencimiento"
    )
    
    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="pending",
        comment="Estado de la tarea (pending, in_progress, completed, cancelled)"
    )
    
    priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="medium",
        comment="Prioridad de la tarea (low, medium, high, urgent)"
    )
    
    # Foreign Keys
    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID del proyecto al que pertenece"
    )
    
    assignee_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="ID del usuario asignado"
    )
    
    # Relaciones
    company: Mapped["Company"] = relationship(
        "Company",
        back_populates="tasks",
        lazy="select"
    )
    
    project: Mapped["Project"] = relationship(
        "Project",
        back_populates="tasks",
        lazy="select"
    )
    
    assignee: Mapped[Optional["User"]] = relationship(
        "User",
        back_populates="assigned_tasks",
        foreign_keys=[assignee_id],
        lazy="select"
    )
    
    comments: Mapped[list["Comment"]] = relationship(
        "Comment",
        back_populates="task",
        lazy="select",
        cascade="all, delete-orphan"
    )
    
    attachment_links: Mapped[list["AttachmentLink"]] = relationship(
        "AttachmentLink",
        back_populates="task",
        lazy="select",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Task(id={self.id}, title='{self.title}', status='{self.status}')>"