from fastapi import APIRouter, Request, HTTPException, Depends
from fastapi.responses import RedirectResponse, JSONResponse
from urllib.parse import urlencode
import secrets
import json
from datetime import datetime, timedelta, timezone

from src.core.config import settings
from src.core.database import get_db
from jose import jwt
from sqlalchemy.ext.asyncio import AsyncSession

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


router = APIRouter()


GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"


@router.get("/google/login", summary="Iniciar OAuth con Google")
def google_login(request: Request):
    state = secrets.token_urlsafe(16)

    scope = " ".join([
        "openid",
        "https://www.googleapis.com/auth/userinfo.email",
        "https://www.googleapis.com/auth/userinfo.profile",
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
    return response


@router.get("/google/callback", summary="Callback de Google OAuth")
async def google_callback(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    from httpx import post

    code = request.query_params.get("code")
    state = request.query_params.get("state")
    state_cookie = request.cookies.get("oauth_state")

    if not code:
        raise HTTPException(status_code=400, detail="Missing authorization code")

    if not state or not state_cookie or state != state_cookie:
        raise HTTPException(status_code=400, detail="Invalid OAuth state")

    data = {
        "code": code,
        "client_id": settings.google_client_id,
        "client_secret": settings.google_client_secret,
        "redirect_uri": settings.google_redirect_uri,
        "grant_type": "authorization_code",
    }

    token_resp = post(GOOGLE_TOKEN_URL, data=data, headers={"Content-Type": "application/x-www-form-urlencoded"})
    if token_resp.status_code != 200:
        raise HTTPException(status_code=400, detail="Failed to exchange token with Google")

    tokens = token_resp.json()
    access_token = tokens.get("access_token")
    id_token = tokens.get("id_token")

    profile = None
    if access_token:
        userinfo_resp = post(
            GOOGLE_USERINFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
        )
        # Algunos endpoints de userinfo esperan GET, soportamos ambas variantes
        if userinfo_resp.status_code != 200:
            from httpx import get
            userinfo_resp = get(
                GOOGLE_USERINFO_URL,
                headers={"Authorization": f"Bearer {access_token}"},
            )
        if userinfo_resp.status_code == 200:
            profile = userinfo_resp.json()

    # Validar perfil y extraer campos
    email = profile.get("email") if isinstance(profile, dict) else None
    name = profile.get("name") if isinstance(profile, dict) else None
    picture = profile.get("picture") if isinstance(profile, dict) else None
    hd = profile.get("hd") if isinstance(profile, dict) else None

    if not email:
        raise HTTPException(status_code=400, detail="Google profile missing email")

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
        # Actualizar datos básicos si cambiaron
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

    # Crear/actualizar IntegrationAccount para Google
    scopes_str = tokens.get("scope") or ""
    scopes = [s for s in scopes_str.split(" ") if s]
    enc_tokens = json.dumps(tokens)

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

    # Emitir JWT propio para la sesión
    now = datetime.now(timezone.utc)
    exp = now + timedelta(minutes=settings.jwt_exp_min)
    payload = {
        "sub": str(user.id),
        "company_id": company.id,
        "email": user.email,
        "name": user.name,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    auth_token = jwt.encode(payload, settings.secret_key, algorithm="HS256")

    # No devolvemos tokens de Google por seguridad; retornamos metadatos y nuestro JWT
    return JSONResponse(
        {
            "message": "Google account linked and session established",
            "provider": "google",
            "token_obtained": bool(access_token or id_token),
            "has_refresh_token": bool(tokens.get("refresh_token")),
            "user": {
                "id": user.id,
                "email": user.email,
                "name": user.name,
                "picture_url": user.picture_url,
            },
            "company": {
                "id": company.id,
                "name": company.name,
            },
            "integration": {
                "id": ia.id,
                "provider": ia.provider,
                "scopes": ia.scopes,
            },
            "auth_token": auth_token,
        }
    )