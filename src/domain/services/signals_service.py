"""
Servicio de lectura de señales (Calendar/Drive/Gmail) en modo solo metadatos.
Incluye paginación y backoff simple ante cuotas/429.
"""

from typing import Dict, Any, List, Tuple
import asyncio

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.repositories import integration_account_repository, sync_job_log_repository
from src.domain.schemas.sync_job_log import SyncJobLogCreate, SyncJobLogUpdate


def _paginate(items: List[Dict[str, Any]], page: int, page_size: int) -> Dict[str, Any]:
    total = len(items)
    start = max((page - 1), 0) * page_size
    end = start + page_size
    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "items": items[start:end],
    }


async def _log_sync(db: AsyncSession, *, company_id: int, job_type: str, status: str, details: Dict[str, Any]) -> None:
    create_in = SyncJobLogCreate(
        company_id=company_id,
        job_type=job_type,
        status=status,
        details=str(details),
    )
    await sync_job_log_repository.create(db, obj_in=create_in)


async def _backoff_attempts() -> List[float]:
    # backoff exponencial simple (segundos)
    return [0.2, 0.5, 1.0]


async def _simulate_external_fetch(kind: str) -> List[Dict[str, Any]]:
    # Simulación: no leemos contenido, sólo metadatos
    if kind == "calendar_today":
        return [
            {"id": "evt_1", "title": "Daily Standup", "start": "09:00", "end": "09:15", "calendar_id": "primary"},
            {"id": "evt_2", "title": "Client Sync", "start": "11:00", "end": "11:30", "calendar_id": "sales"},
        ]
    if kind == "drive_recent":
        return [
            {"id": "doc_1", "name": "Specs v2", "mime_type": "application/vnd.google-apps.document", "modified_at": "2025-11-05T18:40:00Z"},
            {"id": "sheet_3", "name": "Roadmap", "mime_type": "application/vnd.google-apps.spreadsheet", "modified_at": "2025-11-05T16:10:00Z"},
        ]
    if kind == "gmail_threads_recent":
        return [
            {"id": "thr_77", "snippet": "Re: Meeting notes", "labels": ["INBOX"], "updated_at": "2025-11-05T17:12:00Z"},
            {"id": "thr_12", "snippet": "Proposal draft", "labels": ["STARRED"], "updated_at": "2025-11-05T09:05:00Z"},
        ]
    return []


async def calendar_today(
    db: AsyncSession,
    *,
    company_id: int,
    user_id: int,
    page: int = 1,
    page_size: int = 20,
) -> Dict[str, Any]:
    # Comprobar que existe integración (no usamos tokens aquí, MVP sólo metadatos simulados)
    ia = await integration_account_repository.get_by_user_and_provider(db, company_id=company_id, user_id=user_id, provider="google")
    if not ia:
        await _log_sync(db, company_id=company_id, job_type="calendar_today", status="failed", details={"reason": "not_linked"})
        return _paginate([], page, page_size)

    for delay in await _backoff_attempts():
        await asyncio.sleep(delay)
        items = await _simulate_external_fetch("calendar_today")
        if items:
            await _log_sync(db, company_id=company_id, job_type="calendar_today", status="completed", details={"count": len(items)})
            return _paginate(items, page, page_size)

    await _log_sync(db, company_id=company_id, job_type="calendar_today", status="failed", details={"reason": "empty"})
    return _paginate([], page, page_size)


async def drive_recent(
    db: AsyncSession,
    *,
    company_id: int,
    user_id: int,
    project_id: int,
    page: int = 1,
    page_size: int = 20,
) -> Dict[str, Any]:
    ia = await integration_account_repository.get_by_user_and_provider(db, company_id=company_id, user_id=user_id, provider="google")
    if not ia:
        await _log_sync(db, company_id=company_id, job_type="drive_recent", status="failed", details={"reason": "not_linked"})
        return _paginate([], page, page_size)

    for delay in await _backoff_attempts():
        await asyncio.sleep(delay)
        items = await _simulate_external_fetch("drive_recent")
        # En MVP, filtrado simple por project_id (placeholder): sin contenido
        await _log_sync(db, company_id=company_id, job_type="drive_recent", status="completed", details={"count": len(items), "project_id": project_id})
        return _paginate(items, page, page_size)

    await _log_sync(db, company_id=company_id, job_type="drive_recent", status="failed", details={"reason": "empty", "project_id": project_id})
    return _paginate([], page, page_size)


async def gmail_threads_recent(
    db: AsyncSession,
    *,
    company_id: int,
    user_id: int,
    page: int = 1,
    page_size: int = 20,
) -> Dict[str, Any]:
    ia = await integration_account_repository.get_by_user_and_provider(db, company_id=company_id, user_id=user_id, provider="google")
    if not ia:
        await _log_sync(db, company_id=company_id, job_type="gmail_threads_recent", status="failed", details={"reason": "not_linked"})
        return _paginate([], page, page_size)

    for delay in await _backoff_attempts():
        await asyncio.sleep(delay)
        items = await _simulate_external_fetch("gmail_threads_recent")
        if items:
            await _log_sync(db, company_id=company_id, job_type="gmail_threads_recent", status="completed", details={"count": len(items)})
            return _paginate(items, page, page_size)

    await _log_sync(db, company_id=company_id, job_type="gmail_threads_recent", status="failed", details={"reason": "empty"})
    return _paginate([], page, page_size)