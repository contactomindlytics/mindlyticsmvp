"""
Repositorio para AttachmentLink.
"""

from typing import List

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.attachment_link import AttachmentLink
from ..schemas.attachment_link import AttachmentLinkCreate, AttachmentLinkUpdate
from .base import CompanyOwnedRepository


class AttachmentLinkRepository(CompanyOwnedRepository[AttachmentLink, AttachmentLinkCreate, AttachmentLinkUpdate]):
    """Repositorio para operaciones CRUD de AttachmentLink."""
    
    def __init__(self):
        super().__init__(AttachmentLink)
    
    async def get_by_task(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        task_id: int
    ) -> List[AttachmentLink]:
        """
        Obtener enlaces de adjuntos por tarea.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            task_id: ID de la tarea
            
        Returns:
            Lista de enlaces de adjuntos
        """
        result = await db.execute(
            select(AttachmentLink).where(
                and_(
                    AttachmentLink.company_id == company_id,
                    AttachmentLink.task_id == task_id
                )
            ).order_by(AttachmentLink.created_at.desc())
        )
        return result.scalars().all()
    
    async def get_by_source(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        source: str
    ) -> List[AttachmentLink]:
        """
        Obtener enlaces de adjuntos por fuente.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            source: Fuente del adjunto
            
        Returns:
            Lista de enlaces de adjuntos
        """
        result = await db.execute(
            select(AttachmentLink).where(
                and_(
                    AttachmentLink.company_id == company_id,
                    AttachmentLink.source == source
                )
            ).order_by(AttachmentLink.created_at.desc())
        )
        return result.scalars().all()


# Instancia global del repositorio
attachment_link_repository = AttachmentLinkRepository()