"""
Modelo de ChatMessage (Mensaje de chat).
"""

from typing import Optional

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import CompanyOwnedModel


class ChatMessage(CompanyOwnedModel):
    """Modelo de mensaje de chat."""
    
    __tablename__ = "chat_messages"
    
    # Campos
    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="Rol del mensaje (user, assistant)"
    )
    
    mode: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="standard",
        comment="Modo del chat (standard, premium)"
    )
    
    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Contenido del mensaje"
    )
    
    prompt_hash: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
        index=True,
        comment="Hash del prompt para deduplicación"
    )
    
    # Foreign Keys
    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID del usuario que envió el mensaje"
    )
    
    # Relaciones
    company: Mapped["Company"] = relationship(
        "Company",
        back_populates="chat_messages",
        lazy="select"
    )
    
    user: Mapped["User"] = relationship(
        "User",
        back_populates="chat_messages",
        lazy="select"
    )
    
    def __repr__(self) -> str:
        return f"<ChatMessage(id={self.id}, user_id={self.user_id}, role='{self.role}')>"