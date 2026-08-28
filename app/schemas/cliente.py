from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ClienteBase(BaseModel):
    nome: str = Field(min_length=1, max_length=255)
    email: EmailStr
    telefone: str | None = Field(default=None, max_length=30)


class ClienteCreate(ClienteBase):
    pass


class ClienteUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=1, max_length=255)
    email: EmailStr | None = None
    telefone: str | None = Field(default=None, max_length=30)


class ClienteRead(ClienteBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
