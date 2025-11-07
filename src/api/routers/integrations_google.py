from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse
from urllib.parse import urlparse
import secrets

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.security import verify_jwt
from src.domain.services.integrations_google_service import connect_google, google_status, build_google_auth_url


router = APIRouter()


@router.post("/integrations/google/connect", summary="Vincular Google (prepara OAuth)", tags=["integrations"])
async def integrations_google_connect(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    auth = request.headers.get("Authorization")
    if not auth or not auth.lower().startswith("bearer "):
        return JSONResponse(status_code=401, content={"error": "Missing Bearer token"})

    token = auth.split(" ", 1)[1]
    payload = verify_jwt(token)

    company_id = int(payload.get("company_id"))
    user_id = int(payload.get("sub"))

    # Generar state y setear cookie para validar en callback
    state = secrets.token_urlsafe(16)
    # Capturar origen del frontend (por navegación) vía Referer y guardarlo
    referer = request.headers.get("Referer")
    frontend_origin = None
    if referer:
        try:
            parsed = urlparse(referer)
            frontend_origin = f"{parsed.scheme}://{parsed.hostname}{f':{parsed.port}' if parsed.port else ''}"
        except Exception:
            frontend_origin = None

    # Construir URL de inicio de OAuth con state
    start_url = await build_google_auth_url(state)

    data = await connect_google(db, company_id=company_id, user_id=user_id)
    data.update({"redirect_url": start_url})

    resp = JSONResponse(data)
    resp.set_cookie("oauth_state", state, httponly=True, secure=False, samesite="lax")
    if frontend_origin:
        resp.set_cookie("frontend_url", frontend_origin, httponly=True, secure=False, samesite="lax")
    return resp


@router.get("/integrations/google/status", summary="Estado de integración Google", tags=["integrations"])
async def integrations_google_status(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    auth = request.headers.get("Authorization")
    if not auth or not auth.lower().startswith("bearer "):
        return JSONResponse(status_code=401, content={"error": "Missing Bearer token"})

    token = auth.split(" ", 1)[1]
    payload = verify_jwt(token)

    company_id = int(payload.get("company_id"))
    user_id = int(payload.get("sub"))

    data = await google_status(db, company_id=company_id, user_id=user_id)
    return JSONResponse(data)