import pytest
from fastapi.testclient import TestClient

from src.main import app


"""
Usar TestClient en contexto para cada prueba, evitando tareas pendientes
durante teardown del event loop.
"""


def test_health_endpoint_returns_expected_fields():
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data.get("status") == "healthy"
    assert isinstance(data.get("timestamp"), (int, float))
    assert isinstance(data.get("app_name"), str)
    assert isinstance(data.get("app_version"), str)
    assert isinstance(data.get("environment"), str)


def test_version_endpoint_returns_expected_fields():
    with TestClient(app) as client:
        response = client.get("/version")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data.get("app_name"), str)
    assert isinstance(data.get("version"), str)
    assert isinstance(data.get("environment"), str)
    assert data.get("framework") == "FastAPI"