"""
Repositorio para SyncJobLog.
"""

from typing import List, Optional

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.sync_job_log import SyncJobLog
from ..schemas.sync_job_log import SyncJobLogCreate, SyncJobLogUpdate
from .base import CompanyOwnedRepository


class SyncJobLogRepository(CompanyOwnedRepository[SyncJobLog, SyncJobLogCreate, SyncJobLogUpdate]):
    """Repositorio para operaciones CRUD de SyncJobLog."""
    
    def __init__(self):
        super().__init__(SyncJobLog)
    
    async def get_by_job_type(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        job_type: str
    ) -> List[SyncJobLog]:
        """
        Obtener logs por tipo de trabajo.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            job_type: Tipo de trabajo
            
        Returns:
            Lista de logs
        """
        result = await db.execute(
            select(SyncJobLog).where(
                and_(
                    SyncJobLog.company_id == company_id,
                    SyncJobLog.job_type == job_type
                )
            ).order_by(SyncJobLog.started_at.desc())
        )
        return result.scalars().all()
    
    async def get_by_status(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        status: str
    ) -> List[SyncJobLog]:
        """
        Obtener logs por estado.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            status: Estado del trabajo
            
        Returns:
            Lista de logs
        """
        result = await db.execute(
            select(SyncJobLog).where(
                and_(
                    SyncJobLog.company_id == company_id,
                    SyncJobLog.status == status
                )
            ).order_by(SyncJobLog.started_at.desc())
        )
        return result.scalars().all()
    
    async def get_running_jobs(
        self,
        db: AsyncSession,
        *,
        company_id: int
    ) -> List[SyncJobLog]:
        """
        Obtener trabajos en ejecución.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            
        Returns:
            Lista de trabajos en ejecución
        """
        return await self.get_by_status(db, company_id=company_id, status="running")
    
    async def get_latest_by_job_type(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        job_type: str
    ) -> Optional[SyncJobLog]:
        """
        Obtener el último log por tipo de trabajo.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            job_type: Tipo de trabajo
            
        Returns:
            Último log encontrado o None
        """
        result = await db.execute(
            select(SyncJobLog).where(
                and_(
                    SyncJobLog.company_id == company_id,
                    SyncJobLog.job_type == job_type
                )
            ).order_by(SyncJobLog.started_at.desc()).limit(1)
        )
        return result.scalar_one_or_none()


# Instancia global del repositorio
sync_job_log_repository = SyncJobLogRepository()