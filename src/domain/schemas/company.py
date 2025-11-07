"""
Esquemas para Company.
"""

from pydantic import Field

from .base import BaseCreateSchema, BaseReadSchema, BaseUpdateSchema


class CompanyCreate(BaseCreateSchema):
    """Esquema para crear una empresa."""
    
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Nombre de la empresa"
    )


class CompanyUpdate(BaseUpdateSchema):
    """Esquema para actualizar una empresa."""
    
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Nombre de la empresa"
    )


class CompanyRead(BaseReadSchema):
    """Esquema para leer una empresa."""
    
    name: str


class CompanyReadWithStats(CompanyRead):
    """Esquema para leer una empresa con estadísticas."""
    
    users_count: int = 0
    projects_count: int = 0
    tasks_count: int = 0