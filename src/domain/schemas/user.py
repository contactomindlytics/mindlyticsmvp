"""
Esquemas para User.
"""

from datetime import datetime
from typing import Optional

from pydantic import EmailStr, Field

from .base import BaseCreateSchema, BaseUpdateSchema, CompanyOwnedSchema


class UserCreate(BaseCreateSchema):
    """Esquema para crear un usuario."""
    
    company_id: int = Field(..., description="ID de la empresa")
    email: EmailStr = Field(..., description="Email del usuario")
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Nombre completo del usuario"
    )
    role: str = Field(
        default="member",
        pattern="^(admin|member|viewer)$",
        description="Rol del usuario"
    )
    picture_url: Optional[str] = Field(
        default=None,
        max_length=500,
        description="URL de la foto de perfil"
    )


class UserUpdate(BaseUpdateSchema):
    """Esquema para actualizar un usuario."""
    
    name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="Nombre completo del usuario"
    )
    role: Optional[str] = Field(
        default=None,
        pattern="^(admin|member|viewer)$",
        description="Rol del usuario"
    )
    picture_url: Optional[str] = Field(
        default=None,
        max_length=500,
        description="URL de la foto de perfil"
    )


class UserRead(CompanyOwnedSchema):
    """Esquema para leer un usuario."""
    
    email: str
    name: str
    role: str
    picture_url: Optional[str]
    last_login_at: Optional[datetime]


class UserReadWithStats(UserRead):
    """Esquema para leer un usuario con estadísticas."""
    
    assigned_tasks_count: int = 0
    completed_tasks_count: int = 0