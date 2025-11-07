"""
Repositorio para IntegrationAccount.
"""

from typing import List, Optional

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.integration_account import IntegrationAccount
from ..schemas.integration_account import IntegrationAccountCreate, IntegrationAccountUpdate
from .base import CompanyOwnedRepository


class IntegrationAccountRepository(CompanyOwnedRepository[IntegrationAccount, IntegrationAccountCreate, IntegrationAccountUpdate]):
    """Repositorio para operaciones CRUD de IntegrationAccount."""
    
    def __init__(self):
        super().__init__(IntegrationAccount)
    
    async def get_by_user(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        user_id: int
    ) -> List[IntegrationAccount]:
        """
        Obtener cuentas de integración por usuario.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            user_id: ID del usuario
            
        Returns:
            Lista de cuentas de integración
        """
        result = await db.execute(
            select(IntegrationAccount).where(
                and_(
                    IntegrationAccount.company_id == company_id,
                    IntegrationAccount.user_id == user_id
                )
            )
        )
        return result.scalars().all()
    
    async def get_by_provider(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        provider: str
    ) -> List[IntegrationAccount]:
        """
        Obtener cuentas de integración por proveedor.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            provider: Proveedor de la integración
            
        Returns:
            Lista de cuentas de integración
        """
        result = await db.execute(
            select(IntegrationAccount).where(
                and_(
                    IntegrationAccount.company_id == company_id,
                    IntegrationAccount.provider == provider
                )
            )
        )
        return result.scalars().all()
    
    async def get_by_user_and_provider(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        user_id: int,
        provider: str
    ) -> Optional[IntegrationAccount]:
        """
        Obtener cuenta de integración por usuario y proveedor.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            user_id: ID del usuario
            provider: Proveedor de la integración
            
        Returns:
            Cuenta de integración encontrada o None
        """
        result = await db.execute(
            select(IntegrationAccount).where(
                and_(
                    IntegrationAccount.company_id == company_id,
                    IntegrationAccount.user_id == user_id,
                    IntegrationAccount.provider == provider
                )
            )
        )
        return result.scalar_one_or_none()


# Instancia global del repositorio
integration_account_repository = IntegrationAccountRepository()