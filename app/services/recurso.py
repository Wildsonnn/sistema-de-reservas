from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.recurso import Recurso
from app.repositories import recurso as recurso_repo
from app.schemas.recurso import RecursoCreate, RecursoUpdate


def criar_recurso(db: Session, data: RecursoCreate) -> Recurso:
    if recurso_repo.get_by_nome(db, data.nome):
        raise ConflictError(f"Ja existe um recurso chamado '{data.nome}'.")
    return recurso_repo.create(db, data)


def obter_recurso(db: Session, recurso_id: int) -> Recurso:
    recurso = recurso_repo.get(db, recurso_id)
    if not recurso or not recurso.ativo:
        raise NotFoundError(f"Recurso {recurso_id} nao encontrado.")
    return recurso


def listar_recursos(
    db: Session, skip: int = 0, limit: int = 100, incluir_inativos: bool = False
) -> list[Recurso]:
    return recurso_repo.get_multi(db, skip, limit, incluir_inativos)


def atualizar_recurso(db: Session, recurso_id: int, data: RecursoUpdate) -> Recurso:
    recurso = obter_recurso(db, recurso_id)
    if data.nome and data.nome != recurso.nome and recurso_repo.get_by_nome(db, data.nome):
        raise ConflictError(f"Ja existe um recurso chamado '{data.nome}'.")
    return recurso_repo.update(db, recurso, data)


def remover_recurso(db: Session, recurso_id: int) -> None:
    recurso = obter_recurso(db, recurso_id)
    recurso_repo.deactivate(db, recurso)
