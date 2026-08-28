from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.email import send_email
from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import (
    create_access_token,
    generate_opaque_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.models.user import User
from app.repositories import password_reset_token as reset_repo
from app.repositories import refresh_token as refresh_repo
from app.repositories import user as user_repo
from app.schemas.token import Token
from app.schemas.user import UserCreate


def register(db: Session, data: UserCreate) -> User:
    if user_repo.get_by_email(db, data.email):
        raise ConflictError(f"Ja existe um usuario com o email '{data.email}'.")
    hashed = hash_password(data.password)
    return user_repo.create(db, data.email, hashed)


def authenticate(db: Session, email: str, password: str) -> User | None:
    user = user_repo.get_by_email(db, email)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user


def _issue_tokens(db: Session, user: User) -> Token:
    access_token = create_access_token(subject=str(user.id))
    raw_refresh = generate_opaque_token()
    expires_at = datetime.now(UTC) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_repo.create(db, user.id, hash_token(raw_refresh), expires_at)
    return Token(access_token=access_token, refresh_token=raw_refresh)


def login(db: Session, email: str, password: str) -> Token | None:
    user = authenticate(db, email, password)
    if not user:
        return None
    return _issue_tokens(db, user)


def refresh(db: Session, raw_refresh_token: str) -> Token:
    token_hash = hash_token(raw_refresh_token)
    token = refresh_repo.get_by_hash(db, token_hash)
    if not token or not refresh_repo.is_valid(token):
        raise UnauthorizedError("Refresh token invalido ou expirado.")
    refresh_repo.revoke(db, token)
    user = user_repo.get(db, token.user_id)
    if not user or not user.is_active:
        raise UnauthorizedError("Usuario nao encontrado ou inativo.")
    return _issue_tokens(db, user)


def logout(db: Session, raw_refresh_token: str) -> None:
    token_hash = hash_token(raw_refresh_token)
    token = refresh_repo.get_by_hash(db, token_hash)
    if token and not token.revoked:
        refresh_repo.revoke(db, token)


def request_password_reset(db: Session, email: str) -> None:
    user = user_repo.get_by_email(db, email)
    if not user:
        return
    raw_token = generate_opaque_token()
    expires_at = datetime.now(UTC) + timedelta(minutes=30)
    reset_repo.create(db, user.id, hash_token(raw_token), expires_at)
    send_email(
        to=user.email,
        subject="Redefinicao de senha",
        body=f"Use este token para redefinir sua senha (valido por 30 minutos): {raw_token}",
    )


def confirm_password_reset(db: Session, raw_token: str, new_password: str) -> None:
    token = reset_repo.get_by_hash(db, hash_token(raw_token))
    if not token or not reset_repo.is_valid(token):
        raise UnauthorizedError("Token de reset invalido ou expirado.")
    user = user_repo.get(db, token.user_id)
    if not user:
        raise UnauthorizedError("Token de reset invalido ou expirado.")
    reset_repo.mark_used(db, token)
    user_repo.update_password(db, user, hash_password(new_password))
