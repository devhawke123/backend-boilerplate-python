from fastapi import Request
from fastapi.responses import JSONResponse


class AppException(Exception):
    def __init__(self, detail: str, code: str, status_code: int = 400) -> None:
        self.detail = detail
        self.code = code
        self.status_code = status_code
        super().__init__(detail)


class NotFoundError(AppException):
    def __init__(self, detail: str = "Resource not found", code: str = "NOT_FOUND") -> None:
        super().__init__(detail=detail, code=code, status_code=404)


class ConflictError(AppException):
    def __init__(self, detail: str, code: str = "CONFLICT") -> None:
        super().__init__(detail=detail, code=code, status_code=409)


class UnauthorizedError(AppException):
    def __init__(
        self, detail: str = "Could not validate credentials", code: str = "UNAUTHORIZED"
    ) -> None:
        super().__init__(detail=detail, code=code, status_code=401)


class ForbiddenError(AppException):
    def __init__(self, detail: str = "Insufficient permissions", code: str = "FORBIDDEN") -> None:
        super().__init__(detail=detail, code=code, status_code=403)


async def app_exception_handler(_request: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "code": exc.code},
    )
