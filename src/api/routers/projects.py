from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.deps import current_user
from src.core.database import get_db
from src.core.deps import get_pagination_params
from src.domain.repositories import project_repository
from src.domain.schemas.project import ProjectCreate


router = APIRouter()


@router.get("/projects", summary="Listar proyectos de la empresa", tags=["projects"])
async def list_projects(
    db: AsyncSession = Depends(get_db),
    user_ctx: tuple[int, int, str] = Depends(current_user),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None, pattern="^(active|completed|paused|cancelled)$"),
):
    user_id, company_id, _role = user_ctx
    pg = get_pagination_params(page=page, size=size)

    filters = {"status": status} if status else None
    items = await project_repository.get_multi_by_company(
        db,
        company_id=company_id,
        skip=pg["offset"],
        limit=pg["limit"],
        filters=filters,
    )

    data = [
        {
            "id": p.id,
            "company_id": p.company_id,
            "name": p.name,
            "client_alias": p.client_alias,
            "status": p.status,
        }
        for p in items
    ]

    return JSONResponse({"page": page, "size": size, "items": data})


@router.post("/projects", summary="Crear proyecto", tags=["projects"])
async def create_project(
    body: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    user_ctx: tuple[int, int, str] = Depends(current_user),
):
    user_id, company_id, _role = user_ctx
    # Asegurar aislamiento por empresa: forzar company_id del token
    payload = ProjectCreate(
        company_id=company_id,
        name=body.name,
        client_alias=body.client_alias,
        status=body.status,
    )

    created = await project_repository.create(db, obj_in=payload)
    return JSONResponse(
        {
            "id": created.id,
            "company_id": created.company_id,
            "name": created.name,
            "client_alias": created.client_alias,
            "status": created.status,
        }
    )