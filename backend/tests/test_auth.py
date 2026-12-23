USER = {
    "first_name": "Ana",
    "last_name": "Pérez",
    "email": "ana@example.com",
    "phone": "1155550000",
    "password": "clave-segura-123",
}


def register(client, **overrides):
    return client.post("/users/", json={**USER, **overrides})


def login(client, email=USER["email"], password=USER["password"]):
    # OAuth2PasswordRequestForm: formulario, y el email va en "username"
    return client.post("/auth/login", data={"username": email, "password": password})


def test_register_returns_public_user(client):
    response = register(client)
    assert response.status_code == 200
    body = response.json()
    assert body["email"] == USER["email"]
    assert "password" not in body
    assert "hashed_password" not in body


def test_register_rejects_short_password(client):
    response = register(client, password="corta")
    assert response.status_code == 422


def test_register_rejects_invalid_email(client):
    response = register(client, email="no-es-un-email")
    assert response.status_code == 422


def test_login_returns_token(client):
    register(client)
    response = login(client)
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_wrong_password(client):
    register(client)
    response = login(client, password="otra-clave-123")
    assert response.status_code == 401


def test_login_unknown_email(client):
    response = login(client, email="nadie@example.com")
    assert response.status_code == 401


def test_register_duplicate_email(client):
    register(client)
    response = register(client)
    assert response.status_code == 409

def test_login_is_case_insensitive_on_email(client):
    register(client)
    response = login(client, email="ANA@example.com")
    assert response.status_code == 200

def test_register_normalizes_email_case(client):
    register(client, email="Ana@Example.COM")
    response = register(client, email="ana@example.com")
    assert response.status_code == 409