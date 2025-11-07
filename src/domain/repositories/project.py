"""
Repositorio para Project.
"""

from typing import List

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.project import Project
from ..schemas.project import ProjectCreate, ProjectUpdate
from .base import CompanyOwnedRepository


class ProjectRepository(CompanyOwnedRepository[Project, ProjectCreate, ProjectUpdate]):
    """Repositorio para operaciones CRUD de Project."""
    
    def __init__(self):
        super().__init__(Project)
    
    async def get_by_status(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        status: str
    ) -> List[Project]:
        """
        Obtener proyectos por estado y empresa.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            status: Estado del proyecto
            
        Returns:
            Lista de proyectos
        """
        result = await db.execute(
            select(Project).where(
                and_(
                    Project.company_id == company_id,
                    Project.status == status
                )
            )
        )
        return result.scalars().all()
    
    async def get_active_projects(
        self,
        db: AsyncSession,
        *,
        company_id: int
    ) -> List[Project]:
        """
        Obtener proyectos activos de una empresa.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            
        Returns:
            Lista de proyectos activos
        """
        return await self.get_by_status(db, company_id=company_id, status="active")


# Instancia global del repositorio
project_repository = ProjectRepository()