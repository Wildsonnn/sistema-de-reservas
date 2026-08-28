from app.core.config import settings


def test_login_e_bloqueado_apos_muitas_tentativas(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "limitado@example.com", "password": "senha-forte-123"},
    )

    for _ in range(settings.RATE_LIMIT_LOGIN_MAX_ATTEMPTS):
        resp = client.post(
            "/api/v1/auth/login",
            data={"username": "limitado@example.com", "password": "senha-errada"},
        )
        assert resp.status_code == 401

    resp = client.post(
        "/api/v1/auth/login",
        data={"username": "limitado@example.com", "password": "senha-errada"},
    )
    assert resp.status_code == 429


def test_register_e_bloqueado_apos_muitas_tentativas(client):
    for i in range(settings.RATE_LIMIT_LOGIN_MAX_ATTEMPTS):
        resp = client.post(
            "/api/v1/auth/register",
            json={"email": f"user{i}@example.com", "password": "senha-forte-123"},
        )
        assert resp.status_code == 201

    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "outro@example.com", "password": "senha-forte-123"},
    )
    assert resp.status_code == 429
