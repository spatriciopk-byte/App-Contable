"""Utilidades para inspeccionar la aplicación y verificar los criterios del estándar de API.

Descubren las rutas desde la propia aplicación, de modo que los endpoints que se agreguen en
historias futuras queden cubiertos por las pruebas de ``api/CR-001`` a ``api/CR-006`` sin editarlas.
"""

from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from sri_descargas.domain.enums.error_code_enum import ErrorCode

# Rutas públicas: la única excepción al estándar api/autenticacion-bearer
PUBLIC_OPERATIONS = {("GET", "/health")}

# Identificador de relleno para los parámetros de ruta (por ejemplo, ``{job_id}``)
PLACEHOLDER_ID = "00000000-0000-4000-8000-000000000000"

MANUAL_PATH = Path(__file__).resolve().parents[3] / "docs" / "manual-api" / "README.md"

_IGNORED_METHODS = {"HEAD", "OPTIONS"}
_METHODS_WITH_BODY = {"POST", "PUT", "PATCH"}


def _collect_routes(routes: list[Any], prefix: str) -> list[tuple[APIRoute, str]]:
    """Recorre las rutas, entrando en los routers incluidos (``include_router``) con su prefijo."""
    collected: list[tuple[APIRoute, str]] = []
    for route in routes:
        if isinstance(route, APIRoute):
            collected.append((route, prefix + route.path))
        elif hasattr(route, "original_router"):
            included_prefix = prefix + route.include_context.prefix
            collected.extend(_collect_routes(route.original_router.routes, included_prefix))
    return collected


def api_routes(app: FastAPI) -> list[tuple[APIRoute, str]]:
    """Devuelve las rutas de la API con su ruta completa, sin las de documentación."""
    return _collect_routes(list(app.routes), "")


def api_operations(app: FastAPI) -> list[tuple[str, str]]:
    """Devuelve las operaciones (método, ruta) de la API, por ejemplo ``("GET", "/health")``."""
    operations = []
    for route, full_path in api_routes(app):
        for method in sorted(route.methods - _IGNORED_METHODS):
            operations.append((method, full_path))
    return operations


def concrete_path(path: str) -> str:
    """Reemplaza los parámetros de ruta por un identificador de relleno."""
    parts = [PLACEHOLDER_ID if part.startswith("{") else part for part in path.split("/")]
    return "/".join(parts)


def call_operation(client: TestClient, method: str, path: str, **options: Any) -> Any:
    """Invoca una operación con un identificador de relleno y, si aplica, un cuerpo vacío."""
    if method in _METHODS_WITH_BODY and "json" not in options:
        options["json"] = {}
    return client.request(method, concrete_path(path), **options)


def operations_without_bearer_protection(app: FastAPI) -> list[str]:
    """Lista las operaciones no públicas que no responden ``401 TOKEN_MISSING`` sin token."""
    client = TestClient(app, raise_server_exceptions=False)
    offenders = []
    for method, path in api_operations(app):
        if (method, path) in PUBLIC_OPERATIONS:
            continue
        response = call_operation(client, method, path)
        error = response.json().get("error", {}) if response.status_code == 401 else {}
        if error.get("code") != ErrorCode.TOKEN_MISSING.value:
            offenders.append(f"{method} {path}")
    return offenders


def error_body_problems(body: Any) -> list[str]:
    """Devuelve los problemas de un cuerpo de error respecto del formato único de la API."""
    problems = []
    if not isinstance(body, dict) or set(body) != {"error"}:
        return ["el cuerpo debe tener solo la clave 'error'"]
    error = body["error"]
    if error.get("code") not in {code.value for code in ErrorCode}:
        problems.append(f"código fuera del catálogo: {error.get('code')}")
    if not isinstance(error.get("message"), str) or not error["message"].strip():
        problems.append("falta el mensaje en español")
    if "details" in error and not isinstance(error["details"], dict):
        problems.append("'details' debe ser un objeto")
    unknown = set(error) - {"code", "message", "details"}
    if unknown:
        problems.append(f"campos no permitidos: {sorted(unknown)}")
    return problems


def operations_missing_in_manual(app: FastAPI, manual: str) -> list[str]:
    """Lista las operaciones registradas que no aparecen en el manual (método y ruta)."""
    return [
        f"{method} {path}"
        for method, path in api_operations(app)
        if f"`{method} {path}`" not in manual
    ]


def error_codes_missing_in_manual(manual: str) -> list[str]:
    """Lista los códigos de ``ErrorCode`` que no figuran en el manual."""
    return [code.value for code in ErrorCode if f"`{code.value}`" not in manual]


def _has_examples(schema: dict[str, Any], components: dict[str, Any]) -> bool:
    """Indica si un esquema (o el componente al que apunta) declara ejemplos."""
    if "examples" in schema or "example" in schema:
        return True
    reference = schema.get("$ref")
    if reference:
        component = components.get(reference.rsplit("/", 1)[-1], {})
        return bool(component.get("examples") or component.get("example"))
    return False


_BODY_MEDIA_TYPES = ("application/json", "multipart/form-data")


def _json_schema(content: dict[str, Any]) -> dict[str, Any] | None:
    for media_type in _BODY_MEDIA_TYPES:
        media = content.get(media_type)
        if media:
            return media.get("schema")
    return None


def openapi_problems(app: FastAPI) -> list[str]:
    """Lista lo que le falta a la documentación OpenAPI de cada operación.

    Exige resumen, descripción, modelo y ejemplo en la respuesta exitosa con cuerpo, y modelo y
    ejemplo en el cuerpo de la petición cuando la operación recibe uno.
    """
    document = app.openapi()
    components = document.get("components", {}).get("schemas", {})
    body_operations = {
        (method, full_path)
        for route, full_path in api_routes(app)
        if route.body_field is not None
        for method in route.methods
    }
    problems = []
    for path, methods in document["paths"].items():
        for method, operation in methods.items():
            name = f"{method.upper()} {path}"
            for field in ("summary", "description"):
                if not operation.get(field):
                    problems.append(f"{name}: falta {field}")
            if (method.upper(), path) in body_operations:
                body_schema = _json_schema(operation.get("requestBody", {}).get("content", {}))
                if body_schema is None or not _has_examples(body_schema, components):
                    problems.append(f"{name}: la petición necesita modelo y ejemplo")
            for status, response in operation["responses"].items():
                if not status.startswith("2") or "content" not in response:
                    continue
                response_schema = _json_schema(response["content"])
                if response_schema is None or not _has_examples(response_schema, components):
                    problems.append(f"{name}: la respuesta {status} necesita modelo y ejemplo")
    return problems
