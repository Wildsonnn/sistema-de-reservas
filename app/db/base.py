"""Importa Base e todos os modelos para que o Alembic enxergue o metadata completo."""
from app.db.base_class import Base
from app.models.cliente import Cliente
from app.models.password_reset_token import PasswordResetToken
from app.models.recurso import Recurso
from app.models.refresh_token import RefreshToken
from app.models.reserva import Reserva
from app.models.user import User

__all__ = ["Base", "User", "Cliente", "Recurso", "Reserva", "RefreshToken", "PasswordResetToken"]
