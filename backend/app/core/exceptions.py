from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings


class AppError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        status_code: int,
        details: object | None = None,
    ):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details


def _error_response(
    status_code: int,
    code: str,
    message: str,
    details: object | None = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details,
            }
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
        return _error_response(
            exc.status_code,
            exc.code,
            exc.message,
            exc.details,
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        _: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        code_map = {
            400: "BAD_REQUEST",
            401: "UNAUTHORIZED",
            403: "FORBIDDEN",
            404: "NOT_FOUND",
            405: "METHOD_NOT_ALLOWED",
            409: "CONFLICT",
        }
        code = code_map.get(exc.status_code, f"HTTP_{exc.status_code}")
        message = (
            exc.detail if isinstance(exc.detail, str) else "Yêu cầu không hợp lệ"
        )
        details = exc.detail if isinstance(exc.detail, (dict, list)) else None
        return _error_response(exc.status_code, code, message, details)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _: Request, exc: RequestValidationError
    ) -> JSONResponse:
        details = [
            {
                "field": ".".join(str(part) for part in err["loc"]),
                "message": err["msg"],
                "type": err["type"],
            }
            for err in exc.errors()
        ]
        return _error_response(
            422,
            "VALIDATION_ERROR",
            "Dữ liệu không hợp lệ",
            details,
        )

    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(_: Request, exc: IntegrityError) -> JSONResponse:
        orig_msg = str(exc.orig) if exc.orig else str(exc)
        return _error_response(
            409,
            "DB_INTEGRITY_ERROR",
            "Xung đột dữ liệu hoặc vi phạm ràng buộc cơ sở dữ liệu",
            orig_msg if getattr(settings, "DEBUG", False) else None,
        )

    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_error_handler(
        _: Request, exc: SQLAlchemyError
    ) -> JSONResponse:
        return _error_response(
            500,
            "DATABASE_ERROR",
            "Lỗi truy vấn cơ sở dữ liệu",
            str(exc) if getattr(settings, "DEBUG", False) else None,
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
        return _error_response(
            500,
            "INTERNAL_SERVER_ERROR",
            "Đã xảy ra lỗi hệ thống",
            str(exc) if getattr(settings, "DEBUG", False) else None,
        )