from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.security import verify_jwt, encrypt_text
from src.domain.repositories import integration_account_repository, sync_job_log_repository
from src.domain.schemas.integration_account import IntegrationAccountCreate, IntegrationAccountUpdate
from src.domain.schemas.sync_job_log import SyncJobLogCreate


router = APIRouter()


class HubSpotTokenBody(BaseModel):
    token: str = Field(..., description="Token de HubSpot (Private App Token)")


@router.post("/integrations/hubspot/save_key", summary="Guardar token de HubSpot", tags=["integrations"])
async def integrations_hubspot_save_key(
    request: Request,
    body: HubSpotTokenBody,
    db: AsyncSession = Depends(get_db),
):
    auth = request.headers.get("Authorization")
    if not auth or not auth.lower().startswith("bearer "):
        return JSONResponse(status_code=401, content={"error": "Missing Bearer token"})

    token = auth.split(" ", 1)[1]
    payload = verify_jwt(token)

    company_id = int(payload.get("company_id"))
    user_id = int(payload.get("sub"))

    enc_tokens = encrypt_text(body.token)
    scopes = ["private_app_token"]

    ia = await integration_account_repository.get_by_user_and_provider(
        db,
        company_id=company_id,
        user_id=user_id,
        provider="hubspot",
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
                company_id=company_id,
                user_id=user_id,
                provider="hubspot",
                encrypted_tokens=enc_tokens,
                scopes=scopes,
            ),
        )

    await sync_job_log_repository.create(
        db,
        obj_in=SyncJobLogCreate(
            company_id=company_id,
            job_type="hubspot_save_token",
            status="completed",
            details=str({"updated": bool(ia)}),
        ),
    )

    return JSONResponse({"status": "linked", "provider": "hubspot", "scopes": scopes})


@router.get("/integrations/hubspot/status", summary="Estado de integración HubSpot", tags=["integrations"])
async def integrations_hubspot_status(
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

    ia = await integration_account_repository.get_by_user_and_provider(
        db,
        company_id=company_id,
        user_id=user_id,
        provider="hubspot",
    )

    if not ia:
        return JSONResponse({"status": "not_linked", "provider": "hubspot", "scopes": []})

    return JSONResponse({"status": "linked", "provider": "hubspot", "scopes": ia.scopes or []})