# Arquitetura

## Camadas

```
Request HTTP
     │
     ▼
app/api/v1/*        rotas — parseiam request, chamam o service, devolvem response.
     │               Nao sabem nada de SQL. Autenticacao entra aqui via Depends.
     ▼
app/services/*      regras de negocio: unicidade, conflito de horario, soft delete,
     │               orquestracao entre repositories. Nao sabem nada de HTTP.
     ▼
app/repositories/*  unico lugar que fala SQLAlchemy/SQL. CRUD puro, sem regra de
     │               negocio.
     ▼
app/models/*        tabelas (SQLAlchemy Mapped/mapped_column).
```

Cada camada só conhece a camada imediatamente abaixo. Uma rota nunca importa um
repository diretamente; um service nunca importa `fastapi`. Isso existe para que
regra de negócio (ex.: "não pode reservar no passado") fique testável sem precisar
subir um servidor HTTP, e para que trocar o transporte (HTTP → CLI → fila) não
exija reescrever a lógica.

`app/schemas/*` são os contratos Pydantic de entrada/saída — não são o mesmo
objeto que os models do SQLAlchemy, para que a forma da API e a forma da tabela
possam evoluir independentemente.

## Erros de negócio

`app/core/exceptions.py` define `AppException` (400), `NotFoundError` (404),
`ConflictError` (409) e `UnauthorizedError` (401). Services levantam essas
exceções Python normais; um único handler em `app/main.py`
(`app_exception_handler`) as traduz para JSON. Nenhuma rota tem `try/except`
espalhado — se um service levanta `NotFoundError`, a rota nem precisa saber.

Qualquer exceção não prevista (bug, erro de driver de banco, etc.) cai no
handler genérico (`unhandled_exception_handler`), que loga o traceback completo
com o `request_id` da requisição e devolve um 500 genérico — nunca vaza detalhe
interno pro cliente.

## Request ID e logging

Todo request passa por um middleware (`app/main.py`) que gera um UUID, guarda
num `ContextVar` (`app/core/logging.py`) e devolve no header `X-Request-ID`.
Todo log emitido durante aquele request carrega esse id automaticamente — é o
que permite achar todas as linhas de log de uma requisição específica em
produção, cruzando com o header devolvido ao cliente (útil quando alguém reporta
"deu erro, aqui o request-id: ...").

## Tabelas

```
users ──┬─< refresh_tokens          (um user tem N refresh tokens ativos/revogados)
        └─< password_reset_tokens   (tokens de uso unico para resetar senha)

clientes ──< reservas >── recursos
```

- `clientes` e `recursos` têm coluna `ativo` (soft delete) — "remover" via API só
  marca `ativo=false`; o registro continua no banco para preservar o histórico
  de `reservas` já feitas (evita perder dados por causa de uma FK em cascata).
- `reservas` tem um índice composto `(recurso_id, data, hora_inicio, hora_fim)`
  — é exatamente o que a checagem de conflito de horário filtra, então a query
  mais quente do sistema não faz table scan conforme a tabela cresce.
- Todas as tabelas têm `created_at`/`updated_at` (via `TimestampMixin` em
  `app/db/base_class.py`).

## Rate limiting

`app/core/rate_limit.py` implementa um limitador de janela deslizante **em
memória, por processo**. Funciona bem para uma única instância da API; se a
aplicação rodar com múltiplas réplicas atrás de um load balancer, cada réplica
tem seu próprio contador — nesse cenário, trocar por um backend compartilhado
(Redis, por exemplo) é o próximo passo natural.
