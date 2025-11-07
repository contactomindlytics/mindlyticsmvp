"""
Servicio para integraciones de Google: conectar y estado.
"""

from typing import Dict, Any, Optional
import os
from urllib.parse import urlencode
from datetime import datetime, timezone
import json

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.core.logging import get_logger
from src.core.security import decrypt_text
from src.domain.repositories import integration_account_repository, sync_job_log_repository
from src.domain.schemas.sync_job_log import SyncJobLogCreate


GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
logger = get_logger("sync.google")


async def build_google_auth_url(state: str | None = None) -> str:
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
        # state opcional (si el router de integraciones lo genera y setea cookie)
    }
    if state:
        params["state"] = state

    return f"{GOOGLE_AUTH_URL}?" + urlencode(params)


async def connect_google(db: AsyncSession, *, company_id: int, user_id: int) -> Dict[str, Any]:
    """Preparar vínculo con Google: retornar URL de inicio de OAuth y estado actual.
    No devuelve tokens.
    """
    ia = await integration_account_repository.get_by_user_and_provider(
        db,
        company_id=company_id,
        user_id=user_id,
        provider="google",
    )

    # La URL se construye más arriba en el router si se requiere 'state'.
    # Aquí mantenemos compatibilidad por si se llama directo sin state.
    start_url = await build_google_auth_url()

    status = "linked" if ia else "not_linked"
    scopes = ia.scopes if ia else []

    result = {
        "status": status,
        "provider": "google",
        "scopes": scopes,
        "redirect_url": start_url,
    }

    # Log de intento de conexión (programable)
    try:
        await sync_job_log_repository.create(
            db,
            obj_in=SyncJobLogCreate(
                company_id=company_id,
                job_type="google_connect",
                status="completed",
                details={"status": status},
                started_at=datetime.now(timezone.utc),
            ),
        )
    except Exception:
        # visibilizar error si se habilita en settings
        if settings.log_sync_errors:
            logger.error(
                "Sync log insert failed",
                company_id=company_id,
                job_type="google_connect",
                status="completed",
                exc_info=True,
            )

    return result


async def google_status(db: AsyncSession, *, company_id: int, user_id: int) -> Dict[str, Any]:
    """Estado de la integración con Google para el usuario.
    Verifica existencia y metadatos (scopes, tiene refresh_token) sin exponer tokens.
    """
    ia = await integration_account_repository.get_by_user_and_provider(
        db,
        company_id=company_id,
        user_id=user_id,
        provider="google",
    )

    if not ia:
        # Log consulta de estado
        try:
            await sync_job_log_repository.create(
                db,
                obj_in=SyncJobLogCreate(
                    company_id=company_id,
                    job_type="google_status",
                    status="completed",
                    details=str({"linked": False}),
                ),
            )
        except Exception:
            pass
        return {"status": "not_linked", "provider": "google", "scopes": []}

    has_refresh = False
    try:
        payload = json.loads(decrypt_text(ia.encrypted_tokens))
        has_refresh = bool(payload.get("refresh_token"))
    except Exception:
        # Si no se puede descifrar, mantenemos seguridad y no exponemos detalles
        has_refresh = False

    result = {
        "status": "linked",
        "provider": "google",
        "scopes": ia.scopes or [],
        "has_refresh_token": has_refresh,
    }

    try:
        await sync_job_log_repository.create(
            db,
            obj_in=SyncJobLogCreate(
                company_id=company_id,
                job_type="google_status",
                status="completed",
                details={"linked": True, "has_refresh_token": has_refresh},
                started_at=datetime.now(timezone.utc),
            ),
        )
    except Exception:
        if settings.log_sync_errors:
            logger.error(
                "Sync log insert failed",
                company_id=company_id,
                job_type="google_status",
                status="completed",
                exc_info=True,
            )

    return result
