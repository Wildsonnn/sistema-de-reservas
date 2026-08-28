# Sistema de Reservas API

API para gerenciar reservas de recursos mesas, salas, quartos, equipamentos, o que for. Feita com **FastAPI**, **SQLAlchemy 2.0**, **Alembic** e **PostgreSQL**, organizada em camadas bem separadas (API → Services → Repositories → Models).

## Com que ela é feita

- **FastAPI** — framework web assíncrono, já vem com documentação Swagger de graça
- **SQLAlchemy 2.0** (estilo `Mapped`/`mapped_column`) — ORM
- **Alembic** — controla as versões do schema do banco
- **PostgreSQL** — banco relacional (rodando via Docker)
- **Pydantic v2** — valida o que entra e o que sai da API
- **JWT** (PyJWT) + **bcrypt** — login e autenticação, com access + refresh token
- **pytest** + **httpx** — testes (36 testes, ~95% de cobertura)
- **ruff** — lint
- **Docker / Docker Compose** — pra rodar tudo sem dor de cabeça
- **GitHub Actions** — lint + testes em cada push/PR

Documentação mais a fundo em [`docs/`](docs/):

- [`docs/ARQUITETURA.md`](docs/ARQUITETURA.md) — como as camadas se organizam
- [`docs/SEGURANCA.md`](docs/SEGURANCA.md) — auth, tokens, CORS, rate limiting
- [`docs/API.md`](docs/API.md) — todos os endpoints, request/response
- [`docs/DEPLOY.md`](docs/DEPLOY.md) — como subir em produção

## Como o projeto está organizado

```
app/
├── api/v1/          # rotas HTTP — recebem a requisição e passam pra frente
├── services/         # regras de negócio (conflito de horário, unicidade, etc.)
├── repositories/     # quem realmente conversa com o banco
├── models/           # as tabelas em si
├── schemas/          # o que a API aceita e devolve (Pydantic)
├── core/              # config, segurança (JWT/hash), rate limiting, logging, exceções
└── db/                # engine, sessão, Base do SQLAlchemy
```

A ideia é simples: cada camada só fala com a camada logo abaixo dela. As rotas nunca tocam no banco diretamente, os services não sabem nada de HTTP, e os erros de negócio (tipo "não encontrado" ou "conflito de horário") são só exceções Python normais, traduzidas pra resposta HTTP num lugar só (`app/main.py`). Mais detalhes em [`docs/ARQUITETURA.md`](docs/ARQUITETURA.md).

## As peças principais

- **User** — quem usa o sistema (faz login via JWT e gerencia clientes, recursos e reservas)
- **Cliente** — quem faz a reserva
- **Recurso** — o que pode ser reservado (mesa, sala, equipamento), com uma capacidade
- **Reserva** — junta cliente + recurso + data/horário, e tem status `confirmada` ou `cancelada`

A regra mais importante do sistema: **não dá pra ter duas reservas confirmadas pro mesmo recurso em horários que se cruzam**, e também não dá pra reservar em uma data que já passou.

Clientes e Recursos usam **soft delete** — "remover" apenas marca como inativo (some das listagens e não pode mais ser usado em novas reservas), mas o registro continua no banco preservando o histórico de reservas já feitas.

## Rodando com Docker (o jeito mais fácil)

```bash
cp .env.example .env
docker compose up --build
```

Isso já sobe o PostgreSQL, aplica as migrations automaticamente e coloca a API no ar em `http://localhost:8000`. Esse `docker-compose.yml` é para desenvolvimento (hot reload, código montado como volume). Para produção, veja [`docs/DEPLOY.md`](docs/DEPLOY.md) — há um `docker-compose.prod.yml` separado.

- Documentação interativa: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

## Rodando sem Docker

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements-dev.txt

# aponte o DATABASE_URL no .env pra um Postgres local, ou use SQLite direto:
#   DATABASE_URL=sqlite:///./reservas.db

alembic upgrade head
uvicorn app.main:app --reload
```

## Testes

```bash
pytest -v
pytest --cov --cov-report=term-missing   # com cobertura
```

Os testes rodam num SQLite em memória, isolado (via override de dependência do FastAPI). Ou seja: não precisam do Postgres e não mexem nos dados reais.

## Lint

```bash
ruff check .
```

## Como usar a API, passo a passo

1. `POST /api/v1/auth/register` — cria um usuário
2. `POST /api/v1/auth/login` — devolve `access_token` (curta duração) e `refresh_token` (longa duração)
3. Manda o `access_token` no header `Authorization: Bearer <token>` nas próximas chamadas
4. Quando o `access_token` expirar, troque por um novo em `POST /api/v1/auth/refresh` (sem precisar logar de novo) — o refresh token é rotacionado a cada uso
5. `POST /api/v1/auth/logout` — revoga um refresh token (ex.: ao sair do app)
6. Esqueceu a senha? `POST /api/v1/auth/password-reset/request` e depois `POST /api/v1/auth/password-reset/confirm` (veja [`docs/SEGURANCA.md`](docs/SEGURANCA.md))
7. `POST /api/v1/clientes` — cadastra um cliente
8. `POST /api/v1/recursos` — cadastra um recurso (ex: "Mesa 1", capacidade 4)
9. `POST /api/v1/reservas` — cria a reserva (já valida conflito de horário sozinho)
10. `GET /api/v1/reservas/disponibilidade?recurso_id=1&data=2026-09-01` — mostra os horários já ocupados
11. `POST /api/v1/reservas/{id}/cancelar` — cancela a reserva

Lista completa de endpoints, com exemplos de request/response, em [`docs/API.md`](docs/API.md).

## Migrations

```bash
# gera uma nova migration a partir das mudanças nos models
alembic revision --autogenerate -m "descricao da mudanca"

# aplica as migrations pendentes
alembic upgrade head
```

## Variáveis de ambiente (`.env`)

| Variável | Pra que serve | Padrão |
|---|---|---|
| `ENVIRONMENT` | `development` ou `production` — em `production`, a API se recusa a subir com `SECRET_KEY` fraca ou CORS `["*"]` | `development` |
| `DATABASE_URL` | conexão com o banco | `sqlite:///./reservas.db` |
| `SECRET_KEY` | assina os tokens JWT | — (coloque algo forte em produção, ver [`docs/SEGURANCA.md`](docs/SEGURANCA.md)) |
| `ALGORITHM` | algoritmo de assinatura do JWT | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | tempo até o access token expirar | `30` |
| `REFRESH_TOKEN_EXPIRE_DAYS` | tempo até o refresh token expirar | `7` |
| `BACKEND_CORS_ORIGINS` | origens liberadas no CORS | `["*"]` |
| `RATE_LIMIT_LOGIN_MAX_ATTEMPTS` | tentativas permitidas por IP antes de bloquear (login/registro/reset) | `5` |
| `RATE_LIMIT_LOGIN_WINDOW_SECONDS` | janela de tempo do limite acima, em segundos | `60` |
| `LOG_LEVEL` | nível de log (`DEBUG`, `INFO`, `WARNING`...) | `INFO` |
