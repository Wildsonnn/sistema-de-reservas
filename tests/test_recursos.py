def test_criar_e_listar_recurso(client, auth_headers):
    resp = client.post(
        "/api/v1/recursos",
        json={"nome": "Mesa 1", "capacidade": 4, "descricao": "Mesa perto da janela"},
        headers=auth_headers,
    )
    assert resp.status_code == 201
    recurso_id = resp.json()["id"]

    resp = client.get("/api/v1/recursos", headers=auth_headers)
    assert resp.status_code == 200
    assert any(r["id"] == recurso_id for r in resp.json())


def test_criar_recurso_nome_duplicado(client, auth_headers):
    payload = {"nome": "Sala A", "capacidade": 10}
    client.post("/api/v1/recursos", json=payload, headers=auth_headers)
    resp = client.post("/api/v1/recursos", json=payload, headers=auth_headers)
    assert resp.status_code == 409


def test_criar_recurso_capacidade_invalida(client, auth_headers):
    resp = client.post(
        "/api/v1/recursos",
        json={"nome": "Sala Invalida", "capacidade": 0},
        headers=auth_headers,
    )
    assert resp.status_code == 422


def test_recurso_removido_some_da_listagem_mas_aparece_com_incluir_inativos(client, auth_headers):
    resp = client.post(
        "/api/v1/recursos",
        json={"nome": "Sala Temporaria", "capacidade": 2},
        headers=auth_headers,
    )
    recurso_id = resp.json()["id"]

    client.delete(f"/api/v1/recursos/{recurso_id}", headers=auth_headers)

    resp = client.get("/api/v1/recursos", headers=auth_headers)
    assert not any(r["id"] == recurso_id for r in resp.json())

    resp = client.get(
        "/api/v1/recursos", params={"incluir_inativos": True}, headers=auth_headers
    )
    assert any(r["id"] == recurso_id for r in resp.json())
