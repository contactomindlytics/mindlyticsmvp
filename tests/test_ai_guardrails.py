from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from src.main import app
from src.core.config import settings
from src.core.security import create_session_jwt


"""
Usar TestClient con contexto por prueba para asegurar correcto startup/shutdown
y evitar tareas pendientes en el event loop.
"""


def _sync_db_url(url: str) -> str:
    return url.replace("postgresql+asyncpg://", "postgresql://", 1)


def _setup_user_and_company():
    db_url = _sync_db_url(settings.supabase_db_uri)
    engine = create_engine(db_url, pool_pre_ping=True)

    with engine.begin() as conn:
        conn.execute(text("INSERT INTO companies (name) VALUES (:name)"), {"name": "AI Co"})
        company_id = conn.execute(text("SELECT id FROM companies ORDER BY id DESC LIMIT 1")).scalar_one()

        conn.execute(
            text("INSERT INTO users (company_id,email,name,role) VALUES (:cid,:em,:nm,:rl)"),
            {"cid": company_id, "em": "ai.user@example.com", "nm": "AI User", "rl": "member"},
        )
        user_id = conn.execute(text("SELECT id FROM users ORDER BY id DESC LIMIT 1")).scalar_one()

    # Liberar recursos explícitamente
    engine.dispose()
    return user_id, company_id


def test_operational_message_forces_standard_mode():
    user_id, company_id = _setup_user_and_company()
    token = create_session_jwt(user_id=user_id, company_id=company_id, role="member")

    body = {
        "message": "Lista 1) 2) 3) de tareas pendientes",
        "want_premium": True,
    }
    with TestClient(app) as client:
        resp = client.post("/ai/chat", json=body, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["mode_used"] == "standard"
    assert "operativo/estructurado" in data.get("explanation", "")


def test_budget_limits_force_standard_mode():
    user_id, company_id = _setup_user_and_company()
    token = create_session_jwt(user_id=user_id, company_id=company_id, role="member")

    # Insertar gasto diario alto para forzar estándar
    db_url = _sync_db_url(settings.supabase_db_uri)
    engine = create_engine(db_url, pool_pre_ping=True)
    daily_limit = settings.ai_max_cost_per_user_day_clp

    with engine.begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO ai_runs (company_id, user_id, model, tokens_in, tokens_out, cost_clp, cached)
                VALUES (:cid, :uid, :model, :tin, :tout, :cost, :cached)
                """
            ),
            {
                "cid": company_id,
                "uid": user_id,
                "model": "gpt-4",
                "tin": 1000,
                "tout": 1000,
                "cost": float(daily_limit) + 10.0,
                "cached": False,
            },
        )
    # Liberar recursos explícitamente
    engine.dispose()

    # Mensaje no operativo y con want_premium para preferir premium
    body = {
        "message": "Analiza este documento largo y redacta un informe detallado con conclusiones y recomendaciones basadas en evidencia científica.",
        "want_premium": True,
    }
    with TestClient(app) as client:
        resp = client.post("/ai/chat", json=body, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["mode_used"] == "standard"
    assert "tope diario" in data.get("explanation", "")