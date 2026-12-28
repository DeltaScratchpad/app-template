from fastapi.testclient import TestClient

from app import app


def test_health():
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200


def test_home():
    with TestClient(app) as client:
        assert client.get("/").json()["message"].startswith("It works.")
