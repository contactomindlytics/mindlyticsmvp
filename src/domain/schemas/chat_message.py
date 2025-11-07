"""
Esquemas para ChatMessage.
"""

from typing import Optional

from pydantic import Field

from .base import BaseCreateSchema, BaseUpdateSchema, CompanyOwnedSchema


class ChatMessageCreate(BaseCreateSchema):
    """Esquema para crear un mensaje de chat."""
    
    company_id: int = Field(..., description="ID de la empresa")
    user_id: int = Field(..., description="ID del usuario")
    role: str = Field(
        ...,
        pattern="^(user|assistant)$",
        description="Rol del mensaje (user o assistant)"
    )
    mode: str = Field(
        default="standard",
        pattern="^(standard|premium)$",
        description="Modo del chat (standard o premium)"
    )
    content: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="Contenido del mensaje"
    )
    prompt_hash: Optional[str] = Field(
        default=None,
        max_length=64,
        description="Hash del prompt para deduplicación"
    )


class ChatMessageUpdate(BaseUpdateSchema):
    """Esquema para actualizar un mensaje de chat."""
    
    content: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="Contenido del mensaje"
    )


class ChatMessageRead(CompanyOwnedSchema):
    """Esquema para leer un mensaje de chat."""
    
    user_id: int
    role: str
    mode: str
    content: str
    prompt_hash: Optional[str]


class ChatMessageReadWithUser(ChatMessageRead):
    """Esquema para leer un mensaje de chat con información del usuario."""
    
    user_name: Optional[str] = None
    user_picture_url: Optional[str] = None