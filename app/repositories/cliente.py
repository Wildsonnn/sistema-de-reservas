from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.cliente import Cliente
from app.schemas.cliente import ClienteCreate, ClienteUpdate


def get(db: Session, cliente_id: int) -> Cliente | None:
    return db.get(Cliente, cliente_id)


def get_by_email(db: Session, email: str) -> Cliente | None:
    return db.execute(select(Cliente).where(Cliente.email == email)).scalar_one_or_none()


def get_multi(
    db: Session, skip: int = 0, limit: int = 100, incluir_inativos: bool = False
) -> list[Cliente]:
    stmt = select(Cliente)
    if not incluir_inativos:
        stmt = stmt.where(Cliente.ativo.is_(True))
    stmt = stmt.order_by(Cliente.nome).offset(skip).limit(limit)
    return list(db.execute(stmt).scalars())


def create(db: Session, data: ClienteCreate) -> Cliente:
    cliente = Cliente(**data.model_dump())
    db.add(cliente)
    db.commit()
    db.refresh(cliente)
    return cliente


def update(db: Session, cliente: Cliente, data: ClienteUpdate) -> Cliente:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(cliente, field, value)
    db.commit()
    db.refresh(cliente)
    return cliente


def deactivate(db: Session, cliente: Cliente) -> None:
    cliente.ativo = False
    db.commit()
