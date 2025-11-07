"""
Repositorio para Company.
"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.company import Company
from ..schemas.company import CompanyCreate, CompanyUpdate
from .base import BaseRepository


class CompanyRepository(BaseRepository[Company, CompanyCreate, CompanyUpdate]):
    """Repositorio para operaciones CRUD de Company."""
    
    def __init__(self):
        super().__init__(Company)
    
    async def get_by_name(self, db: AsyncSession, *, name: str) -> Optional[Company]:
        """
        Obtener una empresa por nombre.
        
        Args:
            db: Sesión de base de datos
            name: Nombre de la empresa
            
        Returns:
            Empresa encontrada o None
        """
        result = await db.execute(select(Company).where(Company.name == name))
        return result.scalar_one_or_none()


# Instancia global del repositorio
company_repository = CompanyRepository()