"""
Esquemas base para Pydantic v2.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    """Esquema base para todos los modelos."""
    
    model_config = ConfigDict(
        from_attributes=True,
        validate_assignment=True,
        arbitrary_types_allowed=True,
        str_strip_whitespace=True
    )


class TimestampSchema(BaseSchema):
    """Esquema base con timestamps."""
    
    created_at: datetime
    updated_at: datetime


class BaseCreateSchema(BaseSchema):
    """Esquema base para creación."""
    pass


class BaseUpdateSchema(BaseSchema):
    """Esquema base para actualización."""
    pass


class BaseReadSchema(TimestampSchema):
    """Esquema base para lectura."""
    
    id: int


class CompanyOwnedSchema(BaseReadSchema):
    """Esquema base para entidades que pertenecen a una empresa."""
    
    company_id: int