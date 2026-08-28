# Endpoints

Prefixo de tudo: `/api/v1`. Documentação interativa (Swagger) sempre disponível
em `/docs` com o servidor rodando — este arquivo é um resumo pra quem quer ler
sem subir a API.

Todos os endpoints abaixo, exceto os de `/auth` e `/health`, exigem
`Authorization: Bearer <access_token>`.

## Auth

| Método | Rota | Corpo | Resposta | Observação |
|---|---|---|---|---|
| POST | `/auth/register` | `{email, password}` | `201` `{id, email, is_active}` | `password` mín. 8 caracteres |
| POST | `/auth/login` | form `username`, `password` | `200` `{access_token, refresh_token, token_type}` | rate limit 5/60s por IP |
| POST | `/auth/refresh` | `{refresh_token}` | `200` `{access_token, refresh_token, token_type}` | rotaciona o refresh token; o antigo é revogado |
| POST | `/auth/logout` | `{refresh_token}` | `204` | revoga só aquele refresh token |
| POST | `/auth/password-reset/request` | `{email}` | `202` | sempre 202, mesmo se o email não existir |
| POST | `/auth/password-reset/confirm` | `{token, new_password}` | `200` | token de uso único, válido 30 min |
| GET | `/auth/me` | — | `200` `{id, email, is_active}` | requer token |

## Clientes

| Método | Rota | Corpo/Query | Resposta |
|---|---|---|---|
| POST | `/clientes` | `{nome, email, telefone?}` | `201` cliente |
| GET | `/clientes` | `skip=0`, `limit<=100`, `incluir_inativos=false` | `200` lista |
| GET | `/clientes/{id}` | — | `200` cliente ou `404` |
| PATCH | `/clientes/{id}` | campos parciais | `200` cliente |
| DELETE | `/clientes/{id}` | — | `204` (soft delete — some da listagem, some não do banco) |

## Recursos

Mesmo formato de Clientes, com `{nome, capacidade, descricao?}` (`capacidade >= 1`).

| Método | Rota | Corpo/Query | Resposta |
|---|---|---|---|
| POST | `/recursos` | `{nome, capacidade, descricao?}` | `201` recurso |
| GET | `/recursos` | `skip=0`, `limit<=100`, `incluir_inativos=false` | `200` lista |
| GET | `/recursos/{id}` | — | `200` recurso ou `404` |
| PATCH | `/recursos/{id}` | campos parciais | `200` recurso |
| DELETE | `/recursos/{id}` | — | `204` (soft delete) |

## Reservas

| Método | Rota | Corpo/Query | Resposta |
|---|---|---|---|
| POST | `/reservas` | `{cliente_id, recurso_id, data, hora_inicio, hora_fim}` | `201` reserva, ou `409` se houver conflito de horário / data no passado |
| GET | `/reservas` | `skip`, `limit<=100`, `status`, `cliente_id`, `recurso_id` | `200` lista |
| GET | `/reservas/disponibilidade` | `recurso_id`, `data` | `200` lista de `{hora_inicio, hora_fim}` já ocupados |
| GET | `/reservas/{id}` | — | `200` reserva ou `404` |
| POST | `/reservas/{id}/cancelar` | — | `200` reserva com `status=cancelada`, ou `409` se já estava cancelada |

`status` da reserva é sempre `confirmada` ou `cancelada`. Duas reservas
confirmadas não podem se sobrepor no mesmo recurso (checagem de intervalo:
`hora_inicio < outra.hora_fim AND hora_fim > outra.hora_inicio`).

## Health

| Método | Rota | Resposta |
|---|---|---|
| GET | `/health` | `200` `{"status": "ok"}` — sem autenticação, usado pelo `HEALTHCHECK` do Docker |

## Erros

Toda resposta de erro de negócio tem o formato `{"detail": "mensagem"}`. Erros
de validação de schema (Pydantic) seguem o formato padrão do FastAPI (`422`
com lista de `loc`/`msg`). Erros não previstos (`500`) vêm com
`{"detail": "Erro interno do servidor.", "request_id": "..."}` — o
`request_id` também está no header `X-Request-ID` da resposta, útil pra achar
o log correspondente.
