class AppException(Exception):
    """Excecao base de regra de negocio, mapeada para uma resposta HTTP."""

    status_code = 400

    def __init__(self, detail: str):
        self.detail = detail
        super().__init__(detail)


class NotFoundError(AppException):
    status_code = 404


class ConflictError(AppException):
    status_code = 409


class UnauthorizedError(AppException):
    status_code = 401
