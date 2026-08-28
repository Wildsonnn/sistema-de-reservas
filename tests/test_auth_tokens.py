def _register_and_login(client, email="tokens@example.com", password="senha-forte-123"):
    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    resp = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    return resp.json()


def test_login_retorna_access_e_refresh_token(client):
    tokens = _register_and_login(client)
    assert "access_token" in tokens
    assert "refresh_token" in tokens
    assert tokens["token_type"] == "bearer"


def test_refresh_emite_novo_access_token_e_rotaciona_refresh(client):
    tokens = _register_and_login(client)

    resp = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert resp.status_code == 200
    novo = resp.json()
    assert novo["access_token"] != tokens["access_token"]
    assert novo["refresh_token"] != tokens["refresh_token"]

    # o refresh token antigo foi revogado (rotacao) e nao pode ser reusado
    resp = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert resp.status_code == 401


def test_refresh_com_token_invalido_e_rejeitado(client):
    resp = client.post("/api/v1/auth/refresh", json={"refresh_token": "token-que-nao-existe"})
    assert resp.status_code == 401


def test_logout_revoga_refresh_token(client):
    tokens = _register_and_login(client)

    resp = client.post("/api/v1/auth/logout", json={"refresh_token": tokens["refresh_token"]})
    assert resp.status_code == 204

    resp = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert resp.status_code == 401


def test_password_reset_flow_completo(client, monkeypatch):
    email = "reset@example.com"
    client.post("/api/v1/auth/register", json={"email": email, "password": "senha-antiga-123"})

    capturado = {}

    def fake_send_email(to, subject, body):
        capturado["to"] = to
        capturado["body"] = body

    monkeypatch.setattr("app.services.auth.send_email", fake_send_email)

    resp = client.post("/api/v1/auth/password-reset/request", json={"email": email})
    assert resp.status_code == 202
    assert capturado["to"] == email
    raw_token = capturado["body"].rsplit(": ", 1)[-1]

    resp = client.post(
        "/api/v1/auth/password-reset/confirm",
        json={"token": raw_token, "new_password": "senha-nova-456"},
    )
    assert resp.status_code == 200

    resp = client.post(
        "/api/v1/auth/login", data={"username": email, "password": "senha-antiga-123"}
    )
    assert resp.status_code == 401

    resp = client.post(
        "/api/v1/auth/login", data={"username": email, "password": "senha-nova-456"}
    )
    assert resp.status_code == 200


def test_password_reset_request_para_email_inexistente_nao_revela_nada(client):
    resp = client.post(
        "/api/v1/auth/password-reset/request", json={"email": "ninguem@example.com"}
    )
    assert resp.status_code == 202


def test_password_reset_confirm_com_token_invalido(client):
    resp = client.post(
        "/api/v1/auth/password-reset/confirm",
        json={"token": "token-invalido", "new_password": "senha-nova-456"},
    )
    assert resp.status_code == 401
