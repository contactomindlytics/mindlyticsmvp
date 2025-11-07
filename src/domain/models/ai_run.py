"""
Modelo de AIRun (Ejecución de IA).
"""

from sqlalchemy import Boolean, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import CompanyOwnedModel


class AIRun(CompanyOwnedModel):
    """Modelo de ejecución de IA."""
    
    __tablename__ = "ai_runs"
    
    # Campos
    model: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Modelo de IA utilizado"
    )
    
    tokens_in: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="Tokens de entrada"
    )
    
    tokens_out: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="Tokens de salida"
    )
    
    cost_clp: Mapped[float] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=0.0,
        comment="Costo en pesos chilenos"
    )
    
    cached: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        comment="Si la respuesta fue cacheada"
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
        comment="ID del usuario que ejecutó la IA"
    )
    
    # Relaciones
    company: Mapped["Company"] = relationship(
        "Company",
        back_populates="ai_runs",
        lazy="select"
    )
    
    user: Mapped["User"] = relationship(
        "User",
        back_populates="ai_runs",
        lazy="select"
    )
    
    def __repr__(self) -> str:
        return f"<AIRun(id={self.id}, user_id={self.user_id}, model='{self.model}', cost_clp={self.cost_clp})>"