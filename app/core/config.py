from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

INSECURE_SECRET_KEY = "change-this-secret-key-in-production"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    PROJECT_NAME: str = "Sistema de Reservas API"
    API_V1_PREFIX: str = "/api/v1"

    ENVIRONMENT: str = "development"

    DATABASE_URL: str = "sqlite:///./reservas.db"

    SECRET_KEY: str = INSECURE_SECRET_KEY
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    BACKEND_CORS_ORIGINS: list[str] = ["*"]

    RATE_LIMIT_LOGIN_MAX_ATTEMPTS: int = 5
    RATE_LIMIT_LOGIN_WINDOW_SECONDS: int = 60

    LOG_LEVEL: str = "INFO"

    @model_validator(mode="after")
    def _validar_producao(self) -> "Settings":
        if self.ENVIRONMENT == "production":
            if self.SECRET_KEY == INSECURE_SECRET_KEY or len(self.SECRET_KEY) < 32:
                raise ValueError(
                    "SECRET_KEY insegura ou ausente para ENVIRONMENT=production. "
                    "Defina uma chave aleatoria com pelo menos 32 caracteres "
                    "(ex.: python -c \"import secrets; print(secrets.token_urlsafe(48))\")."
                )
            if "*" in self.BACKEND_CORS_ORIGINS:
                raise ValueError(
                    "BACKEND_CORS_ORIGINS nao pode ser '*' para ENVIRONMENT=production. "
                    "Liste as origens explicitamente."
                )
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
