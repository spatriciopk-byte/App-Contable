"""Autenticación Bearer de la API: dependencia que valida el token con el puerto TokenValidator.

Las rutas protegidas la declaran como dependencia. El validador se toma de ``app.state`` para poder
sustituirlo (por la validación real o por uno simulado en pruebas) sin tocar los endpoints.
"""

from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from sri_descargas.application.enums.token_validation_result_enum import TokenValidationResult
from sri_descargas.application.ports.token_validator import TokenValidator
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.interfaces.api.errors import ApiError

# Resultado de la validación → código del catálogo de errores (agregar entradas amplía el mapeo)
VALIDATION_ERROR_CODES: dict[TokenValidationResult, ErrorCode] = {
    TokenValidationResult.INVALID: ErrorCode.TOKEN_INVALID,
    TokenValidationResult.EXPIRED: ErrorCode.TOKEN_EXPIRED,
    TokenValidationResult.REVOKED: ErrorCode.TOKEN_REVOKED,
    TokenValidationResult.SESSION_INVALID: ErrorCode.SESSION_INVALID,
    TokenValidationResult.SESSION_EXPIRED: ErrorCode.SESSION_EXPIRED,
    TokenValidationResult.INSUFFICIENT_PERMISSIONS: ErrorCode.INSUFFICIENT_PERMISSIONS,
}

# auto_error=False: el error lo construye require_token con el formato único de la API
_bearer_scheme = HTTPBearer(
    auto_error=False,
    description="Token de la aplicación consumidora, enviado como Authorization: Bearer <token>.",
)


def require_token(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)],
) -> None:
    """Exige un token Bearer válido; se usa como dependencia de las rutas protegidas.

    Args:
        request: Petición en curso; de su aplicación se toma el ``TokenValidator``.
        credentials: Credenciales Bearer de la cabecera ``Authorization``, si llegaron.

    Raises:
        ApiError: ``TOKEN_MISSING`` si falta el token; el código que corresponda al resultado del
            validador si el token no es válido (``401`` o ``403``).
    """
    if credentials is None or not credentials.credentials.strip():
        raise ApiError(ErrorCode.TOKEN_MISSING)
    validator: TokenValidator = request.app.state.token_validator
    result = validator.validate(credentials.credentials)
    if not result.is_valid:
        raise ApiError(VALIDATION_ERROR_CODES.get(result, ErrorCode.TOKEN_INVALID))
