"""
Repositorio para User.
"""

from typing import Optional

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.user import User
from ..schemas.user import UserCreate, UserUpdate
from .base import CompanyOwnedRepository


class UserRepository(CompanyOwnedRepository[User, UserCreate, UserUpdate]):
    """Repositorio para operaciones CRUD de User."""
    
    def __init__(self):
        super().__init__(User)
    
    async def get_by_email(self, db: AsyncSession, *, email: str) -> Optional[User]:
        """
        Obtener un usuario por email.
        
        Args:
            db: Sesión de base de datos
            email: Email del usuario
            
        Returns:
            Usuario encontrado o None
        """
        result = await db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()
    
    async def get_by_email_and_company(
        self,
        db: AsyncSession,
        *,
        email: str,
        company_id: int
    ) -> Optional[User]:
        """
        Obtener un usuario por email y empresa.
        
        Args:
            db: Sesión de base de datos
            email: Email del usuario
            company_id: ID de la empresa
            
        Returns:
            Usuario encontrado o None
        """
        result = await db.execute(
            select(User).where(
                and_(
                    User.email == email,
                    User.company_id == company_id
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def update_last_login(self, db: AsyncSession, *, user: User) -> User:
        """
        Actualizar la fecha de último login del usuario.
        
        Args:
            db: Sesión de base de datos
            user: Usuario a actualizar
            
        Returns:
            Usuario actualizado
        """
        from datetime import datetime, timezone
        user.last_login_at = datetime.now(timezone.utc)
        await db.commit()
        await db.refresh(user)
        return user


# Instancia global del repositorio
user_repository = UserRepository()