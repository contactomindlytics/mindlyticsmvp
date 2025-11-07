#!/usr/bin/env python3
"""
Run Block A calls against the FastAPI app using TestClient, capturing:
- Authenticated: /integrations/google/connect and /integrations/google/status
- Unauthenticated (negative control): same endpoints without Authorization
- Export recent sync_job_logs for google_connect and google_status

Outputs are written under evidence/:
- p4_connect.json, p4_status.json
- p4_connect_noauth.txt, p4_status_noauth.txt
- p4_sync_logs.json
"""

import os
import json
from pathlib import Path

from fastapi.testclient import TestClient

from src.main import app
from src.core.config import settings


def read_token(token_path: Path) -> str:
    token = token_path.read_text(encoding="utf-8").strip()
    # Safety: ensure no whitespace/newlines
    return "".join(token.split())


def save_json(path: Path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def save_text(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def run_calls():
    client = TestClient(app)

    evidence_dir = Path("evidence")
    token_path = evidence_dir / "p4_jwt.txt"
    token = read_token(token_path)

    headers = {"Authorization": f"Bearer {token}"}

    # Authenticated calls
    resp_connect = client.post("/integrations/google/connect", headers=headers)
    resp_status = client.get("/integrations/google/status", headers=headers)

    # Unauthenticated calls (negative control)
    resp_connect_noauth = client.post("/integrations/google/connect")
    resp_status_noauth = client.get("/integrations/google/status")

    # Save evidence
    # If response body is JSON serializable, save JSON, else save raw text
    try:
        save_json(evidence_dir / "p4_connect.json", resp_connect.json())
    except Exception:
        save_text(evidence_dir / "p4_connect.json", resp_connect.text)

    try:
        save_json(evidence_dir / "p4_status.json", resp_status.json())
    except Exception:
        save_text(evidence_dir / "p4_status.json", resp_status.text)

    save_text(
        evidence_dir / "p4_connect_noauth.txt",
        f"status={resp_connect_noauth.status_code}\n{resp_connect_noauth.text}\n",
    )
    save_text(
        evidence_dir / "p4_status_noauth.txt",
        f"status={resp_status_noauth.status_code}\n{resp_status_noauth.text}\n",
    )


def export_sync_logs():
    """Export recent sync_job_logs for Block A job_types."""
    from sqlalchemy import create_engine, text

    def _sync_db_url(url: str) -> str:
        return url.replace("postgresql+asyncpg://", "postgresql://", 1)

    db_url = _sync_db_url(settings.supabase_db_uri)
    engine = create_engine(db_url, future=True)

    query = text(
        """
        SELECT id, company_id, job_type, status, details, started_at, ended_at
        FROM sync_job_logs
        WHERE company_id = :company_id
          AND job_type IN ('google_connect','google_status')
        ORDER BY started_at DESC, id DESC
        LIMIT 50
        """
    )

    rows = []
    with engine.connect() as conn:
        result = conn.execute(query.bindparams(company_id=1))
        for row in result.mappings():
            rows.append(dict(row))

    out = {
        "count": len(rows),
        "rows": rows,
    }
    save_json(Path("evidence") / "p4_sync_logs.json", out)


def main():
    run_calls()
    export_sync_logs()


if __name__ == "__main__":
    main()