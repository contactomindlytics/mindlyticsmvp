"""
Esquemas para AIRun.
"""

from decimal import Decimal
from typing import Optional

from pydantic import Field

from .base import BaseCreateSchema, BaseUpdateSchema, CompanyOwnedSchema


class AIRunCreate(BaseCreateSchema):
    """Esquema para crear una ejecución de IA."""
    
    company_id: int = Field(..., description="ID de la empresa")
    user_id: int = Field(..., description="ID del usuario")
    model: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Modelo de IA utilizado"
    )
    tokens_in: int = Field(
        ...,
        ge=0,
        description="Tokens de entrada"
    )
    tokens_out: int = Field(
        ...,
        ge=0,
        description="Tokens de salida"
    )
    cost_clp: Decimal = Field(
        ...,
        ge=0,
        decimal_places=4,
        description="Costo en pesos chilenos"
    )
    cached: bool = Field(
        default=False,
        description="Si la respuesta fue desde caché"
    )


class AIRunUpdate(BaseUpdateSchema):
    """Esquema para actualizar una ejecución de IA."""
    
    tokens_out: Optional[int] = Field(
        default=None,
        ge=0,
        description="Tokens de salida"
    )
    cost_clp: Optional[Decimal] = Field(
        default=None,
        ge=0,
        decimal_places=4,
        description="Costo en pesos chilenos"
    )
    cached: Optional[bool] = Field(
        default=None,
        description="Si la respuesta fue desde caché"
    )


class AIRunRead(CompanyOwnedSchema):
    """Esquema para leer una ejecución de IA."""
    
    user_id: int
    model: str
    tokens_in: int
    tokens_out: int
    cost_clp: Decimal
    cached: bool


class AIRunReadWithUser(AIRunRead):
    """Esquema para leer una ejecución de IA con información del usuario."""
    
    user_name: Optional[str] = None
    user_email: Optional[str] = None