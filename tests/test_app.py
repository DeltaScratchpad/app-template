import os

import pytest
from fastapi.testclient import TestClient

if "TEST_DATABASE_URL" not in os.environ:
    pytest.skip("Set TEST_DATABASE_URL to run DB unit tests", allow_module_level=True)

from app import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as client:
        yield client


def test_health(client):
    assert client.get("/health").status_code == 200


def test_visits_are_counted(client):
    first = client.get("/").json()["visits"]
    assert client.get("/").json()["visits"] == first + 1
