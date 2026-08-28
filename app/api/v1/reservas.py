from datetime import date

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.reserva import ReservaStatus
from app.schemas.reserva import HorarioOcupado, ReservaCreate, ReservaRead
from app.services import reserva as reserva_service

router = APIRouter(prefix="/reservas", tags=["reservas"], dependencies=[Depends(get_current_user)])


@router.post("", response_model=ReservaRead, status_code=status.HTTP_201_CREATED)
def criar_reserva(data: ReservaCreate, db: Session = Depends(get_db)):
    return reserva_service.criar_reserva(db, data)


@router.get("", response_model=list[ReservaRead])
def listar_reservas(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    status_filtro: ReservaStatus | None = Query(default=None, alias="status"),
    cliente_id: int | None = None,
    recurso_id: int | None = None,
    db: Session = Depends(get_db),
):
    return reserva_service.listar_reservas(db, skip, limit, status_filtro, cliente_id, recurso_id)


@router.get("/disponibilidade", response_model=list[HorarioOcupado])
def disponibilidade(recurso_id: int, data: date, db: Session = Depends(get_db)):
    return reserva_service.consultar_disponibilidade(db, recurso_id, data)


@router.get("/{reserva_id}", response_model=ReservaRead)
def obter_reserva(reserva_id: int, db: Session = Depends(get_db)):
    return reserva_service.obter_reserva(db, reserva_id)


@router.post("/{reserva_id}/cancelar", response_model=ReservaRead)
def cancelar_reserva(reserva_id: int, db: Session = Depends(get_db)):
    return reserva_service.cancelar_reserva(db, reserva_id)
