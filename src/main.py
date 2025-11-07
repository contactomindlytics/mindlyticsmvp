"""
Aplicación principal de MindLytics MVP.
"""

import time
import uuid
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.core.config import settings
from src.core.database import engine
from src.core.logging import setup_logging, log_request_info, get_logger
from src.core.rate_limit import RateLimiter, make_rate_limit_middleware
from src.core.errors import (
    MindLyticsException,
    mindlytics_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    general_exception_handler,
)

# Configurar logging al importar
setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestión del ciclo de vida de la aplicación."""
    # Startup
    logger.info(
        "Starting MindLytics MVP",
        app_name=settings.app_name,
        app_version=settings.app_version,
        app_env=settings.app_env
    )
    
    yield
    
    # Shutdown
    try:
        await engine.dispose()
        logger.info("DB engine disposed cleanly")
    except Exception:
        # No bloquear el shutdown si hay errores al cerrar
        logger.error("DB engine dispose failed", exc_info=True)
    logger.info("Shutting down MindLytics MVP")


# Crear aplicación FastAPI
app = FastAPI(
    title=settings.app_name,
    description="Backend MVP para MindLytics - SaaS con integraciones de Google y ruteo de IA",
    version=settings.app_version,
    docs_url="/docs" if settings.is_development else None,
    redoc_url="/redoc" if settings.is_development else None,
    openapi_url="/openapi.json" if settings.is_development else None,
    lifespan=lifespan,
    openapi_tags=[
        {
            "name": "health",
            "description": "Endpoints de salud y estado del sistema"
        },
        {
            "name": "auth",
            "description": "Autenticación y autorización"
        },
        {
            "name": "companies",
            "description": "Gestión de empresas y workspaces"
        },
        {
            "name": "users",
            "description": "Gestión de usuarios"
        },
        {
            "name": "google",
            "description": "Integraciones con Google (Calendar, Drive, Gmail)"
        },
        {
            "name": "ai",
            "description": "Servicios de IA y análisis"
        },
        {
            "name": "crm",
            "description": "Integración con CRM externo"
        },
        {
            "name": "sync",
            "description": "Sincronización de datos"
        }
    ]
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting (por usuario/empresa)
_rate_limiter = RateLimiter(
    per_minute=settings.rate_limit_per_minute,
    per_hour=settings.rate_limit_per_hour,
)
app.middleware("http")(make_rate_limit_middleware(_rate_limiter))


# Middleware para logging de requests
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Middleware para logging de requests."""
    # Generar ID único para el request
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    
    # Agregar headers de respuesta
    start_time = time.time()
    
    try:
        response = await call_next(request)
        
        # Calcular duración
        duration_ms = (time.time() - start_time) * 1000
        
        # Log del request
        log_request_info(
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=duration_ms,
            request_id=request_id,
            user_agent=request.headers.get("user-agent"),
            client_ip=request.client.host
        )
        
        # Agregar headers de respuesta
        response.headers["X-Request-ID"] = request_id
        
        return response
        
    except Exception as e:
        # Log de errores no capturados
        duration_ms = (time.time() - start_time) * 1000
        
        logger.error(
            "Request failed with unhandled exception",
            method=request.method,
            url=str(request.url),
            duration_ms=duration_ms,
            request_id=request_id,
            exception_type=type(e).__name__,
            exception_message=str(e),
            exc_info=True
        )
        
        raise


# Registrar manejadores de errores
app.add_exception_handler(MindLyticsException, mindlytics_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)


# Endpoints de salud
@app.get(
    "/health",
    tags=["health"],
    summary="Health Check",
    description="Verificar el estado de salud de la aplicación"
)
async def health_check() -> Dict[str, Any]:
    """Endpoint de health check."""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "app_name": settings.app_name,
        "app_version": settings.app_version,
        "environment": settings.app_env
    }


@app.get(
    "/version",
    tags=["health"],
    summary="Version Info",
    description="Obtener información de versión de la aplicación"
)
async def version_info() -> Dict[str, Any]:
    """Endpoint de información de versión."""
    return {
        "app_name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
        "python_version": "3.12+",
        "framework": "FastAPI",
        "build_timestamp": None,  # TODO: Agregar en CI/CD
        "git_commit": None,       # TODO: Agregar en CI/CD
    }


# Endpoint raíz
@app.get(
    "/",
    tags=["health"],
    summary="Root",
    description="Endpoint raíz de la API"
)
async def root() -> Dict[str, str]:
    """Endpoint raíz."""
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "docs": "/docs" if settings.is_development else "Documentation not available in production",
        "health": "/health"
    }


# Routers
from src.api.routers import auth as auth_router
from src.api.routers import integrations_google as integrations_google_router
from src.api.routers import integrations_hubspot as integrations_hubspot_router
from src.api.routers import signals as signals_router
from src.api.routers import crm_bridge as crm_bridge_router
from src.api.routers import ai_chat as ai_chat_router
from src.api.routers import limits as limits_router
from src.api.routers import projects as projects_router
from src.api.routers import tasks as tasks_router
app.include_router(auth_router.router, prefix="/auth", tags=["auth"])
# Nuevos routers P4
app.include_router(integrations_google_router.router, tags=["integrations"])  # rutas absolutas
app.include_router(integrations_hubspot_router.router, tags=["integrations"])  # rutas absolutas
app.include_router(signals_router.router, tags=["signals"])  # rutas absolutas
app.include_router(crm_bridge_router.router, tags=["crm"])  # rutas absolutas
app.include_router(ai_chat_router.router, tags=["ai"])  # rutas absolutas
app.include_router(limits_router.router, tags=["ai"])  # rutas absolutas
app.include_router(projects_router.router, tags=["projects"])  # rutas absolutas
app.include_router(tasks_router.router, tags=["tasks"])  # rutas absolutas
# app.include_router(companies.router, prefix="/companies", tags=["companies"])
# app.include_router(users.router, prefix="/users", tags=["users"])
# app.include_router(google.router, prefix="/google", tags=["google"])
# app.include_router(ai.router, prefix="/ai", tags=["ai"])
# app.include_router(crm.router, prefix="/crm", tags=["crm"])
# app.include_router(sync.router, prefix="/sync", tags=["sync"])


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.is_development,
        log_level=settings.log_level.lower(),
        access_log=False,  # Usamos nuestro propio middleware de logging
    )