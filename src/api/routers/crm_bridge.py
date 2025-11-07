from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.security import verify_jwt
from src.domain.repositories import sync_job_log_repository
from src.domain.schemas.sync_job_log import SyncJobLogCreate


router = APIRouter()


def _paginate(items, page: int, page_size: int):
    total = len(items)
    start = max((page - 1), 0) * page_size
    end = start + page_size
    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "items": items[start:end],
    }


@router.get("/crm/projects/{external_id}", summary="Proyecto por external_id (proxy read-only)", tags=["crm"])
async def crm_get_project(
    request: Request,
    external_id: str,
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

    # Simulación de proxy: metadatos de proyecto
    items = [
        {"id": "proj_1", "external_id": external_id, "name": "CRM Project", "status": "active"},
    ]

    await sync_job_log_repository.create(
        db,
        obj_in=SyncJobLogCreate(
            company_id=company_id,
            job_type="crm_project_fetch",
            status="completed",
            details=str({"external_id": external_id, "count": len(items)}),
        ),
    )

    return JSONResponse(_paginate(items, page, page_size))


@router.get("/crm/tasks", summary="Tareas por proyecto external_id (proxy read-only)", tags=["crm"])
async def crm_get_tasks(
    request: Request,
    project: str,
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

    # Simulación de proxy: metadatos de tareas
    items = [
        {"id": "task_1", "project_external_id": project, "title": "Kickoff", "due_date": None},
        {"id": "task_2", "project_external_id": project, "title": "Spec review", "due_date": None},
    ]

    await sync_job_log_repository.create(
        db,
        obj_in=SyncJobLogCreate(
            company_id=company_id,
            job_type="crm_tasks_fetch",
            status="completed",
            details=str({"project": project, "count": len(items)}),
        ),
    )

    return JSONResponse(_paginate(items, page, page_size))