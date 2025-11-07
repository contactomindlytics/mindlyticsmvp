from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from src.main import app
from src.core.config import settings
from src.core.security import create_session_jwt


"""
Usar TestClient en contexto para cada prueba, evitando fugas de tareas asíncronas
durante el teardown del event loop.
"""


def _sync_db_url(url: str) -> str:
    return url.replace("postgresql+asyncpg://", "postgresql://", 1)


def test_auth_me_requires_bearer_token():
    with TestClient(app) as client:
        resp = client.get("/auth/me")
    assert resp.status_code == 401
    data = resp.json()
    assert "error" in data


def test_auth_me_returns_profile_with_valid_token():
    # Preparar usuario y empresa mínimos
    db_url = _sync_db_url(settings.supabase_db_uri)
    engine = create_engine(db_url, pool_pre_ping=True)

    with engine.begin() as conn:
        conn.execute(text("INSERT INTO companies (name) VALUES (:name)"), {"name": "Auth Co"})
        company_id = conn.execute(text("SELECT id FROM companies ORDER BY id DESC LIMIT 1")).scalar_one()

        conn.execute(
            text("INSERT INTO users (company_id,email,name,role) VALUES (:cid,:em,:nm,:rl)"),
            {"cid": company_id, "em": "auth.user@example.com", "nm": "Auth User", "rl": "member"},
        )
        user_id = conn.execute(text("SELECT id FROM users ORDER BY id DESC LIMIT 1")).scalar_one()

    # Liberar recursos explícitamente
    engine.dispose()
    token = create_session_jwt(user_id=user_id, company_id=company_id, role="member")

    with TestClient(app) as client:
        resp = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == user_id
    assert data["company_id"] == company_id
    assert data["email"] == "auth.user@example.com"
    assert data["role"] in ["member", "admin"]