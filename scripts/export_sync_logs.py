#!/usr/bin/env python3
"""
Export recent sync_job_logs for Block A job types (google_connect, google_status)
to evidence/p4_sync_logs.json using the app's async DB engine.
"""

import asyncio
import json
from pathlib import Path
from typing import List, Dict, Any

from sqlalchemy import text

from src.core.database import engine


async def fetch_logs(company_id: int = 1) -> Dict[str, Any]:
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

    rows: List[Dict[str, Any]] = []
    async with engine.connect() as conn:
        result = await conn.execute(query.bindparams(company_id=company_id))
        for row in result.mappings():
            item = dict(row)
            for k in ("started_at", "ended_at"):
                if item.get(k) is not None:
                    item[k] = item[k].isoformat()
            rows.append(item)

    return {"count": len(rows), "rows": rows}


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False))


async def main() -> None:
    out = await fetch_logs(company_id=1)
    save_json(Path("evidence") / "p4_sync_logs.json", out)


if __name__ == "__main__":
    asyncio.run(main())