import enum
from datetime import date as date_
from datetime import time as time_

from sqlalchemy import Date, ForeignKey, Index, Time
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin
from app.models.cliente import Cliente
from app.models.recurso import Recurso


class ReservaStatus(str, enum.Enum):
    CONFIRMADA = "confirmada"
    CANCELADA = "cancelada"


class Reserva(Base, TimestampMixin):
    __tablename__ = "reservas"
    __table_args__ = (
        Index(
            "ix_reservas_recurso_data_horario",
            "recurso_id",
            "data",
            "hora_inicio",
            "hora_fim",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("clientes.id", ondelete="CASCADE"), nullable=False)
    recurso_id: Mapped[int] = mapped_column(ForeignKey("recursos.id", ondelete="CASCADE"), nullable=False)
    data: Mapped[date_] = mapped_column(Date, nullable=False)
    hora_inicio: Mapped[time_] = mapped_column(Time, nullable=False)
    hora_fim: Mapped[time_] = mapped_column(Time, nullable=False)
    status: Mapped[ReservaStatus] = mapped_column(
        SQLEnum(
            ReservaStatus,
            native_enum=False,
            length=20,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        default=ReservaStatus.CONFIRMADA,
        nullable=False,
    )

    cliente: Mapped["Cliente"] = relationship(back_populates="reservas")
    recurso: Mapped["Recurso"] = relationship(back_populates="reservas")
