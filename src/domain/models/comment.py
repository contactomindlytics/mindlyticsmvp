"""
Modelo de Comment (Comentario).
"""

from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import CompanyOwnedModel


class Comment(CompanyOwnedModel):
    """Modelo de comentario."""
    
    __tablename__ = "comments"
    
    # Campos
    body: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Contenido del comentario"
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
        comment="ID de la tarea comentada"
    )
    
    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID del autor del comentario"
    )
    
    # Relaciones
    company: Mapped["Company"] = relationship(
        "Company",
        back_populates="comments",
        lazy="select"
    )
    
    task: Mapped["Task"] = relationship(
        "Task",
        back_populates="comments",
        lazy="select"
    )
    
    author: Mapped["User"] = relationship(
        "User",
        back_populates="comments",
        lazy="select"
    )
    
    def __repr__(self) -> str:
        return f"<Comment(id={self.id}, task_id={self.task_id}, author_id={self.author_id})>"