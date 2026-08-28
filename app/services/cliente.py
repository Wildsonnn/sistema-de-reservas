from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.cliente import Cliente
from app.repositories import cliente as cliente_repo
from app.schemas.cliente import ClienteCreate, ClienteUpdate


def criar_cliente(db: Session, data: ClienteCreate) -> Cliente:
    if cliente_repo.get_by_email(db, data.email):
        raise ConflictError(f"Ja existe um cliente com o email '{data.email}'.")
    return cliente_repo.create(db, data)


def obter_cliente(db: Session, cliente_id: int) -> Cliente:
    cliente = cliente_repo.get(db, cliente_id)
    if not cliente or not cliente.ativo:
        raise NotFoundError(f"Cliente {cliente_id} nao encontrado.")
    return cliente


def listar_clientes(
    db: Session, skip: int = 0, limit: int = 100, incluir_inativos: bool = False
) -> list[Cliente]:
    return cliente_repo.get_multi(db, skip, limit, incluir_inativos)


def atualizar_cliente(db: Session, cliente_id: int, data: ClienteUpdate) -> Cliente:
    cliente = obter_cliente(db, cliente_id)
    if data.email and data.email != cliente.email and cliente_repo.get_by_email(db, data.email):
        raise ConflictError(f"Ja existe um cliente com o email '{data.email}'.")
    return cliente_repo.update(db, cliente, data)


def remover_cliente(db: Session, cliente_id: int) -> None:
    cliente = obter_cliente(db, cliente_id)
    cliente_repo.deactivate(db, cliente)
