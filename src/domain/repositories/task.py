"""
Repositorio para Task.
"""

from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.task import Task
from ..schemas.task import TaskCreate, TaskUpdate
from .base import CompanyOwnedRepository


class TaskRepository(CompanyOwnedRepository[Task, TaskCreate, TaskUpdate]):
    """Repositorio para operaciones CRUD de Task."""
    
    def __init__(self):
        super().__init__(Task)
    
    async def get_by_project(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        project_id: int
    ) -> List[Task]:
        """
        Obtener tareas por proyecto.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            project_id: ID del proyecto
            
        Returns:
            Lista de tareas
        """
        result = await db.execute(
            select(Task).where(
                and_(
                    Task.company_id == company_id,
                    Task.project_id == project_id
                )
            )
        )
        return result.scalars().all()
    
    async def get_by_assignee(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        assignee_id: int
    ) -> List[Task]:
        """
        Obtener tareas asignadas a un usuario.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            assignee_id: ID del usuario asignado
            
        Returns:
            Lista de tareas
        """
        result = await db.execute(
            select(Task).where(
                and_(
                    Task.company_id == company_id,
                    Task.assignee_id == assignee_id
                )
            )
        )
        return result.scalars().all()
    
    async def get_overdue_tasks(
        self,
        db: AsyncSession,
        *,
        company_id: int
    ) -> List[Task]:
        """
        Obtener tareas vencidas de una empresa.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            
        Returns:
            Lista de tareas vencidas
        """
        now = datetime.now(timezone.utc)
        result = await db.execute(
            select(Task).where(
                and_(
                    Task.company_id == company_id,
                    Task.due_date < now,
                    Task.status.in_(["pending", "in_progress"])
                )
            )
        )
        return result.scalars().all()
    
    async def get_by_status_and_priority(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        status: Optional[str] = None,
        priority: Optional[str] = None
    ) -> List[Task]:
        """
        Obtener tareas por estado y prioridad.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            status: Estado de la tarea (opcional)
            priority: Prioridad de la tarea (opcional)
            
        Returns:
            Lista de tareas
        """
        conditions = [Task.company_id == company_id]
        
        if status:
            conditions.append(Task.status == status)
        if priority:
            conditions.append(Task.priority == priority)
        
        result = await db.execute(select(Task).where(and_(*conditions)))
        return result.scalars().all()


# Instancia global del repositorio
task_repository = TaskRepository()