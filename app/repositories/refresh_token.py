from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.refresh_token import RefreshToken


def create(db: Session, user_id: int, token_hash: str, expires_at: datetime) -> RefreshToken:
    token = RefreshToken(user_id=user_id, token_hash=token_hash, expires_at=expires_at)
    db.add(token)
    db.commit()
    db.refresh(token)
    return token


def get_by_hash(db: Session, token_hash: str) -> RefreshToken | None:
    return db.execute(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    ).scalar_one_or_none()


def revoke(db: Session, token: RefreshToken) -> None:
    token.revoked = True
    db.commit()


def is_valid(token: RefreshToken) -> bool:
    expires_at = token.expires_at
    if expires_at.tzinfo is None:
        # SQLite nao preserva timezone; os valores gravados sao sempre UTC.
        expires_at = expires_at.replace(tzinfo=UTC)
    return not token.revoked and expires_at > datetime.now(UTC)
