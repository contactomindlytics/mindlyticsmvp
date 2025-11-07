"""
Configuración de logging JSON estructurado con JSON plano a nivel top.
"""

import logging
import sys
from typing import Any, Dict, Optional
import structlog

from .config import settings


def setup_logging() -> None:
    """Configurar logging JSON estructurado y plano (top-level)."""

    # Procesadores para structlog
    processors = [
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,      # agrega "logger"
        structlog.stdlib.add_log_level,        # agrega "level"
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso", key="ts"),  # agrega "ts"
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
    ]

    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # Configurar el logger estándar de Python para usar ProcessorFormatter
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        structlog.stdlib.ProcessorFormatter(
            processor=structlog.processors.JSONRenderer(),
            foreign_pre_chain=[
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                structlog.processors.TimeStamper(fmt="iso", key="ts"),
            ],
        )
    )

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(getattr(logging, settings.log_level))

    logging.getLogger("uvicorn.access").handlers.clear()
    logging.getLogger("uvicorn.access").addHandler(handler)

    if settings.is_development:
        logging.getLogger("httpx").setLevel(logging.WARNING)
        logging.getLogger("httpcore").setLevel(logging.WARNING)


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """Obtener un logger estructurado."""
    return structlog.get_logger(name)


class LoggerMixin:
    """Mixin para agregar logging a las clases."""
    
    @property
    def logger(self) -> structlog.stdlib.BoundLogger:
        """Logger para la clase."""
        return get_logger(self.__class__.__name__)


def log_request_info(
    method: str,
    path: str,
    status_code: int,
    duration_ms: float,
    user_id: Optional[str] = None,
    company_id: Optional[str] = None,
    request_id: Optional[str] = None,
    **kwargs: Any
) -> None:
    """Log información de request de manera estructurada."""
    logger = get_logger("api.request")
    
    log_data = {
        "method": method,
        "path": str(path),
        "status_code": status_code,
        "duration_ms": round(duration_ms, 2),
        "request_id": request_id,
        "user_id": user_id,
        "company_id": company_id,
        **kwargs
    }
    
    # Filtrar valores None
    log_data = {k: v for k, v in log_data.items() if v is not None}
    
    if status_code >= 500:
        logger.error("Request failed", **log_data)
    elif status_code >= 400:
        logger.warning("Request error", **log_data)
    else:
        logger.info("Request completed", **log_data)


def log_business_event(
    event_type: str,
    event_data: Dict[str, Any],
    user_id: Optional[str] = None,
    company_id: Optional[str] = None,
    **kwargs: Any
) -> None:
    """Log eventos de negocio de manera estructurada."""
    logger = get_logger("business.event")
    
    log_data = {
        "event_type": event_type,
        "event_data": event_data,
        "user_id": user_id,
        "company_id": company_id,
        **kwargs
    }
    
    # Filtrar valores None
    log_data = {k: v for k, v in log_data.items() if v is not None}
    
    logger.info("Business event", **log_data)


def log_ai_usage(
    model: str,
    tokens_used: int,
    cost_clp: float,
    user_id: str,
    company_id: str,
    request_type: str = "standard",
    **kwargs: Any
) -> None:
    """Log uso de IA para tracking de costos."""
    logger = get_logger("ai.usage")
    
    log_data = {
        "model": model,
        "tokens_used": tokens_used,
        "cost_clp": round(cost_clp, 2),
        "user_id": user_id,
        "company_id": company_id,
        "request_type": request_type,
        **kwargs
    }
    
    logger.info("AI usage", **log_data)


def log_external_api_call(
    service: str,
    endpoint: str,
    method: str,
    status_code: int,
    duration_ms: float,
    success: bool,
    error_message: Optional[str] = None,
    **kwargs: Any
) -> None:
    """Log llamadas a APIs externas."""
    logger = get_logger("external.api")
    
    log_data = {
        "service": service,
        "endpoint": endpoint,
        "method": method,
        "status_code": status_code,
        "duration_ms": round(duration_ms, 2),
        "success": success,
        "error_message": error_message,
        **kwargs
    }
    
    # Filtrar valores None
    log_data = {k: v for k, v in log_data.items() if v is not None}
    
    if not success:
        logger.error("External API call failed", **log_data)
    else:
        logger.info("External API call completed", **log_data)