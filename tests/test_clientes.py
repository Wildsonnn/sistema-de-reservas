def test_criar_e_listar_cliente(client, auth_headers):
    resp = client.post(
        "/api/v1/clientes",
        json={"nome": "Ana Silva", "email": "ana.cliente@example.com", "telefone": "11999999999"},
        headers=auth_headers,
    )
    assert resp.status_code == 201
    cliente_id = resp.json()["id"]

    resp = client.get("/api/v1/clientes", headers=auth_headers)
    assert resp.status_code == 200
    assert any(c["id"] == cliente_id for c in resp.json())


def test_criar_cliente_email_duplicado(client, auth_headers):
    payload = {"nome": "Carlos", "email": "carlos@example.com"}
    client.post("/api/v1/clientes", json=payload, headers=auth_headers)
    resp = client.post("/api/v1/clientes", json=payload, headers=auth_headers)
    assert resp.status_code == 409


def test_obter_cliente_inexistente(client, auth_headers):
    resp = client.get("/api/v1/clientes/999", headers=auth_headers)
    assert resp.status_code == 404


def test_atualizar_e_remover_cliente(client, auth_headers):
    resp = client.post(
        "/api/v1/clientes",
        json={"nome": "Maria", "email": "maria@example.com"},
        headers=auth_headers,
    )
    cliente_id = resp.json()["id"]

    resp = client.patch(
        f"/api/v1/clientes/{cliente_id}",
        json={"telefone": "11888888888"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["telefone"] == "11888888888"

    resp = client.delete(f"/api/v1/clientes/{cliente_id}", headers=auth_headers)
    assert resp.status_code == 204

    resp = client.get(f"/api/v1/clientes/{cliente_id}", headers=auth_headers)
    assert resp.status_code == 404


def test_clientes_requer_autenticacao(client):
    resp = client.get("/api/v1/clientes")
    assert resp.status_code == 401


def test_cliente_removido_some_da_listagem_mas_aparece_com_incluir_inativos(client, auth_headers):
    resp = client.post(
        "/api/v1/clientes",
        json={"nome": "Paulo", "email": "paulo@example.com"},
        headers=auth_headers,
    )
    cliente_id = resp.json()["id"]

    client.delete(f"/api/v1/clientes/{cliente_id}", headers=auth_headers)

    resp = client.get("/api/v1/clientes", headers=auth_headers)
    assert not any(c["id"] == cliente_id for c in resp.json())

    resp = client.get(
        "/api/v1/clientes", params={"incluir_inativos": True}, headers=auth_headers
    )
    assert any(c["id"] == cliente_id for c in resp.json())


def test_listar_clientes_limit_acima_do_teto_e_rejeitado(client, auth_headers):
    resp = client.get("/api/v1/clientes", params={"limit": 101}, headers=auth_headers)
    assert resp.status_code == 422
