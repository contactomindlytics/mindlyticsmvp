"""
Configuración de base de datos SQLAlchemy.
"""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool
from sqlalchemy.orm import sessionmaker

from .config import settings

# Importar Base desde domain.models
from ..domain.models.base import Base

# Convertir URL a formato asyncpg si es necesario
database_url = settings.supabase_db_uri
if database_url.startswith("postgresql://"):
    database_url = database_url.replace("postgresql://", "postgresql+asyncpg://", 1)

# Crear engine asíncrono
# En producción, mantener el pool por eficiencia; en desarrollo/tests usar NullPool
if settings.is_production:
    engine = create_async_engine(
        database_url,
        echo=settings.debug,
        future=True,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=5,
    )
else:
    engine = create_async_engine(
        database_url,
        echo=settings.debug,
        future=True,
        poolclass=NullPool,
    )

# Crear sessionmaker asíncrono
AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncSession:
    """
    Dependencia para obtener sesión de base de datos asíncrona.
    
    Yields:
        AsyncSession: Sesión de base de datos
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def create_tables():
    """Crear todas las tablas en la base de datos."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def drop_tables():
    """Eliminar todas las tablas de la base de datos."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)