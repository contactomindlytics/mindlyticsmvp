from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.security import verify_jwt
from src.domain.services import signals_service


router = APIRouter()


@router.get("/signals/calendar/today", summary="Eventos del día (metadatos)", tags=["signals"])
async def signals_calendar_today(
    request: Request,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
):
    auth = request.headers.get("Authorization")
    if not auth or not auth.lower().startswith("bearer "):
        return JSONResponse(status_code=401, content={"error": "Missing Bearer token"})

    token = auth.split(" ", 1)[1]
    payload = verify_jwt(token)
    company_id = int(payload.get("company_id"))
    user_id = int(payload.get("sub"))

    data = await signals_service.calendar_today(
        db,
        company_id=company_id,
        user_id=user_id,
        page=page,
        page_size=page_size,
    )
    return JSONResponse(data)


@router.get("/signals/drive/recent", summary="Docs recientes por proyecto (metadatos)", tags=["signals"])
async def signals_drive_recent(
    request: Request,
    project_id: int,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
):
    auth = request.headers.get("Authorization")
    if not auth or not auth.lower().startswith("bearer "):
        return JSONResponse(status_code=401, content={"error": "Missing Bearer token"})

    token = auth.split(" ", 1)[1]
    payload = verify_jwt(token)
    company_id = int(payload.get("company_id"))
    user_id = int(payload.get("sub"))

    data = await signals_service.drive_recent(
        db,
        company_id=company_id,
        user_id=user_id,
        project_id=project_id,
        page=page,
        page_size=page_size,
    )
    return JSONResponse(data)


@router.get("/signals/gmail/threads/recent", summary="Hilos recientes (metadatos)", tags=["signals"])
async def signals_gmail_threads_recent(
    request: Request,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
):
    auth = request.headers.get("Authorization")
    if not auth or not auth.lower().startswith("bearer "):
        return JSONResponse(status_code=401, content={"error": "Missing Bearer token"})

    token = auth.split(" ", 1)[1]
    payload = verify_jwt(token)
    company_id = int(payload.get("company_id"))
    user_id = int(payload.get("sub"))

    data = await signals_service.gmail_threads_recent(
        db,
        company_id=company_id,
        user_id=user_id,
        page=page,
        page_size=page_size,
    )
    return JSONResponse(data)