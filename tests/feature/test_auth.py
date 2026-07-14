def test_register_creates_user(client):
    response = client.post(
        "/auth/register",
        json={"email": "alice@example.com", "password": "password123"},
    )
    assert response.status_code == 201
    body = response.get_json()
    assert body["email"] == "alice@example.com"
    assert "password" not in body


def test_register_rejects_duplicate_email(client):
    payload = {"email": "test@example.com", "password": "secret123"}
    assert client.post("/auth/register", json=payload).status_code == 201
    response = client.post("/auth/register", json=payload)
    assert response.status_code == 409
    assert response.get_json()["code"] == "USER_EMAIL_EXISTS"


def test_login_returns_bearer_token(client):
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "secret123"},
    )
    response = client.post(
        "/auth/login",
        data={"username": "test@example.com", "password": "secret123"},
        content_type="application/x-www-form-urlencoded",
    )
    assert response.status_code == 200
    body = response.get_json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_rejects_invalid_password(client):
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "secret123"},
    )
    response = client.post(
        "/auth/login",
        data={"username": "test@example.com", "password": "wrong-password"},
        content_type="application/x-www-form-urlencoded",
    )
    assert response.status_code == 401
    assert response.get_json()["detail"] == "Incorrect email or password"


def test_me_returns_current_user(client, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.get_json()["email"] == "test@example.com"


def test_me_without_token_unauthorized(client):
    response = client.get("/auth/me")
    assert response.status_code == 401
