from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.schemas.recurso import RecursoCreate, RecursoRead, RecursoUpdate
from app.services import recurso as recurso_service

router = APIRouter(prefix="/recursos", tags=["recursos"], dependencies=[Depends(get_current_user)])


@router.post("", response_model=RecursoRead, status_code=status.HTTP_201_CREATED)
def criar_recurso(data: RecursoCreate, db: Session = Depends(get_db)):
    return recurso_service.criar_recurso(db, data)


@router.get("", response_model=list[RecursoRead])
def listar_recursos(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    incluir_inativos: bool = False,
    db: Session = Depends(get_db),
):
    return recurso_service.listar_recursos(db, skip, limit, incluir_inativos)


@router.get("/{recurso_id}", response_model=RecursoRead)
def obter_recurso(recurso_id: int, db: Session = Depends(get_db)):
    return recurso_service.obter_recurso(db, recurso_id)


@router.patch("/{recurso_id}", response_model=RecursoRead)
def atualizar_recurso(recurso_id: int, data: RecursoUpdate, db: Session = Depends(get_db)):
    return recurso_service.atualizar_recurso(db, recurso_id, data)


@router.delete("/{recurso_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_recurso(recurso_id: int, db: Session = Depends(get_db)):
    recurso_service.remover_recurso(db, recurso_id)
