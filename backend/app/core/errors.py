from http import HTTPStatus
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException


class ErrorResponse(BaseModel):
    detail: str
    error_code: str
    metadata: dict[str, Any] | None = None


class AppError(Exception):
    """Application error that maps cleanly to an API response."""

    def __init__(
        self,
        detail: str,
        *,
        error_code: str = "application_error",
        status_code: int = HTTPStatus.BAD_REQUEST,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        self.detail = detail
        self.error_code = error_code
        self.status_code = status_code
        self.metadata = metadata
        super().__init__(detail)


def _build_error_response(
    *,
    detail: str,
    error_code: str,
    status_code: int,
    metadata: dict[str, Any] | None = None,
) -> JSONResponse:
    payload = ErrorResponse(
        detail=detail,
        error_code=error_code,
        metadata=metadata,
    )
    return JSONResponse(status_code=status_code, content=payload.model_dump())


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        return _build_error_response(
            detail=exc.detail,
            error_code=exc.error_code,
            status_code=exc.status_code,
            metadata=exc.metadata,
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        _: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return _build_error_response(
            detail="Request validation failed.",
            error_code="validation_error",
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
            metadata={"errors": exc.errors()},
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(
        _: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        detail = exc.detail if isinstance(exc.detail, str) else "HTTP error."
        return _build_error_response(
            detail=detail,
            error_code="http_error",
            status_code=exc.status_code,
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_: Request, exc: Exception) -> JSONResponse:
        return _build_error_response(
            detail="An unexpected server error occurred.",
            error_code="internal_server_error",
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
            metadata={"exception_type": exc.__class__.__name__},
        )
