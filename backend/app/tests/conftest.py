import os

# Must be set before the app is imported.
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["ENABLE_SCHEDULER"] = "false"
os.environ["SCRAPER_MODE"] = "mock"
os.environ["JWT_SECRET"] = "test-secret"
os.environ["BCRYPT_ROUNDS"] = "4"

import pytest
from fastapi.testclient import TestClient

from app.db.base import Base
from app.db.seed import seed
from app.db.session import SessionLocal, engine
from app.main import app


@pytest.fixture()
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed(db)
    with TestClient(app) as c:
        yield c


def login(client, email, password) -> dict:
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture()
def admin(client):
    return login(client, "admin@example.com", "Admin@12345")


@pytest.fixture()
def customer(client):
    return login(client, "customer@example.com", "Customer@123")


@pytest.fixture()
def vendor1(client):
    return login(client, "vendor1@example.com", "Vendor@123")


@pytest.fixture()
def vendor2(client):
    return login(client, "vendor2@example.com", "Vendor@123")
