"""
Dependencias de API: current_user() y aislamiento por empresa.
"""

from typing import Tuple
from fastapi import Depends, Request

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.errors import AuthenticationError, AuthorizationError
from src.core.security import verify_jwt
from src.domain.repositories import user_repository


async def current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> Tuple[int, int, str]:
    """Obtener usuario actual desde Authorization Bearer y validar claims.
    Retorna tupla (user_id, company_id, role).
    """
    auth = request.headers.get("Authorization")
    if not auth or not auth.lower().startswith("bearer "):
        raise AuthenticationError("Missing Bearer token", details={"hint": "Provide 'Authorization: Bearer <token>'"})

    token = auth.split(" ", 1)[1]
    payload = verify_jwt(token)

    user_id = payload.get("sub")
    company_id = payload.get("company_id")
    role = payload.get("role", "member")

    if not user_id or company_id is None:
        raise AuthenticationError("Token missing required claims", details={"hint": "Ensure sub and company_id in JWT"})

    # Confirmar usuario existe y concuerda con la empresa
    user = await user_repository.get(db, id=int(user_id))
    if not user:
        raise AuthenticationError("User not found from token")
    if int(user.company_id) != int(company_id):
        raise AuthenticationError("Company mismatch", details={"hint": "Token company_id does not match user"})

    return int(user_id), int(company_id), role


def require_same_company(
    request: Request,
    expected_company_id: int,
    user_ctx: Tuple[int, int, str] = Depends(current_user),
) -> bool:
    """Bloquear acceso cruzado: exige que expected_company_id == company_id del token."""
    _, company_id, _ = user_ctx
    if int(company_id) != int(expected_company_id):
        raise AuthorizationError("Access denied to requested company", details={"hint": "Cross-tenant access blocked"})
    return True