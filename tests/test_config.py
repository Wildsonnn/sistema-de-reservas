import pytest
from pydantic import ValidationError

from app.core.config import INSECURE_SECRET_KEY, Settings


def test_producao_com_secret_key_insegura_falha_ao_carregar():
    with pytest.raises(ValidationError):
        Settings(ENVIRONMENT="production", SECRET_KEY=INSECURE_SECRET_KEY)


def test_producao_com_secret_key_curta_falha_ao_carregar():
    with pytest.raises(ValidationError):
        Settings(ENVIRONMENT="production", SECRET_KEY="curta-demais")


def test_producao_com_cors_wildcard_falha_ao_carregar():
    with pytest.raises(ValidationError):
        Settings(
            ENVIRONMENT="production",
            SECRET_KEY="x" * 40,
            BACKEND_CORS_ORIGINS=["*"],
        )


def test_producao_com_configuracao_segura_carrega_normalmente():
    settings = Settings(
        ENVIRONMENT="production",
        SECRET_KEY="x" * 40,
        BACKEND_CORS_ORIGINS=["https://app.example.com"],
    )
    assert settings.ENVIRONMENT == "production"


def test_desenvolvimento_permite_secret_key_padrao():
    settings = Settings(ENVIRONMENT="development", SECRET_KEY=INSECURE_SECRET_KEY)
    assert settings.SECRET_KEY == INSECURE_SECRET_KEY
