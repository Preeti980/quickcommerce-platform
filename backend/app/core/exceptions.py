"""Domain errors raised by the service layer. Routers translate them to HTTP responses
in one place (main.py) so services stay free of HTTP concerns."""


class AppError(Exception):
    status_code = 400

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class NotFoundError(AppError):
    status_code = 404


class ConflictError(AppError):
    status_code = 409


class PermissionDeniedError(AppError):
    status_code = 403


class ValidationFailed(AppError):
    status_code = 422


class UnauthorizedError(AppError):
    status_code = 401
