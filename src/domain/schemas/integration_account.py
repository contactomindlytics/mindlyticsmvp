"""
Esquemas para IntegrationAccount.
"""

from typing import List, Optional

from pydantic import Field

from .base import BaseCreateSchema, BaseUpdateSchema, CompanyOwnedSchema


class IntegrationAccountCreate(BaseCreateSchema):
    """Esquema para crear una cuenta de integración."""
    
    company_id: int = Field(..., description="ID de la empresa")
    user_id: int = Field(..., description="ID del usuario")
    provider: str = Field(
        default="google",
        pattern="^(google|microsoft|slack|trello|hubspot)$",
        description="Proveedor de la integración"
    )
    encrypted_tokens: str = Field(
        ...,
        description="Tokens encriptados para la integración"
    )
    scopes: List[str] = Field(
        default_factory=list,
        description="Permisos/scopes de la integración"
    )


class IntegrationAccountUpdate(BaseUpdateSchema):
    """Esquema para actualizar una cuenta de integración."""
    
    encrypted_tokens: Optional[str] = Field(
        default=None,
        description="Tokens encriptados para la integración"
    )
    scopes: Optional[List[str]] = Field(
        default=None,
        description="Permisos/scopes de la integración"
    )


class IntegrationAccountRead(CompanyOwnedSchema):
    """Esquema para leer una cuenta de integración."""
    
    user_id: int
    provider: str
    scopes: List[str]
    # Nota: No incluimos encrypted_tokens por seguridad


class IntegrationAccountReadWithUser(IntegrationAccountRead):
    """Esquema para leer una cuenta de integración con información del usuario."""
    
    user_name: Optional[str] = None
    user_email: Optional[str] = None