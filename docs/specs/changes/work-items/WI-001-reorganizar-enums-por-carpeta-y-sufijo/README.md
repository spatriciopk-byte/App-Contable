---
id: WI-001
type: work-item
status: Ready
kind: refactor
repository: App-Contable
assignee: "Patricio"
---
# WI-001: Reorganizar los enum en carpetas `enums/` con archivos `*_enum.py`

## Descripción

Hoy los enum están dispersos y su nombre de archivo no dice qué contienen: `ErrorCode` vive en `domain/error_codes.py` y `TokenValidationResult` está dentro del puerto `application/ports/token_validator.py`, mezclado con el contrato. Se quiere una estructura donde cada tipo de archivo tenga su carpeta y un sufijo que lo identifique al verlo (por ejemplo `error_code_enum.py`), empezando por los enum, que son lo que existe hoy.

El cambio es solo de organización: las clases, sus valores y el comportamiento de la API no cambian.

## Fuera de alcance

- Cambiar los valores o nombres de los códigos de error y de los resultados de validación.
- Mover los valores fijos de configuración (host, puerto) al environment: es [WI-002](../WI-002-configuracion-por-environment/README.md).
- Crear carpetas `utils/` u otras que hoy no tendrían contenido. Se crean cuando exista el primer archivo de ese tipo, siguiendo el mismo patrón de sufijos.
- Modificar los laboratorios de `tests/laboratorios/`.

## Reglas de negocio

- **BR-01:** Los identificadores y los nombres de archivo DEBEN ir en inglés, sin tildes, con `snake_case`; el nombre de un módulo Python no admite guiones. → verificado por AC-001

## Dependencias

- `sri_descargas.domain.error_codes.ErrorCode` — enum de códigos de error, usado por `interfaces/api/errors.py` y `interfaces/api/auth.py`.
- `sri_descargas.application.ports.token_validator.TokenValidationResult` — enum de resultados, usado por `infrastructure/auth/any_token_validator.py` y `interfaces/api/auth.py`.
- Import-linter (contrato `dominio-aislado`) y `scripts/arch/verify.py`: el dominio no debe importar nada de terceros.

## Referencias

- **Arquitectura:** [ADR-002](../../../../adr/ADR-002-arquitectura-hexagonal.md) (capas), [ADR-007](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md) (extensibilidad). Regla de estructura y sufijos: [ADR-010](../../../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md) (criterio `architecture/CR-007`).
- **Estándares:** [coding-style](../../../../standards/coding-style.md) (nomenclatura en inglés).

## Criterios de aceptación

- **AC-001 (Mantenibilidad):** Todo enum del código de producción DEBE estar en una carpeta `enums/` de su capa, en un archivo cuyo nombre termine en `_enum.py` y diga su contenido (`<contenido>_enum.py`).
- **AC-002 (Mantenibilidad):** `ErrorCode` DEBE quedar en `domain/enums/error_code_enum.py` y `TokenValidationResult` en `application/enums/token_validation_result_enum.py`; el puerto `token_validator.py` DEBE conservar solo el protocolo `TokenValidator` e importar el enum.
- **AC-003 (Compatibilidad):** Las clases movidas DEBEN conservar su nombre y sus valores, y las respuestas de la API, el manual y el OpenAPI DEBEN permanecer idénticos.
- **AC-004 (Mantenibilidad):** Una validación de arquitectura de `scripts/arch/verify.py` DEBE fallar cuando una clase que herede de `Enum`, `StrEnum` o `IntEnum` esté fuera de una carpeta `enums/` o en un archivo que no termine en `_enum.py`.
- **AC-005 (Mantenibilidad):** Los módulos antiguos NO DEBEN quedar como reexportaciones: todos los imports del código y de las pruebas DEBEN apuntar a la ubicación nueva.
- **AC-006 (Fiabilidad):** Las pruebas, Ruff, mypy, import-linter y `scripts/arch/verify.py` DEBEN pasar, con cobertura mínima del 80 %.

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── domain/
│   │   ├── - error_codes.py                          # se mueve a enums/
│   │   └── enums/
│   │       └── + error_code_enum.py                  # ErrorCode
│   ├── application/
│   │   ├── enums/
│   │   │   └── + token_validation_result_enum.py     # TokenValidationResult
│   │   └── ports/
│   │       └── ~ token_validator.py                  # solo el protocolo; importa el enum
│   ├── infrastructure/auth/
│   │   └── ~ any_token_validator.py                  # import nuevo
│   └── interfaces/api/
│       ├── ~ auth.py                                 # imports nuevos
│       └── ~ errors.py                               # import nuevo
├── tests/unit/ y tests/integration/api/              # ~ imports de los módulos movidos
└── scripts/arch/checks/
    └── ~ coding_style.py                             # + validación de ubicación y sufijo de enum
```

## Plan de implementación

- [ ] **IT-01** — Crear `domain/enums/` y `application/enums/` con sus `__init__.py` y mover los dos enum.
  Cada archivo lleva su docstring de módulo en español. El dominio no importa nada de terceros.
- [ ] **IT-02** — Dejar `token_validator.py` solo con el protocolo y actualizar todos los imports de `src/` y `tests/`.
- [ ] **IT-03** — Añadir la validación de arquitectura de ubicación y sufijo de enum, con su prueba.
  Se registra el requisito en el estándar `coding-style` (vía `arch-manage`).
- [ ] **IT-04** — Ejecutar la batería completa y confirmar que la API responde igual.

## Observaciones

- El ADR de estructura y sufijos ya está registrado: [ADR-010](../../../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md), en estado `Proposed`. Su criterio `architecture/CR-007` queda con verificación `Pending`; el chequeo se escribe en IT-03 y se registra en `scripts/arch/checks/architecture.py`.
- Hoy no existen `utils/` ni otros tipos de archivo que reorganizar; el ADR define el patrón para cuando aparezcan.
- Las pruebas llevan el marcador `@pytest.mark.tc(...)`; deben conservarlo al actualizar sus imports.
