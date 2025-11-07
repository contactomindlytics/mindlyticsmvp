"""
Esquemas para Comment.
"""

from typing import Optional

from pydantic import Field

from .base import BaseCreateSchema, BaseUpdateSchema, CompanyOwnedSchema


class CommentCreate(BaseCreateSchema):
    """Esquema para crear un comentario."""
    
    company_id: int = Field(..., description="ID de la empresa")
    task_id: int = Field(..., description="ID de la tarea")
    author_id: int = Field(..., description="ID del autor")
    body: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Contenido del comentario"
    )


class CommentUpdate(BaseUpdateSchema):
    """Esquema para actualizar un comentario."""
    
    body: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Contenido del comentario"
    )


class CommentRead(CompanyOwnedSchema):
    """Esquema para leer un comentario."""
    
    task_id: int
    author_id: int
    body: str


class CommentReadWithAuthor(CommentRead):
    """Esquema para leer un comentario con información del autor."""
    
    author_name: Optional[str] = None
    author_picture_url: Optional[str] = None