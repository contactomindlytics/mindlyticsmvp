"""
Modelo de IntegrationAccount (Cuenta de integración).
"""

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import CompanyOwnedModel


class IntegrationAccount(CompanyOwnedModel):
    """Modelo de cuenta de integración."""
    
    __tablename__ = "integration_accounts"
    
    # Campos
    provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="google",
        comment="Proveedor de la integración (google, microsoft, etc.)"
    )
    
    encrypted_tokens: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Tokens encriptados para la integración"
    )
    
    scopes: Mapped[list] = mapped_column(
        JSONB,
        nullable=False,
        comment="Scopes/permisos de la integración (lista JSON)"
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
        comment="ID del usuario propietario"
    )
    
    # Relaciones
    company: Mapped["Company"] = relationship(
        "Company",
        back_populates="integration_accounts",
        lazy="select"
    )
    
    user: Mapped["User"] = relationship(
        "User",
        back_populates="integration_accounts",
        lazy="select"
    )
    
    def __repr__(self) -> str:
        return f"<IntegrationAccount(id={self.id}, user_id={self.user_id}, provider='{self.provider}')>"