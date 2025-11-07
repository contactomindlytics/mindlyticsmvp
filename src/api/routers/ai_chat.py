from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.security import verify_jwt
from src.domain.services.ai_orchestrator_service import orchestrate_chat


router = APIRouter()


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=10000)
    project_id: Optional[int] = None
    task_id: Optional[int] = None
    want_premium: bool = False


@router.post("/ai/chat", summary="Chat con IA (orquestador con guardrails)", tags=["ai"])
async def ai_chat(
    request: Request,
    body: ChatRequest,
    db: AsyncSession = Depends(get_db),
):
    auth = request.headers.get("Authorization")
    if not auth or not auth.lower().startswith("bearer "):
        return JSONResponse(status_code=401, content={"error": "Missing Bearer token"})

    token = auth.split(" ", 1)[1]
    payload = verify_jwt(token)

    company_id = int(payload.get("company_id"))
    user_id = int(payload.get("sub"))

    data = await orchestrate_chat(
        db,
        company_id=company_id,
        user_id=user_id,
        message=body.message,
        want_premium=body.want_premium,
        project_id=body.project_id,
        task_id=body.task_id,
    )
    return JSONResponse(data)