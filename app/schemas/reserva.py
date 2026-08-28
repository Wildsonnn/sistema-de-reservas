from datetime import date, time

from pydantic import BaseModel, ConfigDict, model_validator

from app.models.reserva import ReservaStatus


class ReservaBase(BaseModel):
    cliente_id: int
    recurso_id: int
    data: date
    hora_inicio: time
    hora_fim: time

    @model_validator(mode="after")
    def validar_horarios(self) -> "ReservaBase":
        if self.hora_fim <= self.hora_inicio:
            raise ValueError("hora_fim deve ser depois de hora_inicio")
        return self


class ReservaCreate(ReservaBase):
    pass


class ReservaRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cliente_id: int
    recurso_id: int
    data: date
    hora_inicio: time
    hora_fim: time
    status: ReservaStatus


class HorarioOcupado(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    hora_inicio: time
    hora_fim: time
