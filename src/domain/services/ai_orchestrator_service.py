from __future__ import annotations

"""
Servicio de orquestación de IA con guardrails de costo, caché por día y
selección de modo (standard/premium) según reglas y presupuesto.
"""

import hashlib
import re
from datetime import datetime, timezone
from decimal import Decimal
from typing import Dict, List, Optional, Tuple
import httpx

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.core.errors import AIServiceError
from src.domain.repositories import ai_run_repository, chat_message_repository
from src.domain.schemas.ai_run import AIRunCreate
from src.domain.schemas.chat_message import ChatMessageCreate


# Tarifas estimadas por 1K tokens (CLP). Ajustables si se agregan a settings.
CHEAP_RATE_PER_1K = Decimal("0.3000")
PREMIUM_RATE_PER_1K = Decimal("2.0000")


def _estimate_tokens(message: str) -> Tuple[int, int]:
    """Estimación simple de tokens in/out basada en longitud.
    - tokens_in: aprox 1 token por 4 caracteres
    - tokens_out: 1.5x de entrada
    """
    tin = max(1, len(message) // 4)
    tout = max(1, int(tin * 1.5))
    return tin, tout


def _detect_tools(message: str) -> List[str]:
    """Detección básica de herramientas utilizadas según keywords."""
    m = message.lower()
    tools = []
    if any(k in m for k in ["calendar", "calendario", "evento"]):
        tools.append("calendar")
    if any(k in m for k in ["drive", "documento", "doc", "archivo"]):
        tools.append("drive")
    if any(k in m for k in ["crm", "cliente", "oportunidad"]):
        tools.append("crm")
    return tools


def _is_operational_or_structured(message: str) -> bool:
    """Heurística ajustada para reducir falsos positivos.
    - Operativo si es corto (<= 100 chars)
    - Imperativo claro al inicio y relativamente corto (<= 140 chars)
    - Enumeraciones explícitas (1), 2., 3-) o líneas numeradas
    - Evitar marcar como operativo prompts largos descriptivos con números sueltos
    """
    m = message.strip()
    ml = m.lower()
    length = len(m)

    if length <= 100:
        return True

    imperative_prefixes = ["crea", "genera", "resume", "lista", "planifica", "programa", "actualiza"]
    if any(ml.startswith(p) for p in imperative_prefixes) and length <= 140:
        return True

    # Patrón de enumeraciones: 1), 2., 3- o líneas iniciadas con números+delimitador
    enum_pattern = re.compile(r"(^|\n)\s*\d+\s*[\)\.-]\s", re.MULTILINE)
    if enum_pattern.search(m):
        return True

    return False


def _prompt_hash(company_id: int, message: str, now: Optional[datetime] = None) -> str:
    """Hash por día: company_id + YYYY-MM-DD + mensaje."""
    now = now or datetime.now(timezone.utc)
    day_key = now.strftime("%Y-%m-%d")
    h = hashlib.sha256(f"{company_id}:{day_key}:{message}".encode("utf-8")).hexdigest()
    return h


async def _get_budgets(db: AsyncSession, company_id: int, user_id: int, today: datetime) -> Tuple[Decimal, Decimal]:
    """Obtener gasto actual: usuario/día y empresa/mes."""
    user_day = await ai_run_repository.get_daily_cost_by_user(db, company_id=company_id, user_id=user_id, date=today)
    company_month = await ai_run_repository.get_monthly_cost_by_company(db, company_id=company_id, year=today.year, month=today.month)
    return user_day, company_month


def _estimate_cost_clp(tokens_in: int, tokens_out: int, premium: bool) -> Decimal:
    total_tokens = Decimal(tokens_in + tokens_out)
    rate = PREMIUM_RATE_PER_1K if premium else CHEAP_RATE_PER_1K
    return (total_tokens / Decimal(1000)) * rate


async def orchestrate_chat(
    db: AsyncSession,
    *,
    company_id: int,
    user_id: int,
    message: str,
    want_premium: bool = False,
    project_id: Optional[int] = None,
    task_id: Optional[int] = None,
) -> Dict:
    """
    Orquestar respuesta de chat con reglas, presupuesto y caché por día.
    - Regla: mensajes operativos/estructurados → modo estándar.
    - Premium solo si want_premium y el presupuesto lo permite.
    - Caché: company_id + prompt_hash + día.
    - Cost tracking: se registra en ai_runs.
    """
    now = datetime.now(timezone.utc)
    prompt_hash = _prompt_hash(company_id, message, now)

    # Caché: buscar respuesta previa del día por hash
    cached_msg = await chat_message_repository.get_by_prompt_hash(db, company_id=company_id, prompt_hash=prompt_hash)
    if cached_msg:
        # Evitar devolver placeholders antiguos: si el contenido parece un placeholder, no usar caché
        if cached_msg.content.strip().startswith("[Modo") and "Respuesta a:" in cached_msg.content:
            cached_msg = None
    if cached_msg:
        # Registrar ejecución cacheada con costo 0
        tin, tout = _estimate_tokens(message)
        await ai_run_repository.create(
            db,
            obj_in=AIRunCreate(
                company_id=company_id,
                user_id=user_id,
                model=settings.ai_cheap_model,
                tokens_in=tin,
                tokens_out=0,
                cost_clp=Decimal("0.00"),
                cached=True,
            ),
        )
        return {
            "answer": cached_msg.content,
            "mode_used": cached_msg.mode,
            "tools_used": [],
            "cost_estimate_clp": float(Decimal("0.00")),
            "cached": True,
            "explanation": "Respuesta recuperada desde caché diaria por prompt_hash.",
        }

    # Registrar mensaje del usuario
    await chat_message_repository.create(
        db,
        obj_in=ChatMessageCreate(
            company_id=company_id,
            user_id=user_id,
            role="user",
            mode="standard",
            content=message,
            prompt_hash=prompt_hash,
        ),
    )

    # Selección de modo/modelo con guardrails
    is_operational = _is_operational_or_structured(message)
    preferred_premium = want_premium and not is_operational

    tin, tout = _estimate_tokens(message)
    premium_estimated_cost = _estimate_cost_clp(tin, tout, premium=True)
    standard_estimated_cost = _estimate_cost_clp(tin, tout, premium=False)

    user_day_spent, company_month_spent = await _get_budgets(db, company_id, user_id, now)

    # Límites
    user_day_limit = Decimal(settings.ai_max_cost_per_user_day_clp)
    company_month_limit = Decimal(settings.ai_max_cost_per_company_month_clp)

    force_standard_reason: Optional[str] = None
    if preferred_premium:
        if user_day_spent + premium_estimated_cost > user_day_limit:
            force_standard_reason = "Se supera el tope diario del usuario; se fuerza estándar."
        elif company_month_spent + premium_estimated_cost > company_month_limit:
            force_standard_reason = "Se supera el tope mensual de la empresa; se fuerza estándar."

    use_premium = preferred_premium and force_standard_reason is None
    model = settings.ai_premium_model if use_premium else settings.ai_cheap_model
    mode_used = "premium" if use_premium else "standard"

    tools_used = _detect_tools(message)

    # Intentar respuesta real del proveedor de IA
    # Inicializa respuesta para evitar UnboundLocalError si fallan proveedor y fallback
    answer: str = ""
    used_tin: int = tin
    used_tout: int = tout
    provider_error: Optional[str] = None
    try:
        if settings.ai_provider.lower() == "openai":
            answer, used_tin, used_tout = await _call_openai_chat(model=model, message=message)
        else:
            # Si hay otro proveedor configurado, por ahora usar placeholder
            raise AIServiceError(f"Proveedor de IA no soportado: {settings.ai_provider}")
    except Exception as e:
        provider_error = str(e)
        # Intento de recuperación: probar el modelo alterno si está permitido por presupuesto
        alt_model = None
        alt_mode_used = mode_used
        try_alt = False

        if settings.ai_provider.lower() == "openai":
            if use_premium:
                # Falló premium → intentar estándar (barato)
                if settings.ai_cheap_model and settings.ai_cheap_model != model:
                    alt_model = settings.ai_cheap_model
                    alt_mode_used = "standard"
                    try_alt = True
            else:
                # Falló estándar → intentar premium sólo si no rompe límites
                if settings.ai_premium_model and settings.ai_premium_model != model:
                    # Validar límites antes de intentar premium
                    alt_premium_cost = _estimate_cost_clp(tin, tout, premium=True)
                    if (user_day_spent + alt_premium_cost <= user_day_limit) and (company_month_spent + alt_premium_cost <= company_month_limit):
                        alt_model = settings.ai_premium_model
                        alt_mode_used = "premium"
                        try_alt = True

        if try_alt and alt_model:
            try:
                answer, used_tin, used_tout = await _call_openai_chat(model=alt_model, message=message)
                # Si el alterno funcionó, actualizar variables de modo/modelo
                mode_used = alt_mode_used
                model = alt_model
                provider_error = f"primario:{provider_error}"
            except Exception as e2:
                provider_error = f"alterno:{str(e2)} | primario:{provider_error}"

        # Si seguimos sin respuesta, usar placeholder para no romper la UX
        if not answer:
            answer = (
                f"[Modo {mode_used}] Respuesta a: '{message[:200]}'"
                + (f". Herramientas: {', '.join(tools_used)}" if tools_used else "")
            )

    # Registrar respuesta del assistant
    await chat_message_repository.create(
        db,
        obj_in=ChatMessageCreate(
            company_id=company_id,
            user_id=user_id,
            role="assistant",
            mode=mode_used,
            content=answer,
            prompt_hash=prompt_hash,
        ),
    )

    # Registrar costo (estimado) en ai_runs
    # Si logramos obtener tokens reales del proveedor, recalcular costo; si no, usar estimado
    if used_tin is not None and used_tout is not None:
        est_cost = _estimate_cost_clp(used_tin, used_tout, premium=use_premium)
    else:
        est_cost = premium_estimated_cost if use_premium else standard_estimated_cost
    await ai_run_repository.create(
        db,
        obj_in=AIRunCreate(
            company_id=company_id,
            user_id=user_id,
            model=model,
            tokens_in=used_tin,
            tokens_out=used_tout,
            cost_clp=est_cost.quantize(Decimal("0.01")),
            cached=False,
        ),
    )

    explanation_parts = []
    if is_operational:
        explanation_parts.append("Mensaje operativo/estructurado → estándar por regla.")
    if force_standard_reason:
        explanation_parts.append(force_standard_reason)
    if use_premium:
        explanation_parts.append("Premium habilitado por want_premium y presupuesto disponible.")

    return {
        "answer": answer,
        "mode_used": mode_used,
        "tools_used": tools_used,
        "cost_estimate_clp": float(est_cost),
        "cached": False,
        "explanation": (
            (" ".join(explanation_parts) if explanation_parts else "Reglas aplicadas sin restricciones de presupuesto.")
            + (f" Fallback por proveedor: {provider_error}" if provider_error else "")
        ),
    }


async def _call_openai_chat(*, model: str, message: str) -> Tuple[str, int, int]:
    """Llamada mínima al endpoint de chat del proveedor para obtener una respuesta real.

    Devuelve el texto de respuesta y tokens usados (prompt/completion) si están disponibles.
    """
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.openai_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "Eres un asistente útil y conciso. Responde en español cuando sea apropiado."
            },
            {"role": "user", "content": message},
        ],
        "temperature": 0.7,
    }
    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.post(url, headers=headers, json=payload)
    if resp.status_code >= 400:
        raise AIServiceError(f"{resp.status_code} {resp.text[:200]}", model=model)
    data = resp.json()
    content = (
        (data.get("choices") or [{}])[0].get("message", {}).get("content")
        or ""
    ).strip()
    usage = data.get("usage") or {}
    prompt_tokens = int(usage.get("prompt_tokens") or 0)
    completion_tokens = int(usage.get("completion_tokens") or 0)
    return content, prompt_tokens, completion_tokens