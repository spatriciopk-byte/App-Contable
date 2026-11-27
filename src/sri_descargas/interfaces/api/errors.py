"""Errores de la API: registro código → estado HTTP y mensaje, excepción ApiError y manejadores.

Toda respuesta de error usa el formato único ``{"error": {"code", "message", "details"?}}`` con el
mensaje en español y sin trazas internas. Para agregar un código nuevo basta con sumar su entrada a
``ERROR_REGISTRY``; los manejadores no cambian.
"""

import logging
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, cast

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from sri_descargas.domain.enums.error_code_enum import ErrorCode

_LOGGER = logging.getLogger(__name__)

# Estado HTTP que se usa cuando un código sin estado propio se lanza como error de la petición
_DEFAULT_HTTP_STATUS = 500


@dataclass(frozen=True)
class ErrorSpec:
    """Especificación de un código de error.

    Attributes:
        http_status: Estado HTTP de la respuesta; ``None`` en los errores de ejecución de un
            trabajo, que no son errores HTTP (se informan en el campo ``error`` del trabajo).
        message: Mensaje por defecto, en español.
    """

    http_status: int | None
    message: str


ERROR_REGISTRY: dict[ErrorCode, ErrorSpec] = {
    ErrorCode.TOKEN_MISSING: ErrorSpec(
        401, "Falta el token. Envíe la cabecera Authorization con el esquema Bearer."
    ),
    ErrorCode.TOKEN_INVALID: ErrorSpec(401, "El token no es válido."),
    ErrorCode.TOKEN_EXPIRED: ErrorSpec(401, "El token expiró. Renueve el token."),
    ErrorCode.TOKEN_REVOKED: ErrorSpec(401, "El token fue revocado."),
    ErrorCode.SESSION_INVALID: ErrorSpec(401, "La sesión de la aplicación no es válida."),
    ErrorCode.SESSION_EXPIRED: ErrorSpec(401, "La sesión de la aplicación expiró."),
    ErrorCode.INSUFFICIENT_PERMISSIONS: ErrorSpec(
        403, "El token no tiene permiso para esta operación."
    ),
    ErrorCode.JOB_NOT_FOUND: ErrorSpec(404, "No existe un trabajo con ese identificador."),
    ErrorCode.ROUTE_NOT_FOUND: ErrorSpec(404, "La ruta solicitada no existe."),
    ErrorCode.METHOD_NOT_ALLOWED: ErrorSpec(
        405, "El método HTTP no está permitido para esta ruta."
    ),
    ErrorCode.JOB_IN_PROGRESS: ErrorSpec(
        409, "Ya hay una descarga en curso. Espere a que termine o cancélela antes de iniciar otra."
    ),
    ErrorCode.JOB_ALREADY_FINISHED: ErrorSpec(
        409, "El trabajo ya terminó, por lo que no se puede cancelar."
    ),
    ErrorCode.JOB_NOT_RETRYABLE: ErrorSpec(
        409, "El trabajo no tiene claves faltantes para reintentar."
    ),
    ErrorCode.LISTING_TOO_LARGE: ErrorSpec(413, "El listado supera el tamaño máximo permitido."),
    ErrorCode.HOST_NOT_ALLOWED: ErrorSpec(400, "El host de la petición no está permitido."),
    ErrorCode.INVALID_PARAMETERS: ErrorSpec(422, "Los datos enviados no son válidos."),
    ErrorCode.INVALID_LISTING_FILE: ErrorSpec(422, "El listado subido no es válido."),
    ErrorCode.LISTING_IDENTIFICATION_MISMATCH: ErrorSpec(
        422, "La identificación enviada no coincide con la del receptor del listado."
    ),
    ErrorCode.INTERNAL_ERROR: ErrorSpec(500, "Ocurrió un error inesperado al atender la petición."),
    ErrorCode.SRI_CREDENTIALS_REJECTED: ErrorSpec(
        None, "El portal del SRI rechazó la identificación o la clave."
    ),
    ErrorCode.SRI_UNAVAILABLE: ErrorSpec(None, "El portal del SRI no está disponible."),
    ErrorCode.CAPTCHA_TIMEOUT: ErrorSpec(
        None, "No se resolvió el captcha en 5 minutos. Vuelva a crear la descarga."
    ),
    ErrorCode.STORAGE_ERROR: ErrorSpec(
        None, "No se pudo escribir en la carpeta de destino de los archivos."
    ),
}


class ApiError(Exception):
    """Error de la API que se convierte en la respuesta de error con formato único."""

    def __init__(
        self,
        code: ErrorCode,
        message: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        """Crea el error.

        Args:
            code: Código del catálogo.
            message: Mensaje en español; si se omite se usa el mensaje por defecto del código.
            details: Información adicional estructurada (opcional).
        """
        specification = ERROR_REGISTRY[code]
        super().__init__(message or specification.message)
        self.code = code
        self.message = message or specification.message
        self.details = details


def build_error_body(
    code: ErrorCode, message: str, details: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Construye el cuerpo ``{"error": {...}}`` de una respuesta de error.

    Args:
        code: Código del catálogo.
        message: Mensaje en español.
        details: Información adicional; se omite del cuerpo si es ``None``.

    Returns:
        El cuerpo listo para serializar como JSON.
    """
    error: dict[str, Any] = {"code": code.value, "message": message}
    if details is not None:
        error["details"] = details
    return {"error": error}


def error_response(
    code: ErrorCode,
    message: str | None = None,
    details: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    """Construye la respuesta HTTP de un error con el formato único.

    Args:
        code: Código del catálogo; su estado HTTP sale del registro.
        message: Mensaje en español; por defecto el del registro.
        details: Información adicional opcional.
        headers: Cabeceras opcionales de la respuesta.

    Returns:
        La respuesta JSON lista para enviar.
    """
    specification = ERROR_REGISTRY[code]
    status = specification.http_status or _DEFAULT_HTTP_STATUS
    body = build_error_body(code, message or specification.message, details)
    return JSONResponse(status_code=status, content=body, headers=headers)


def _validation_message(errors: Sequence[Any]) -> str:
    """Resume los campos inválidos sin repetir nunca los valores recibidos."""
    if any(error.get("type") == "json_invalid" for error in errors):
        return "El cuerpo de la petición no es un JSON válido."
    fields: dict[str, str] = {}
    for error in errors:
        location = [str(part) for part in error.get("loc", ())[1:]]
        name = ".".join(location) or "cuerpo"
        fields[name] = "falta" if error.get("type") == "missing" else "valor inválido"
    detail = ", ".join(f"{name} ({reason})" for name, reason in fields.items())
    return f"Datos inválidos: {detail}." if detail else "Los datos enviados no son válidos."


async def _handle_api_error(request: Request, exc: Exception) -> JSONResponse:
    error = cast(ApiError, exc)
    return error_response(error.code, error.message, error.details)


async def _handle_validation_error(request: Request, exc: Exception) -> JSONResponse:
    validation = cast(RequestValidationError, exc)
    return error_response(ErrorCode.INVALID_PARAMETERS, _validation_message(validation.errors()))


async def _handle_http_exception(request: Request, exc: Exception) -> JSONResponse:
    http_error = cast(StarletteHTTPException, exc)
    headers = dict(http_error.headers) if http_error.headers else None
    if http_error.status_code == 404:
        return error_response(ErrorCode.ROUTE_NOT_FOUND, headers=headers)
    if http_error.status_code == 405:
        return error_response(ErrorCode.METHOD_NOT_ALLOWED, headers=headers)
    if http_error.status_code >= 500:
        return error_response(ErrorCode.INTERNAL_ERROR, headers=headers)
    return error_response(ErrorCode.INVALID_PARAMETERS, headers=headers)


async def _handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    # Solo se registra el tipo de la excepción: su mensaje podría contener datos sensibles
    _LOGGER.error(
        "Error inesperado al atender %s %s: %s",
        request.method,
        request.url.path,
        type(exc).__name__,
    )
    return error_response(ErrorCode.INTERNAL_ERROR)


def register_error_handlers(app: FastAPI) -> None:
    """Registra los manejadores que convierten toda excepción en el formato único de error.

    Args:
        app: Aplicación FastAPI a la que se agregan los manejadores.
    """
    app.add_exception_handler(ApiError, _handle_api_error)
    app.add_exception_handler(RequestValidationError, _handle_validation_error)
    app.add_exception_handler(StarletteHTTPException, _handle_http_exception)
    app.add_exception_handler(Exception, _handle_unexpected_error)
