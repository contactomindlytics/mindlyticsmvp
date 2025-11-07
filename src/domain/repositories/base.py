"""
Repositorio base para operaciones CRUD.
"""

from typing import Any, Dict, Generic, List, Optional, Type, TypeVar
import json

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.base import Base

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType")
UpdateSchemaType = TypeVar("UpdateSchemaType")


class BaseRepository(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """Repositorio base con operaciones CRUD genéricas."""
    
    def __init__(self, model: Type[ModelType]):
        """
        Inicializar repositorio con el modelo.
        
        Args:
            model: Clase del modelo SQLAlchemy
        """
        self.model = model
    
    async def get(self, db: AsyncSession, id: int) -> Optional[ModelType]:
        """
        Obtener un registro por ID.
        
        Args:
            db: Sesión de base de datos
            id: ID del registro
            
        Returns:
            Registro encontrado o None
        """
        result = await db.execute(select(self.model).where(self.model.id == id))
        return result.scalar_one_or_none()
    
    async def get_multi(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[ModelType]:
        """
        Obtener múltiples registros con paginación y filtros.
        
        Args:
            db: Sesión de base de datos
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            filters: Filtros adicionales
            
        Returns:
            Lista de registros
        """
        query = select(self.model)
        
        if filters:
            conditions = []
            for key, value in filters.items():
                if hasattr(self.model, key) and value is not None:
                    conditions.append(getattr(self.model, key) == value)
            if conditions:
                query = query.where(and_(*conditions))
        
        query = query.offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()
    
    async def create(self, db: AsyncSession, *, obj_in: CreateSchemaType) -> ModelType:
        """
        Crear un nuevo registro.
        
        Args:
            db: Sesión de base de datos
            obj_in: Datos para crear el registro
            
        Returns:
            Registro creado
        """
        obj_data = obj_in.model_dump() if hasattr(obj_in, 'model_dump') else obj_in.dict()
        # Normalizar campos que puedan ser dicts hacia JSON string (ej. 'details')
        for key, value in list(obj_data.items()):
            if isinstance(value, dict):
                obj_data[key] = json.dumps(value, ensure_ascii=False)
        db_obj = self.model(**obj_data)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: ModelType,
        obj_in: UpdateSchemaType
    ) -> ModelType:
        """
        Actualizar un registro existente.
        
        Args:
            db: Sesión de base de datos
            db_obj: Registro existente
            obj_in: Datos para actualizar
            
        Returns:
            Registro actualizado
        """
        obj_data = obj_in.model_dump(exclude_unset=True) if hasattr(obj_in, 'model_dump') else obj_in.dict(exclude_unset=True)
        
        for field, value in obj_data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)
        
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def delete(self, db: AsyncSession, *, id: int) -> Optional[ModelType]:
        """
        Eliminar un registro por ID.
        
        Args:
            db: Sesión de base de datos
            id: ID del registro a eliminar
            
        Returns:
            Registro eliminado o None si no existe
        """
        db_obj = await self.get(db, id)
        if db_obj:
            await db.delete(db_obj)
            await db.commit()
        return db_obj


class CompanyOwnedRepository(BaseRepository[ModelType, CreateSchemaType, UpdateSchemaType]):
    """Repositorio base para entidades que pertenecen a una empresa."""
    
    async def get(self, db: AsyncSession, id: int) -> Optional[ModelType]:
        """Bloquear acceso sin company_id.
        Use get_by_company(db, company_id=..., id=...).
        """
        from src.core.errors import AuthorizationError
        raise AuthorizationError(
            "Repository method requires company_id",
            details={"hint": "Use get_by_company(company_id=..., id=...)"},
        )

    async def get_multi(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[ModelType]:
        """Bloquear listado sin company_id.
        Use get_multi_by_company(db, company_id=..., ...).
        """
        from src.core.errors import AuthorizationError
        raise AuthorizationError(
            "Repository method requires company_id",
            details={"hint": "Use get_multi_by_company(company_id=..., ...)"},
        )
    
    async def get_by_company(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        id: int
    ) -> Optional[ModelType]:
        """
        Obtener un registro por ID y company_id.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            id: ID del registro
            
        Returns:
            Registro encontrado o None
        """
        result = await db.execute(
            select(self.model).where(
                and_(
                    self.model.id == id,
                    self.model.company_id == company_id
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def get_multi_by_company(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        skip: int = 0,
        limit: int = 100,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[ModelType]:
        """
        Obtener múltiples registros de una empresa con paginación y filtros.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            filters: Filtros adicionales
            
        Returns:
            Lista de registros
        """
        query = select(self.model).where(self.model.company_id == company_id)
        
        if filters:
            conditions = []
            for key, value in filters.items():
                if hasattr(self.model, key) and value is not None:
                    conditions.append(getattr(self.model, key) == value)
            if conditions:
                query = query.where(and_(*conditions))
        
        query = query.offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()
    
    async def delete_by_company(
        self,
        db: AsyncSession,
        *,
        company_id: int,
        id: int
    ) -> Optional[ModelType]:
        """
        Eliminar un registro por ID y company_id.
        
        Args:
            db: Sesión de base de datos
            company_id: ID de la empresa
            id: ID del registro a eliminar
            
        Returns:
            Registro eliminado o None si no existe
        """
        db_obj = await self.get_by_company(db, company_id=company_id, id=id)
        if db_obj:
            await db.delete(db_obj)
            await db.commit()
        return db_obj

    async def delete(self, db: AsyncSession, *, id: int) -> Optional[ModelType]:
        """Bloquear delete sin company_id.
        Use delete_by_company(db, company_id=..., id=...).
        """
        from src.core.errors import AuthorizationError
        raise AuthorizationError(
            "Repository method requires company_id",
            details={"hint": "Use delete_by_company(company_id=..., id=...)"},
        )