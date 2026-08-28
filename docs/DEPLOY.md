# Deploy

## Dev vs. produção

Há dois arquivos de compose:

| Arquivo | Uso | Diferenças |
|---|---|---|
| `docker-compose.yml` | desenvolvimento local | `--reload`, código montado como volume, Postgres exposto na porta 5432 do host |
| `docker-compose.prod.yml` | produção | sem reload, sem volume (código só existe dentro da imagem), Postgres **não** exposto ao host, `ENVIRONMENT=production` |

## Subindo em produção

```bash
cp .env.example .env
# edite o .env:
#   ENVIRONMENT=production
#   SECRET_KEY=<gere com: python -c "import secrets; print(secrets.token_urlsafe(48))">
#   BACKEND_CORS_ORIGINS=["https://seu-frontend.com"]
#   DATABASE_URL=postgresql+psycopg://...

docker compose -f docker-compose.prod.yml up --build -d
```

Se `.env` tiver `SECRET_KEY` fraca ou `BACKEND_CORS_ORIGINS=["*"]` com
`ENVIRONMENT=production`, a API se recusa a subir — ver
[`SEGURANCA.md`](SEGURANCA.md#secret_key-e-environment). Isso é intencional:
melhor falhar no deploy do que subir inseguro.

## Imagem Docker

- Roda como usuário não-root (`appuser`), não root.
- Tem `HEALTHCHECK` embutido (`GET /health` a cada 30s) — o orquestrador
  (Docker, Swarm, Kubernetes...) usa isso pra saber se o container está
  saudável e reiniciar se não estiver.
- `alembic upgrade head` roda antes do `uvicorn` subir (no `command` do
  serviço `api`), então o schema do banco é sempre aplicado no deploy.

## Migrations em produção

Nunca rode `alembic revision --autogenerate` direto em produção — gere a
migration localmente (contra um Postgres de dev, veja o `docker-compose.yml`),
revise o arquivo gerado em `alembic/versions/`, e só então aplique
`alembic upgrade head` em produção (o `docker-compose.prod.yml` já faz isso
automaticamente no start do container).

## Variáveis obrigatórias em produção

Veja a tabela completa no [`README.md`](../README.md#variáveis-de-ambiente-env).
As que realmente importam mudar do padrão: `ENVIRONMENT`, `SECRET_KEY`,
`DATABASE_URL`, `BACKEND_CORS_ORIGINS`.
