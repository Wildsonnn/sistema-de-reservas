import logging

logger = logging.getLogger("app.email")


def send_email(to: str, subject: str, body: str) -> None:
    """Stub: nao ha provedor de email configurado. Em producao, troque por uma
    integracao real (SES, SendGrid, SMTP...). Por ora, apenas registra no log
    para permitir testar o fluxo de reset de senha em desenvolvimento."""
    logger.info("Email para %s | assunto=%r | corpo=%r", to, subject, body)
