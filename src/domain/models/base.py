"""
Modelos base para SQLAlchemy.
"""

from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Integer, func
from sqlalchemy.ext.declarative import declared_attr
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Clase base para todos los modelos."""
    
    # Configuración de tipos
    type_annotation_map = {
        datetime: DateTime(timezone=True),
    }


class TimestampMixin:
    """Mixin para campos de timestamp."""
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )


class CompanyMixin:
    """Mixin para modelos que pertenecen a una empresa."""
    
    @declared_attr
    def company_id(cls) -> Mapped[int]:
        return mapped_column(
            Integer,
            nullable=False,
            index=True,
            comment="ID de la empresa propietaria"
        )


class BaseModel(Base, TimestampMixin):
    """Modelo base con ID y timestamps."""
    
    __abstract__ = True
    
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )


class CompanyOwnedModel(BaseModel, CompanyMixin):
    """Modelo base para entidades que pertenecen a una empresa."""
    
    __abstract__ = True