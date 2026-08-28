from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.password_reset_token import PasswordResetToken


def create(db: Session, user_id: int, token_hash: str, expires_at: datetime) -> PasswordResetToken:
    token = PasswordResetToken(user_id=user_id, token_hash=token_hash, expires_at=expires_at)
    db.add(token)
    db.commit()
    db.refresh(token)
    return token


def get_by_hash(db: Session, token_hash: str) -> PasswordResetToken | None:
    return db.execute(
        select(PasswordResetToken).where(PasswordResetToken.token_hash == token_hash)
    ).scalar_one_or_none()


def mark_used(db: Session, token: PasswordResetToken) -> None:
    token.used = True
    db.commit()


def is_valid(token: PasswordResetToken) -> bool:
    expires_at = token.expires_at
    if expires_at.tzinfo is None:
        # SQLite nao preserva timezone; os valores gravados sao sempre UTC.
        expires_at = expires_at.replace(tzinfo=UTC)
    return not token.used and expires_at > datetime.now(UTC)
