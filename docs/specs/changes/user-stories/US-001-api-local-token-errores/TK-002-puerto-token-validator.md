---
id: TK-002
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-002: Puerto TokenValidator y validador inicial que acepta cualquier token no vacío

## Descripción

Definir el puerto `TokenValidator` con el resultado de validación (válido, inválido, expirado, revocado, sesión inválida, sesión expirada, permisos insuficientes) y una implementación inicial que acepta cualquier token no vacío. El puerto permite sustituir la validación real sin tocar los endpoints ni los casos de uso.

## Dependencias

- `typing.Protocol` y `enum.StrEnum` de la biblioteca estándar — puerto y resultado.
- Capa `application/ports/` — ubicación del puerto, sin importar de infraestructura.
- Capa `infrastructure/` — ubicación de la implementación inicial.

## Referencias

- **Arquitectura:** [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Documentación técnica:** [API-002: salud del servicio](../../../../architecture/api-descargas/apis/API-002-salud-servicio.md#get-health) · [MD-006: Error de la API](../../../../architecture/api-descargas/models/MD-006-error-api.md)
- **Estándares:** [Estándares de API](../../../../standards/api.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── application/ports/
│   │   └── + token_validator.py              # puerto TokenValidator y TokenValidationResult
│   └── infrastructure/auth/
│       ├── + __init__.py                     # resumen del paquete
│       └── + any_token_validator.py          # acepta cualquier token no vacío
└── tests/unit/
    ├── + test_token_validator.py             # resultados del puerto
    └── + test_any_token_validator.py         # token vacío y no vacío
```

## Plan de implementación

- [ ] **IT-01** — Definir `TokenValidationResult` con los siete resultados del catálogo.
  Valores en inglés alineados con los códigos `TOKEN_*`, `SESSION_*` e `INSUFFICIENT_PERMISSIONS`.
- [ ] **IT-02** — Definir el puerto `TokenValidator` con `validate(token: str)`.
  Docstring y resumen del archivo en español.
- [ ] **IT-03** — Implementar `AnyTokenValidator`: válido si el token no está vacío ni son solo espacios, inválido si lo está.
  No registrar ni imprimir el token.
- [ ] **IT-04** — Escribir pruebas unitarias con nombres `test_<que>_<condicion>_<resultado_esperado>`.
  Cubrir token vacío, solo espacios, cualquier cadena no vacía y los siete resultados mediante un validador simulado.
