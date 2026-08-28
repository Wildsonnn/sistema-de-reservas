# Segurança

## Access token + refresh token

- `POST /auth/login` devolve um **access token** (JWT, `ACCESS_TOKEN_EXPIRE_MINUTES`,
  padrão 30 min) e um **refresh token** (string opaca aleatória,
  `REFRESH_TOKEN_EXPIRE_DAYS`, padrão 7 dias).
- O access token é o que vai no header `Authorization: Bearer <token>` de toda
  chamada autenticada. É stateless — o servidor não guarda nada dele, só valida
  a assinatura e a expiração.
- O refresh token é **opaco** (não é JWT) e fica guardado no banco como hash
  SHA-256 (`refresh_tokens.token_hash`) — o valor puro nunca é persistido, só
  devolvido uma vez na resposta do login/refresh.
- `POST /auth/refresh` troca um refresh token válido por um par novo
  (access + refresh) e **revoga o refresh token antigo** (rotação) — se alguém
  tentar reusar um refresh token já trocado, a chamada falha com 401. Isso
  detecta roubo de refresh token: se um token roubado for usado depois do
  legítimo (ou vice-versa), o segundo uso falha.
- `POST /auth/logout` revoga um refresh token especificamente (não invalida o
  access token em uso, que expira sozinho em poucos minutos).

## Reset de senha

1. `POST /auth/password-reset/request {email}` — sempre responde `202`,
   exista ou não o email (evita enumeração de usuários). Se existir, gera um
   token opaco (hash guardado em `password_reset_tokens`, válido por 30 min) e
   "envia" por email.
2. `POST /auth/password-reset/confirm {token, new_password}` — valida o token
   (existe, não expirou, não foi usado), troca a senha e marca o token como
   usado (uso único).

**Não há provedor de email configurado** (`app/core/email.py` é um stub que só
loga). Para produção, troque `send_email()` por uma integração real (SES,
SendGrid, SMTP...) — é o único ponto que precisa mudar.

## Rate limiting

`/auth/login`, `/auth/register` e `/auth/password-reset/request` têm um limite
de `RATE_LIMIT_LOGIN_MAX_ATTEMPTS` tentativas por IP a cada
`RATE_LIMIT_LOGIN_WINDOW_SECONDS` segundos (padrão: 5 a cada 60s). Cada rota
tem seu próprio orçamento — esgotar tentativas de registro não bloqueia login,
e vice-versa. Ultrapassar o limite devolve `429 Too Many Requests`.

Limitação conhecida: o contador é em memória, por processo (ver
[`ARQUITETURA.md`](ARQUITETURA.md#rate-limiting)).

## `SECRET_KEY` e `ENVIRONMENT`

Com `ENVIRONMENT=production`, a aplicação **se recusa a subir** (falha no
carregamento de `Settings`, antes de aceitar qualquer requisição) se:

- `SECRET_KEY` for a chave placeholder do `.env.example`, ou tiver menos de 32
  caracteres;
- `BACKEND_CORS_ORIGINS` for `["*"]`.

Em `development` (padrão), esses valores inseguros são permitidos para não
travar quem está só rodando local. Gere uma chave forte com:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

## CORS

Se `BACKEND_CORS_ORIGINS` contiver `"*"`, o middleware CORS desliga
`allow_credentials` automaticamente — navegadores rejeitam (ou ignoram
silenciosamente) a combinação de origem coringa com credenciais, então isso
evita um comportamento confuso em produção. Em produção, liste as origens
explicitamente (ex.: `["https://app.seudominio.com"]`) para poder usar
credenciais de verdade.

## Senhas

Hash com **bcrypt** (`app/core/security.py`), nunca texto puro, nunca SHA
simples. `UserCreate.password` exige no mínimo 8 caracteres
(`app/schemas/user.py`).
