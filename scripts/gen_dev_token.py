from sqlalchemy import create_engine, text
from src.core.config import settings
from src.core.security import create_session_jwt


def _sync_db_url(url: str) -> str:
    return url.replace("postgresql+asyncpg://", "postgresql://", 1)


def main() -> None:
    engine = create_engine(_sync_db_url(settings.supabase_db_uri), pool_pre_ping=True)
    with engine.begin() as conn:
        conn.execute(text("INSERT INTO companies (name) VALUES (:name)"), {"name": "Local Co"})
        company_id = conn.execute(text("SELECT id FROM companies ORDER BY id DESC LIMIT 1")).scalar_one()
        conn.execute(
            text("INSERT INTO users (company_id,email,name,role) VALUES (:cid,:em,:nm,:rl)"),
            {"cid": company_id, "em": "local@example.com", "nm": "Local User", "rl": "member"},
        )
        user_id = conn.execute(text("SELECT id FROM users ORDER BY id DESC LIMIT 1")).scalar_one()

    token = create_session_jwt(user_id=user_id, company_id=company_id, role="member")
    print(token)


if __name__ == "__main__":
    main()