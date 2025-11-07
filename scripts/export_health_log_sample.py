import json
from pathlib import Path
from fastapi.testclient import TestClient

from src.main import app


def main() -> None:
    evidence_dir = Path("evidence")
    evidence_dir.mkdir(parents=True, exist_ok=True)

    with TestClient(app) as client:
        resp = client.get("/health")
    sample = {
        "request": {
            "method": "GET",
            "path": "/health",
            "status_code": resp.status_code,
        },
        "response": resp.json(),
    }
    out = evidence_dir / "health.json"
    out.write_text(json.dumps(sample, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()