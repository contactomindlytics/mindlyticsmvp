from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Request, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.core.database import get_db
from src.core.security import verify_jwt
from src.domain.repositories import ai_run_repository


router = APIRouter()


@router.get("/limits/budgets", summary="Presupuestos y uso de IA", tags=["ai"])
async def limits_budgets(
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

    now = datetime.now(timezone.utc)
    user_day_spent = await ai_run_repository.get_daily_cost_by_user(db, company_id=company_id, user_id=user_id, date=now)
    company_month_spent = await ai_run_repository.get_monthly_cost_by_company(db, company_id=company_id, year=now.year, month=now.month)

    daily_limit = settings.ai_max_cost_per_user_day_clp
    monthly_limit = settings.ai_max_cost_per_company_month_clp

    return JSONResponse({
        "user_day": {
            "limit_clp": daily_limit,
            "spent_clp": float(user_day_spent),
            "remaining_clp": float(daily_limit - float(user_day_spent)),
            "over_limit": float(user_day_spent) >= daily_limit,
        },
        "company_month": {
            "limit_clp": monthly_limit,
            "spent_clp": float(company_month_spent),
            "remaining_clp": float(monthly_limit - float(company_month_spent)),
            "over_limit": float(company_month_spent) >= monthly_limit,
        },
    })


@router.get("/metrics/ai/costs", summary="Métricas de costos IA", tags=["ai"])
async def metrics_ai_costs(
    request: Request,
    group_by: Literal["user", "company"] = Query(...),
    window: Literal["day", "month"] = Query(...),
    db: AsyncSession = Depends(get_db),
):
    auth = request.headers.get("Authorization")
    if not auth or not auth.lower().startswith("bearer "):
        return JSONResponse(status_code=401, content={"error": "Missing Bearer token"})

    token = auth.split(" ", 1)[1]
    payload = verify_jwt(token)
    company_id = int(payload.get("company_id"))
    user_id = int(payload.get("sub"))

    now = datetime.now(timezone.utc)

    if group_by == "user" and window == "day":
        spent = await ai_run_repository.get_daily_cost_by_user(db, company_id=company_id, user_id=user_id, date=now)
        return JSONResponse({"group_by": "user", "window": "day", "user_id": user_id, "spent_clp": float(spent)})
    if group_by == "company" and window == "month":
        spent = await ai_run_repository.get_monthly_cost_by_company(db, company_id=company_id, year=now.year, month=now.month)
        return JSONResponse({"group_by": "company", "window": "month", "company_id": company_id, "spent_clp": float(spent)})

    return JSONResponse(status_code=400, content={"error": "Unsupported group_by/window combination"})