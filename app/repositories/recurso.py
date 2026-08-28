from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.recurso import Recurso
from app.schemas.recurso import RecursoCreate, RecursoUpdate


def get(db: Session, recurso_id: int) -> Recurso | None:
    return db.get(Recurso, recurso_id)


def get_by_nome(db: Session, nome: str) -> Recurso | None:
    return db.execute(select(Recurso).where(Recurso.nome == nome)).scalar_one_or_none()


def get_multi(
    db: Session, skip: int = 0, limit: int = 100, incluir_inativos: bool = False
) -> list[Recurso]:
    stmt = select(Recurso)
    if not incluir_inativos:
        stmt = stmt.where(Recurso.ativo.is_(True))
    stmt = stmt.order_by(Recurso.nome).offset(skip).limit(limit)
    return list(db.execute(stmt).scalars())


def create(db: Session, data: RecursoCreate) -> Recurso:
    recurso = Recurso(**data.model_dump())
    db.add(recurso)
    db.commit()
    db.refresh(recurso)
    return recurso


def update(db: Session, recurso: Recurso, data: RecursoUpdate) -> Recurso:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(recurso, field, value)
    db.commit()
    db.refresh(recurso)
    return recurso


def deactivate(db: Session, recurso: Recurso) -> None:
    recurso.ativo = False
    db.commit()
