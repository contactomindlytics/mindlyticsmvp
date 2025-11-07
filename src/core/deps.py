"""
Dependencias comunes para FastAPI.
"""

import uuid
from typing import Optional, Generator
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from .config import settings
from .errors import AuthenticationError, AuthorizationError
from .logging import get_logger

logger = get_logger(__name__)

# Security scheme para JWT
security = HTTPBearer()


def get_request_id(request: Request) -> str:
    """Obtener o generar un ID único para el request."""
    request_id = getattr(request.state, "request_id", None)
    if not request_id:
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
    return request_id


def get_db() -> Generator[Session, None, None]:
    """
    Dependencia para obtener sesión de base de datos.
    TODO: Implementar cuando se configure SQLAlchemy.
    """
    # Placeholder - se implementará cuando se configure la base de datos
    raise NotImplementedError("Database session not configured yet")


def verify_jwt_token(token: str) -> dict:
    """Verificar y decodificar token JWT."""
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=["HS256"]
        )
        return payload
    except JWTError as e:
        logger.warning("JWT verification failed", error=str(e), token_prefix=token[:20])
        raise AuthenticationError("Invalid or expired token")


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    """
    Obtener ID del usuario actual desde el token JWT.
    """
    token = credentials.credentials
    payload = verify_jwt_token(token)
    
    user_id = payload.get("sub")
    if not user_id:
        raise AuthenticationError("Token does not contain user ID")
    
    return user_id


def get_current_user_optional(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> Optional[str]:
    """
    Obtener ID del usuario actual de forma opcional (para endpoints públicos).
    """
    if not credentials:
        return None
    
    try:
        return get_current_user_id(credentials)
    except AuthenticationError:
        # En endpoints opcionales, no lanzamos error si el token es inválido
        return None


def get_current_company_id(
    user_id: str = Depends(get_current_user_id),
    # db: Session = Depends(get_db)  # TODO: Descomentar cuando se configure DB
) -> str:
    """
    Obtener ID de la empresa del usuario actual.
    TODO: Implementar consulta a base de datos.
    """
    # Placeholder - se implementará cuando se configure la base de datos
    # y se tengan los modelos de User y Company
    raise NotImplementedError("Company lookup not implemented yet")


def require_company_access(
    company_id: str,
    current_user_id: str = Depends(get_current_user_id),
    # db: Session = Depends(get_db)  # TODO: Descomentar cuando se configure DB
) -> bool:
    """
    Verificar que el usuario actual tenga acceso a la empresa especificada.
    TODO: Implementar verificación en base de datos.
    """
    # Placeholder - se implementará cuando se configure la base de datos
    # y se tengan los modelos de User, Company y UserCompany
    raise NotImplementedError("Company access verification not implemented yet")


def get_rate_limit_key(
    request: Request,
    user_id: Optional[str] = Depends(get_current_user_optional)
) -> str:
    """
    Generar clave para rate limiting.
    Usa user_id si está disponible, sino IP del cliente.
    """
    if user_id:
        return f"user:{user_id}"
    
    # Obtener IP del cliente
    client_ip = request.client.host
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        client_ip = forwarded_for.split(",")[0].strip()
    
    return f"ip:{client_ip}"


def check_ai_cost_limits(
    user_id: str,
    company_id: str,
    estimated_cost_clp: float,
    # db: Session = Depends(get_db)  # TODO: Descomentar cuando se configure DB
) -> bool:
    """
    Verificar límites de costo de IA para usuario y empresa.
    TODO: Implementar verificación en base de datos.
    """
    # Placeholder - se implementará cuando se configure la base de datos
    # y se tengan los modelos para tracking de costos de IA
    
    # Por ahora, solo verificamos contra los límites configurados
    if estimated_cost_clp > settings.ai_max_cost_per_user_day_clp:
        raise AuthorizationError(
            f"Daily AI cost limit exceeded for user ({settings.ai_max_cost_per_user_day_clp} CLP)"
        )
    
    # TODO: Implementar verificación de límite mensual por empresa
    return True


def get_pagination_params(
    page: int = 1,
    size: int = 20,
    max_size: int = 100
) -> dict:
    """
    Obtener parámetros de paginación validados.
    """
    if page < 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Page must be greater than 0"
        )
    
    if size < 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Size must be greater than 0"
        )
    
    if size > max_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Size cannot exceed {max_size}"
        )
    
    offset = (page - 1) * size
    
    return {
        "page": page,
        "size": size,
        "offset": offset,
        "limit": size
    }


class CommonQueryParams:
    """Parámetros de consulta comunes."""
    
    def __init__(
        self,
        page: int = 1,
        size: int = 20,
        sort_by: Optional[str] = None,
        sort_order: str = "asc"
    ):
        self.pagination = get_pagination_params(page, size)
        self.sort_by = sort_by
        self.sort_order = sort_order.lower()
        
        if self.sort_order not in ["asc", "desc"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="sort_order must be 'asc' or 'desc'"
            )