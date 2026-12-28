import os

import pytest
from fastapi.testclient import TestClient

from app import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as client:
        yield client


def test_health(client):
    assert client.get("/health").status_code == 200


def test_home(client):
    assert client.get("/").json()["message"].startswith("It works.")


@pytest.mark.skipif("DATABASE_URL" not in os.environ, reason="needs a database")
def test_visits_are_counted(client):
    first = client.get("/").json()["visits"]
    assert client.get("/").json()["visits"] == first + 1
