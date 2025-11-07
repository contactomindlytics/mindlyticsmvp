from typing import Optional

from fastapi import APIRouter, Depends, Path, Query
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.deps import current_user
from src.core.database import get_db
from src.core.deps import get_pagination_params
from src.domain.repositories import task_repository
from src.domain.schemas.task import TaskUpdate


router = APIRouter()


@router.get("/tasks", summary="Listar tareas de la empresa", tags=["tasks"])
async def list_tasks(
    db: AsyncSession = Depends(get_db),
    user_ctx: tuple[int, int, str] = Depends(current_user),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None, pattern="^(pending|in_progress|completed|cancelled)$"),
    priority: Optional[str] = Query(None, pattern="^(low|medium|high|urgent)$"),
    project_id: Optional[int] = Query(None, ge=1),
    assignee_id: Optional[int] = Query(None, ge=1),
):
    user_id, company_id, _role = user_ctx
    pg = get_pagination_params(page=page, size=size)

    filters = {}
    if status:
        filters["status"] = status
    if priority:
        filters["priority"] = priority
    if project_id is not None:
        filters["project_id"] = project_id
    if assignee_id is not None:
        filters["assignee_id"] = assignee_id
    if not filters:
        filters = None

    items = await task_repository.get_multi_by_company(
        db,
        company_id=company_id,
        skip=pg["offset"],
        limit=pg["limit"],
        filters=filters,
    )

    data = []
    for t in items:
        data.append(
            {
                "id": t.id,
                "company_id": t.company_id,
                "project_id": t.project_id,
                "title": t.title,
                "due_date": t.due_date.isoformat() if t.due_date else None,
                "assignee_id": t.assignee_id,
                "status": t.status,
                "priority": t.priority,
            }
        )

    return JSONResponse({"page": page, "size": size, "items": data})


@router.patch("/tasks/{task_id}", summary="Actualizar tarea", tags=["tasks"])
async def update_task(
    task_id: int = Path(..., ge=1),
    body: TaskUpdate = ...,
    db: AsyncSession = Depends(get_db),
    user_ctx: tuple[int, int, str] = Depends(current_user),
):
    user_id, company_id, _role = user_ctx

    db_obj = await task_repository.get_by_company(db, company_id=company_id, id=task_id)
    if not db_obj:
        return JSONResponse(status_code=404, content={"error": "Task not found in your company"})

    updated = await task_repository.update(db, db_obj=db_obj, obj_in=body)
    return JSONResponse(
        {
            "id": updated.id,
            "company_id": updated.company_id,
            "project_id": updated.project_id,
            "title": updated.title,
            "due_date": updated.due_date.isoformat() if updated.due_date else None,
            "assignee_id": updated.assignee_id,
            "status": updated.status,
            "priority": updated.priority,
        }
    )