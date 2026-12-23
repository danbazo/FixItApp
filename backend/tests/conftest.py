import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database import Base, get_db
from app import db_models  # noqa: F401  (registra las tablas en Base)
from app.main import app
from app.db_models import User

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")
assert TEST_DATABASE_URL, "Falta TEST_DATABASE_URL en .env"

test_engine = create_engine(TEST_DATABASE_URL)


@pytest.fixture(scope="session", autouse=True)
def create_tables():
    assert "test" in test_engine.url.database, "¡Esto no parece una base de pruebas!"
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def db():
    connection = test_engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture()
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


PASSWORD = "clave-segura-123"


@pytest.fixture()
def make_user(client):
    """Registra un usuario, hace login y devuelve los headers con el token."""
    def _make(email="ana@example.com"):
        client.post("/users/", json={
            "first_name": "Test",
            "last_name": "User",
            "email": email,
            "phone": "1155550000",
            "password": PASSWORD,
        })
        response = client.post(
            "/auth/login", data={"username": email, "password": PASSWORD}
        )
        return {"Authorization": f"Bearer {response.json()['access_token']}"}
    return _make


@pytest.fixture()
def admin_headers(make_user, db):
    headers = make_user("admin@example.com")
    admin = db.query(User).filter(User.email == "admin@example.com").first()
    admin.is_admin = True
    db.commit()
    return headers

@pytest.fixture()
def neighborhood_id(client, admin_headers):
    province = client.post("/provinces", json={"name": "Buenos Aires"}, headers=admin_headers).json()
    city = client.post("/cities", json={"name": "CABA", "province_id": province["id"]}, headers=admin_headers).json()
    return client.post("/neighborhoods", json={"name": "Palermo", "city_id": city["id"]}, headers=admin_headers).json()["id"]