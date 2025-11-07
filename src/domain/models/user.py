"""
Modelo de User (Usuario).
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import CompanyOwnedModel


class User(CompanyOwnedModel):
    """Modelo de usuario."""
    
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("company_id", "email", name="uq_users_company_id_email"),
    )
    
    # Campos
    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=False,
        index=False,
        comment="Email del usuario"
    )
    
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Nombre completo del usuario"
    )
    
    role: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="member",
        comment="Rol del usuario (admin, member, viewer)"
    )
    
    picture_url: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        comment="URL de la foto de perfil"
    )
    
    last_login_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Último login del usuario"
    )
    
    # Relaciones
    company: Mapped["Company"] = relationship(
        "Company",
        back_populates="users",
        lazy="select"
    )
    
    assigned_tasks: Mapped[list["Task"]] = relationship(
        "Task",
        back_populates="assignee",
        foreign_keys="Task.assignee_id",
        lazy="select"
    )
    
    comments: Mapped[list["Comment"]] = relationship(
        "Comment",
        back_populates="author",
        lazy="select"
    )
    
    integration_accounts: Mapped[list["IntegrationAccount"]] = relationship(
        "IntegrationAccount",
        back_populates="user",
        lazy="select"
    )
    
    chat_messages: Mapped[list["ChatMessage"]] = relationship(
        "ChatMessage",
        back_populates="user",
        lazy="select"
    )
    
    ai_runs: Mapped[list["AIRun"]] = relationship(
        "AIRun",
        back_populates="user",
        lazy="select"
    )
    
    # Foreign Keys
    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}', name='{self.name}')>"