"""
Repositorio para ChatMessage.
"""

from typing import List, Optional

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.chat_message import ChatMessage
from ..schemas.chat_message import ChatMessageCreate, ChatMessageUpdate
from .base import CompanyOwnedRepository


class ChatMessageRepository(CompanyOwnedRepository[ChatMessage, ChatMessageCreate, ChatMessageUpdate]):
    """Repositorio para operaciones CRUD de ChatMessage."""
    
    def __init__(self):
        super().__init__(ChatMessage)
    
    async def get_by_user(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        user_id: int,
        limit: int = 50
    ) -> List[ChatMessage]:
        """
        Obtener mensajes de chat por usuario.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            user_id: ID del usuario
            limit: Número máximo de mensajes
            
        Returns:
            Lista de mensajes de chat
        """
        result = await db.execute(
            select(ChatMessage).where(
                and_(
                    ChatMessage.company_id == company_id,
                    ChatMessage.user_id == user_id
                )
            ).order_by(ChatMessage.created_at.desc()).limit(limit)
        )
        return result.scalars().all()
    
    async def get_by_mode(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        mode: str
    ) -> List[ChatMessage]:
        """
        Obtener mensajes de chat por modo.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            mode: Modo del chat
            
        Returns:
            Lista de mensajes de chat
        """
        result = await db.execute(
            select(ChatMessage).where(
                and_(
                    ChatMessage.company_id == company_id,
                    ChatMessage.mode == mode
                )
            ).order_by(ChatMessage.created_at.desc())
        )
        return result.scalars().all()
    
    async def get_by_prompt_hash(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        prompt_hash: str
    ) -> Optional[ChatMessage]:
        """
        Obtener el ÚLTIMO mensaje del assistant por hash del prompt.
        
        Nota: Al existir tanto el mensaje del usuario como el del assistant
        con el mismo prompt_hash, usar scalar_one_or_none puede lanzar
        MultipleResultsFound. Para caché, necesitamos el último del assistant.
        
        Returns:
            Mensaje del assistant encontrado o None
        """
        result = await db.execute(
            select(ChatMessage).where(
                and_(
                    ChatMessage.company_id == company_id,
                    ChatMessage.prompt_hash == prompt_hash,
                    ChatMessage.role == "assistant",
                )
            ).order_by(ChatMessage.created_at.desc()).limit(1)
        )
        return result.scalars().first()


# Instancia global del repositorio
chat_message_repository = ChatMessageRepository()