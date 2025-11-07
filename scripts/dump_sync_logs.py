import asyncio
import json
from pathlib import Path
from typing import Any, List, Dict

from sqlalchemy import text
from src.core.database import engine

async def fetch_all(limit: int = 10) -> Dict[str, Any]:
    query = text(
        """
        SELECT id, company_id, job_type, status, details, started_at, ended_at
        FROM sync_job_logs
        ORDER BY started_at DESC NULLS LAST, id DESC
        LIMIT :limit
        """
    )
    rows: List[Dict[str, Any]] = []
    async with engine.connect() as conn:
        result = await conn.execute(query.bindparams(limit=limit))
        for row in result.mappings():
            rows.append(dict(row))
    return {"count": len(rows), "rows": rows}

async def main():
    data = await fetch_all(10)
    Path("evidence").mkdir(exist_ok=True)
    Path("evidence/p4_logs.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))
    print(json.dumps(data, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    asyncio.run(main())