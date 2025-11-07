"""
Repositorio para AIRun.
"""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import List

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.ai_run import AIRun
from ..schemas.ai_run import AIRunCreate, AIRunUpdate
from .base import CompanyOwnedRepository


class AIRunRepository(CompanyOwnedRepository[AIRun, AIRunCreate, AIRunUpdate]):
    """Repositorio para operaciones CRUD de AIRun."""
    
    def __init__(self):
        super().__init__(AIRun)
    
    async def get_by_user(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        user_id: int
    ) -> List[AIRun]:
        """
        Obtener ejecuciones de IA por usuario.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            user_id: ID del usuario
            
        Returns:
            Lista de ejecuciones de IA
        """
        result = await db.execute(
            select(AIRun).where(
                and_(
                    AIRun.company_id == company_id,
                    AIRun.user_id == user_id
                )
            ).order_by(AIRun.created_at.desc())
        )
        return result.scalars().all()
    
    async def get_daily_cost_by_user(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        user_id: int,
        date: datetime
    ) -> Decimal:
        """
        Obtener costo diario de IA por usuario.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            user_id: ID del usuario
            date: Fecha para calcular el costo
            
        Returns:
            Costo total del día
        """
        # Normalizar a UTC para evitar ambigüedades de tz
        date_utc = date.astimezone(timezone.utc) if date.tzinfo else date.replace(tzinfo=timezone.utc)
        start_date = date_utc.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = start_date + timedelta(days=1)
        
        result = await db.execute(
            select(func.sum(AIRun.cost_clp)).where(
                and_(
                    AIRun.company_id == company_id,
                    AIRun.user_id == user_id,
                    AIRun.created_at >= start_date,
                    AIRun.created_at < end_date
                )
            )
        )
        cost = result.scalar()
        return cost or Decimal('0.0000')
    
    async def get_monthly_cost_by_company(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        year: int,
        month: int
    ) -> Decimal:
        """
        Obtener costo mensual de IA por empresa.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            year: Año
            month: Mes
            
        Returns:
            Costo total del mes
        """
        start_date = datetime(year, month, 1, tzinfo=timezone.utc)
        if month == 12:
            end_date = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
        else:
            end_date = datetime(year, month + 1, 1, tzinfo=timezone.utc)
        
        result = await db.execute(
            select(func.sum(AIRun.cost_clp)).where(
                and_(
                    AIRun.company_id == company_id,
                    AIRun.created_at >= start_date,
                    AIRun.created_at < end_date
                )
            )
        )
        cost = result.scalar()
        return cost or Decimal('0.0000')
    
    async def get_by_model(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        model: str
    ) -> List[AIRun]:
        """
        Obtener ejecuciones de IA por modelo.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            model: Modelo de IA
            
        Returns:
            Lista de ejecuciones de IA
        """
        result = await db.execute(
            select(AIRun).where(
                and_(
                    AIRun.company_id == company_id,
                    AIRun.model == model
                )
            ).order_by(AIRun.created_at.desc())
        )
        return result.scalars().all()


# Instancia global del repositorio
ai_run_repository = AIRunRepository()