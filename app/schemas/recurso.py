from pydantic import BaseModel, ConfigDict, Field


class RecursoBase(BaseModel):
    nome: str = Field(min_length=1, max_length=255)
    capacidade: int = Field(default=1, ge=1)
    descricao: str | None = Field(default=None, max_length=500)


class RecursoCreate(RecursoBase):
    pass


class RecursoUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=1, max_length=255)
    capacidade: int | None = Field(default=None, ge=1)
    descricao: str | None = Field(default=None, max_length=500)


class RecursoRead(RecursoBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
