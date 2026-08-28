# Sistema de Reservas API

API REST para gerenciamento de reservas de recursos (mesas, salas, quartos, equipamentos), construída com **FastAPI**, **SQLAlchemy 2.0**, **Alembic** e **PostgreSQL**, seguindo arquitetura em camadas (API → Services → Repositories → Models).

## Stack

- **FastAPI** — framework web assíncrono, com documentação OpenAPI/Swagger automática
- **SQLAlchemy 2.0** (estilo `Mapped`/`mapped_column`) — ORM
- **Alembic** — versionamento de schema do banco de dados
- **PostgreSQL** — banco de dados relacional (via Docker)
- **Pydantic v2** — validação de entrada/saída
- **JWT** (PyJWT) + **bcrypt** — autenticação
- **pytest** + **httpx** — testes automatizados
- **Docker / Docker Compose** — ambiente reprodutível

## Arquitetura

```
app/
├── api/v1/          # rotas HTTP (controllers) — validam entrada e delegam para services
├── services/         # regras de negócio (conflito de horário, unicidade, etc.)
├── repositories/     # acesso a dados (queries SQLAlchemy)
├── models/           # entidades ORM (tabelas)
├── schemas/          # contratos Pydantic de entrada/saída
├── core/              # config, segurança (JWT/hash), exceções
└── db/                # engine, sessão, Base declarativa
```

Cada camada só conhece a camada abaixo dela. As rotas nunca acessam o banco diretamente; os services nunca conhecem HTTP; erros de negócio são exceções Python (`NotFoundError`, `ConflictError`) traduzidas para respostas HTTP num único lugar (`app/main.py`).

## Domínio

- **User** — usuário do sistema (autentica via JWT, gerencia clientes/recursos/reservas)
- **Cliente** — pessoa que faz a reserva
- **Recurso** — o que é reservável (mesa, sala, equipamento), com capacidade
- **Reserva** — vincula cliente + recurso + data/horário, com status `confirmada`/`cancelada`

Regra central: **não é possível criar duas reservas confirmadas para o mesmo recurso com horários sobrepostos**, e nem reservar em uma data/hora no passado.

## Como rodar (Docker — recomendado)

```bash
cp .env.example .env
docker compose up --build
```

Isso sobe o PostgreSQL, aplica as migrations do Alembic automaticamente e inicia a API em `http://localhost:8000`.

- Documentação interativa: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

## Como rodar localmente (sem Docker)

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements-dev.txt

# ajuste DATABASE_URL no .env para um Postgres local, ou use SQLite:
#   DATABASE_URL=sqlite:///./reservas.db

alembic upgrade head
uvicorn app.main:app --reload
```

## Testes

```bash
pytest -v
```

Os testes usam um banco SQLite em memória isolado (via override de dependência do FastAPI), então não dependem do Postgres nem alteram dados reais.

## Fluxo de uso da API

1. `POST /api/v1/auth/register` — cria um usuário
2. `POST /api/v1/auth/login` — retorna um JWT (`access_token`)
3. Envie `Authorization: Bearer <token>` nas demais rotas
4. `POST /api/v1/clientes` — cadastra um cliente
5. `POST /api/v1/recursos` — cadastra um recurso (ex: "Mesa 1", capacidade 4)
6. `POST /api/v1/reservas` — cria uma reserva (valida conflito de horário automaticamente)
7. `GET /api/v1/reservas/disponibilidade?recurso_id=1&data=2026-09-01` — vê horários já ocupados
8. `POST /api/v1/reservas/{id}/cancelar` — cancela uma reserva

## Migrations

```bash
# gerar uma nova migration a partir de mudanças nos models
alembic revision --autogenerate -m "descricao da mudanca"

# aplicar migrations pendentes
alembic upgrade head
```

## Variáveis de ambiente (`.env`)

| Variável | Descrição | Padrão |
|---|---|---|
| `DATABASE_URL` | URL de conexão SQLAlchemy | `sqlite:///./reservas.db` |
| `SECRET_KEY` | Chave usada para assinar os JWT | — (defina algo forte em produção) |
| `ALGORITHM` | Algoritmo de assinatura do JWT | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Expiração do token | `60` |
| `BACKEND_CORS_ORIGINS` | Origens permitidas por CORS | `["*"]` |
