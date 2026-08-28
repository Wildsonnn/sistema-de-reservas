from datetime import date, timedelta


def _criar_cliente_e_recurso(client, auth_headers):
    cliente = client.post(
        "/api/v1/clientes",
        json={"nome": "Ana", "email": "ana.reserva@example.com"},
        headers=auth_headers,
    ).json()
    recurso = client.post(
        "/api/v1/recursos",
        json={"nome": "Mesa Reserva", "capacidade": 4},
        headers=auth_headers,
    ).json()
    return cliente["id"], recurso["id"]


def test_criar_reserva(client, auth_headers):
    cliente_id, recurso_id = _criar_cliente_e_recurso(client, auth_headers)
    amanha = (date.today() + timedelta(days=1)).isoformat()

    resp = client.post(
        "/api/v1/reservas",
        json={
            "cliente_id": cliente_id,
            "recurso_id": recurso_id,
            "data": amanha,
            "hora_inicio": "19:00:00",
            "hora_fim": "20:00:00",
        },
        headers=auth_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["status"] == "confirmada"


def test_conflito_de_horario_e_bloqueado(client, auth_headers):
    cliente_id, recurso_id = _criar_cliente_e_recurso(client, auth_headers)
    amanha = (date.today() + timedelta(days=1)).isoformat()

    base = {
        "cliente_id": cliente_id,
        "recurso_id": recurso_id,
        "data": amanha,
        "hora_inicio": "19:00:00",
        "hora_fim": "20:00:00",
    }
    resp = client.post("/api/v1/reservas", json=base, headers=auth_headers)
    assert resp.status_code == 201

    conflitante = {**base, "hora_inicio": "19:30:00", "hora_fim": "20:30:00"}
    resp = client.post("/api/v1/reservas", json=conflitante, headers=auth_headers)
    assert resp.status_code == 409

    adjacente = {**base, "hora_inicio": "20:00:00", "hora_fim": "21:00:00"}
    resp = client.post("/api/v1/reservas", json=adjacente, headers=auth_headers)
    assert resp.status_code == 201


def test_reserva_no_passado_e_bloqueada(client, auth_headers):
    cliente_id, recurso_id = _criar_cliente_e_recurso(client, auth_headers)
    ontem = (date.today() - timedelta(days=1)).isoformat()

    resp = client.post(
        "/api/v1/reservas",
        json={
            "cliente_id": cliente_id,
            "recurso_id": recurso_id,
            "data": ontem,
            "hora_inicio": "19:00:00",
            "hora_fim": "20:00:00",
        },
        headers=auth_headers,
    )
    assert resp.status_code == 409


def test_hora_fim_antes_de_hora_inicio_e_rejeitada(client, auth_headers):
    cliente_id, recurso_id = _criar_cliente_e_recurso(client, auth_headers)
    amanha = (date.today() + timedelta(days=1)).isoformat()

    resp = client.post(
        "/api/v1/reservas",
        json={
            "cliente_id": cliente_id,
            "recurso_id": recurso_id,
            "data": amanha,
            "hora_inicio": "20:00:00",
            "hora_fim": "19:00:00",
        },
        headers=auth_headers,
    )
    assert resp.status_code == 422


def test_cancelar_reserva(client, auth_headers):
    cliente_id, recurso_id = _criar_cliente_e_recurso(client, auth_headers)
    amanha = (date.today() + timedelta(days=1)).isoformat()

    reserva = client.post(
        "/api/v1/reservas",
        json={
            "cliente_id": cliente_id,
            "recurso_id": recurso_id,
            "data": amanha,
            "hora_inicio": "19:00:00",
            "hora_fim": "20:00:00",
        },
        headers=auth_headers,
    ).json()

    resp = client.post(f"/api/v1/reservas/{reserva['id']}/cancelar", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["status"] == "cancelada"

    resp = client.post(f"/api/v1/reservas/{reserva['id']}/cancelar", headers=auth_headers)
    assert resp.status_code == 409

    novo_horario = client.post(
        "/api/v1/reservas",
        json={
            "cliente_id": cliente_id,
            "recurso_id": recurso_id,
            "data": amanha,
            "hora_inicio": "19:00:00",
            "hora_fim": "20:00:00",
        },
        headers=auth_headers,
    )
    assert novo_horario.status_code == 201


def test_disponibilidade(client, auth_headers):
    cliente_id, recurso_id = _criar_cliente_e_recurso(client, auth_headers)
    amanha = (date.today() + timedelta(days=1)).isoformat()

    client.post(
        "/api/v1/reservas",
        json={
            "cliente_id": cliente_id,
            "recurso_id": recurso_id,
            "data": amanha,
            "hora_inicio": "19:00:00",
            "hora_fim": "20:00:00",
        },
        headers=auth_headers,
    )

    resp = client.get(
        "/api/v1/reservas/disponibilidade",
        params={"recurso_id": recurso_id, "data": amanha},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    assert resp.json()[0]["hora_inicio"] == "19:00:00"
