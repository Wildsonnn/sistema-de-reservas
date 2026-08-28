from datetime import date, datetime

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.reserva import Reserva, ReservaStatus
from app.repositories import reserva as reserva_repo
from app.schemas.reserva import ReservaCreate
from app.services.cliente import obter_cliente
from app.services.recurso import obter_recurso


def criar_reserva(db: Session, data: ReservaCreate) -> Reserva:
    obter_cliente(db, data.cliente_id)
    obter_recurso(db, data.recurso_id)

    inicio_dt = datetime.combine(data.data, data.hora_inicio)
    if inicio_dt < datetime.now():
        raise ConflictError("Nao e possivel reservar em uma data/hora no passado.")

    if reserva_repo.existe_conflito(db, data.recurso_id, data.data, data.hora_inicio, data.hora_fim):
        raise ConflictError("Ja existe uma reserva confirmada para esse recurso nesse horario.")

    return reserva_repo.create(db, data)


def obter_reserva(db: Session, reserva_id: int) -> Reserva:
    reserva = reserva_repo.get(db, reserva_id)
    if not reserva:
        raise NotFoundError(f"Reserva {reserva_id} nao encontrada.")
    return reserva


def listar_reservas(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    status: ReservaStatus | None = None,
    cliente_id: int | None = None,
    recurso_id: int | None = None,
) -> list[Reserva]:
    return reserva_repo.get_multi(db, skip, limit, status, cliente_id, recurso_id)


def cancelar_reserva(db: Session, reserva_id: int) -> Reserva:
    reserva = obter_reserva(db, reserva_id)
    if reserva.status == ReservaStatus.CANCELADA:
        raise ConflictError(f"Reserva {reserva_id} ja esta cancelada.")
    return reserva_repo.cancelar(db, reserva)


def consultar_disponibilidade(db: Session, recurso_id: int, data_reserva: date) -> list[Reserva]:
    obter_recurso(db, recurso_id)
    return reserva_repo.disponibilidade(db, recurso_id, data_reserva)
