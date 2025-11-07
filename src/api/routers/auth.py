from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse, JSONResponse
from urllib.parse import urlencode, urlparse
import secrets
import json

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.core.database import get_db
from src.core.errors import ExternalServiceError, ValidationError, AuthenticationError
from src.core.logging import get_logger
from src.core.security import create_session_jwt, encrypt_text, verify_jwt

from src.domain.repositories import (
    company_repository,
    user_repository,
    integration_account_repository,
)
from src.domain.schemas import (
    CompanyCreate,
    UserCreate,
    UserUpdate,
    IntegrationAccountCreate,
    IntegrationAccountUpdate,
)


logger = get_logger(__name__)
router = APIRouter()


GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"


@router.get("/google/start", summary="Iniciar OAuth con Google", tags=["auth"])
def google_start(request: Request):
    state = secrets.token_urlsafe(16)

    scope = " ".join([
        "openid",
        "https://www.googleapis.com/auth/userinfo.email",
        "https://www.googleapis.com/auth/userinfo.profile",
        # Solo metadatos (MVP)
        "https://www.googleapis.com/auth/calendar.readonly",
        "https://www.googleapis.com/auth/drive.metadata.readonly",
        "https://www.googleapis.com/auth/gmail.readonly",
    ])

    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": scope,
        "access_type": "offline",
        "include_granted_scopes": "true",
        "prompt": "consent",
        "state": state,
    }

    auth_url = f"{GOOGLE_AUTH_URL}?" + urlencode(params)
    response = RedirectResponse(url=auth_url, status_code=307)
    # Guardar state en cookie simple para validar el callback (solo dev)
    response.set_cookie("oauth_state", state, httponly=True, secure=False, samesite="lax")
    # Capturar origen del frontend (por navegación) vía Referer y guardarlo
    referer = request.headers.get("Referer")
    if referer:
        try:
            parsed = urlparse(referer)
            frontend_origin = f"{parsed.scheme}://{parsed.hostname}{f':{parsed.port}' if parsed.port else ''}"
            response.set_cookie("frontend_url", frontend_origin, httponly=True, secure=False, samesite="lax")
        except Exception:
            pass
    return response


@router.get("/google/callback", summary="Callback de Google OAuth", tags=["auth"])
async def google_callback(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    from httpx import post, get

    code = request.query_params.get("code")
    state = request.query_params.get("state")
    state_cookie = request.cookies.get("oauth_state")

    if not code:
        raise ValidationError("Missing authorization code", details={"hint": "Provide 'code' from Google redirect"})

    if not state or not state_cookie or state != state_cookie:
        raise ValidationError("Invalid OAuth state", details={"hint": "State mismatch; restart login"})

    data = {
        "code": code,
        "client_id": settings.google_client_id,
        "client_secret": settings.google_client_secret,
        "redirect_uri": settings.google_redirect_uri,
        "grant_type": "authorization_code",
    }

    token_resp = post(GOOGLE_TOKEN_URL, data=data, headers={"Content-Type": "application/x-www-form-urlencoded"})
    if token_resp.status_code != 200:
        raise ExternalServiceError("google_oauth", "Failed to exchange token with Google", details={"hint": "Check client credentials and redirect URI"})

    tokens = token_resp.json()
    access_token = tokens.get("access_token")

    profile = None
    if access_token:
        userinfo_resp = get(
            GOOGLE_USERINFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
        )
        if userinfo_resp.status_code == 200:
            profile = userinfo_resp.json()

    email = profile.get("email") if isinstance(profile, dict) else None
    name = profile.get("name") if isinstance(profile, dict) else None
    picture = profile.get("picture") if isinstance(profile, dict) else None
    hd = profile.get("hd") if isinstance(profile, dict) else None

    if not email:
        raise ValidationError("Google profile missing email", details={"hint": "Ensure 'userinfo.email' scope"})

    # Resolver empresa: usar dominio de email o 'hd' si existe
    domain = email.split("@")[-1] if "@" in email else None
    company_name = (hd or domain or "Personal").strip()

    # Obtener/crear Company
    company = await company_repository.get_by_name(db, name=company_name)
    if not company:
        company = await company_repository.create(db, obj_in=CompanyCreate(name=company_name))

    # Obtener/crear User por email + empresa
    user = await user_repository.get_by_email_and_company(db, email=email, company_id=company.id)
    if user:
        update_in = UserUpdate(name=name or user.name, picture_url=picture or user.picture_url)
        user = await user_repository.update(db, db_obj=user, obj_in=update_in)
        user = await user_repository.update_last_login(db, user=user)
    else:
        create_in = UserCreate(
            company_id=company.id,
            email=email,
            name=name or email.split("@")[0],
            picture_url=picture,
        )
        user = await user_repository.create(db, obj_in=create_in)

    # Crear/actualizar IntegrationAccount para Google con tokens cifrados
    scopes_str = tokens.get("scope") or ""
    scopes = [s for s in scopes_str.split(" ") if s]
    enc_tokens = encrypt_text(json.dumps(tokens))

    ia = await integration_account_repository.get_by_user_and_provider(
        db,
        company_id=company.id,
        user_id=user.id,
        provider="google",
    )
    if ia:
        ia = await integration_account_repository.update(
            db,
            db_obj=ia,
            obj_in=IntegrationAccountUpdate(encrypted_tokens=enc_tokens, scopes=scopes),
        )
    else:
        ia = await integration_account_repository.create(
            db,
            obj_in=IntegrationAccountCreate(
                company_id=company.id,
                user_id=user.id,
                provider="google",
                encrypted_tokens=enc_tokens,
                scopes=scopes,
            ),
        )

    # Emitir JWT propio para la sesión (incluye role)
    auth_token = create_session_jwt(user_id=user.id, company_id=company.id, role=user.role)
    # Redirigir al frontend para que procese el token en /auth/callback
    # Preferir origen capturado dinámicamente en cookie; fallback a FRONTEND_URL/env
    frontend_cookie = request.cookies.get("frontend_url")
    frontend_base = (frontend_cookie or settings.frontend_url or (settings.allowed_origins_list[0] if settings.allowed_origins_list else "http://localhost:5173")).rstrip("/")
    redirect_to = f"{frontend_base}/auth/callback?token={auth_token}"
    return RedirectResponse(url=redirect_to, status_code=307)


@router.get("/me", summary="Perfil del usuario autenticado", tags=["auth"])
async def auth_me(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Devolver perfil del usuario + company_id + role a partir del JWT."""
    auth = request.headers.get("Authorization")
    if not auth or not auth.lower().startswith("bearer "):
        raise AuthenticationError("Missing Bearer token", details={"hint": "Provide 'Authorization: Bearer <token>'"})

    token = auth.split(" ", 1)[1]
    payload = verify_jwt(token)

    user_id = payload.get("sub")
    company_id = payload.get("company_id")
    role = payload.get("role")

    if not user_id or company_id is None:
        raise AuthenticationError("Token missing required claims", details={"hint": "Ensure sub and company_id in JWT"})

    user = await user_repository.get_by_company(db, company_id=int(company_id), id=int(user_id))
    if not user:
        raise AuthenticationError("User not found from token", details={"hint": "User may have been deleted"})

    # Aislamiento por empresa: evitar fugas
    if int(company_id) != int(user.company_id):
        raise AuthenticationError("Company mismatch", details={"hint": "Token company_id does not match user"})

    return JSONResponse(
        {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "role": role or user.role,
            "company_id": user.company_id,
            "picture_url": user.picture_url,
            "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
        }
    )