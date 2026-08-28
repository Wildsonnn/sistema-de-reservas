def test_register_and_login(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "ana@example.com", "password": "senha-forte-123"},
    )
    assert resp.status_code == 201
    assert resp.json()["email"] == "ana@example.com"

    resp = client.post(
        "/api/v1/auth/login",
        data={"username": "ana@example.com", "password": "senha-forte-123"},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_register_duplicate_email(client):
    payload = {"email": "dup@example.com", "password": "senha-forte-123"}
    client.post("/api/v1/auth/register", json=payload)
    resp = client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 409


def test_login_wrong_password(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "bob@example.com", "password": "senha-forte-123"},
    )
    resp = client.post(
        "/api/v1/auth/login",
        data={"username": "bob@example.com", "password": "senha-errada"},
    )
    assert resp.status_code == 401


def test_me_requires_token(client):
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401


def test_me_with_token(client, auth_headers):
    resp = client.get("/api/v1/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "user@example.com"
