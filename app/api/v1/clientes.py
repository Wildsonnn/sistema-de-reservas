from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.schemas.cliente import ClienteCreate, ClienteRead, ClienteUpdate
from app.services import cliente as cliente_service

router = APIRouter(prefix="/clientes", tags=["clientes"], dependencies=[Depends(get_current_user)])


@router.post("", response_model=ClienteRead, status_code=status.HTTP_201_CREATED)
def criar_cliente(data: ClienteCreate, db: Session = Depends(get_db)):
    return cliente_service.criar_cliente(db, data)


@router.get("", response_model=list[ClienteRead])
def listar_clientes(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    incluir_inativos: bool = False,
    db: Session = Depends(get_db),
):
    return cliente_service.listar_clientes(db, skip, limit, incluir_inativos)


@router.get("/{cliente_id}", response_model=ClienteRead)
def obter_cliente(cliente_id: int, db: Session = Depends(get_db)):
    return cliente_service.obter_cliente(db, cliente_id)


@router.patch("/{cliente_id}", response_model=ClienteRead)
def atualizar_cliente(cliente_id: int, data: ClienteUpdate, db: Session = Depends(get_db)):
    return cliente_service.atualizar_cliente(db, cliente_id, data)


@router.delete("/{cliente_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_cliente(cliente_id: int, db: Session = Depends(get_db)):
    cliente_service.remover_cliente(db, cliente_id)
