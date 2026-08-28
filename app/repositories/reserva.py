from datetime import date, time

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.reserva import Reserva, ReservaStatus
from app.schemas.reserva import ReservaCreate


def get(db: Session, reserva_id: int) -> Reserva | None:
    return db.get(Reserva, reserva_id)


def get_multi(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    status: ReservaStatus | None = None,
    cliente_id: int | None = None,
    recurso_id: int | None = None,
) -> list[Reserva]:
    stmt = select(Reserva)
    if status is not None:
        stmt = stmt.where(Reserva.status == status)
    if cliente_id is not None:
        stmt = stmt.where(Reserva.cliente_id == cliente_id)
    if recurso_id is not None:
        stmt = stmt.where(Reserva.recurso_id == recurso_id)
    stmt = stmt.order_by(Reserva.data, Reserva.hora_inicio).offset(skip).limit(limit)
    return list(db.execute(stmt).scalars())


def existe_conflito(
    db: Session,
    recurso_id: int,
    data_reserva: date,
    hora_inicio: time,
    hora_fim: time,
    ignorar_id: int | None = None,
) -> bool:
    stmt = select(Reserva.id).where(
        Reserva.recurso_id == recurso_id,
        Reserva.data == data_reserva,
        Reserva.status == ReservaStatus.CONFIRMADA,
        Reserva.hora_inicio < hora_fim,
        Reserva.hora_fim > hora_inicio,
    )
    if ignorar_id is not None:
        stmt = stmt.where(Reserva.id != ignorar_id)
    return db.execute(stmt).first() is not None


def create(db: Session, data: ReservaCreate) -> Reserva:
    reserva = Reserva(**data.model_dump())
    db.add(reserva)
    db.commit()
    db.refresh(reserva)
    return reserva


def cancelar(db: Session, reserva: Reserva) -> Reserva:
    reserva.status = ReservaStatus.CANCELADA
    db.commit()
    db.refresh(reserva)
    return reserva


def disponibilidade(db: Session, recurso_id: int, data_reserva: date) -> list[Reserva]:
    stmt = (
        select(Reserva)
        .where(
            Reserva.recurso_id == recurso_id,
            Reserva.data == data_reserva,
            Reserva.status == ReservaStatus.CONFIRMADA,
        )
        .order_by(Reserva.hora_inicio)
    )
    return list(db.execute(stmt).scalars())
