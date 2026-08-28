from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories import user as user_repo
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


def login(db: Session, email: str, password: str) -> str | None:
    user = authenticate(db, email, password)
    if not user:
        return None
    return create_access_token(subject=str(user.id))
