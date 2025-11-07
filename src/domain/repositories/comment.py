"""
Repositorio para Comment.
"""

from typing import List

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.comment import Comment
from ..schemas.comment import CommentCreate, CommentUpdate
from .base import CompanyOwnedRepository


class CommentRepository(CompanyOwnedRepository[Comment, CommentCreate, CommentUpdate]):
    """Repositorio para operaciones CRUD de Comment."""
    
    def __init__(self):
        super().__init__(Comment)
    
    async def get_by_task(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        task_id: int
    ) -> List[Comment]:
        """
        Obtener comentarios por tarea.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            task_id: ID de la tarea
            
        Returns:
            Lista de comentarios
        """
        result = await db.execute(
            select(Comment).where(
                and_(
                    Comment.company_id == company_id,
                    Comment.task_id == task_id
                )
            ).order_by(Comment.created_at.desc())
        )
        return result.scalars().all()
    
    async def get_by_author(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        author_id: int
    ) -> List[Comment]:
        """
        Obtener comentarios por autor.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            author_id: ID del autor
            
        Returns:
            Lista de comentarios
        """
        result = await db.execute(
            select(Comment).where(
                and_(
                    Comment.company_id == company_id,
                    Comment.author_id == author_id
                )
            ).order_by(Comment.created_at.desc())
        )
        return result.scalars().all()


# Instancia global del repositorio
comment_repository = CommentRepository()