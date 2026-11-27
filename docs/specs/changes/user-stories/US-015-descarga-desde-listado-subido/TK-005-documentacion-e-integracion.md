---
id: TK-005
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-005: Documentación de la API y prueba de integración

## Descripción

Dejar documentado el endpoint nuevo en el manual de uso, en el contrato técnico de `docs/architecture/api-descargas/` y en OpenAPI, y comprobar de punta a punta que un listado ficticio con el formato del SRI produce los XML por el web service simulado sin abrir el portal. Cierra la historia comprobando que el trabajo de descarga actual sigue igual.

## Dependencias

- Endpoint y caso de uso (TK-003 y TK-004) — comportamiento a documentar y probar.
- `respx` y los listados de [`tests/integration/fixtures/listados/`](../../../../../tests/integration/fixtures/listados/) — HTTP simulado y listado ficticio.
- Carpeta de salida por mes (ADR-008) — el listado subido no se guarda; solo los XML.

## Referencias

- **Arquitectura:** [ADR-009: Documentación de la API](../../../../adr/ADR-009-documentacion-de-la-api.md)
- **Contrato:** [API-001: trabajos de descarga](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md) · [FL-001: Ciclo de vida del trabajo](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md) · [README de la capability](../../../../architecture/api-descargas/README.md). [API-003: descarga desde un listado subido](../../../../architecture/api-descargas/apis/API-003-descarga-desde-listado.md#post-downloads-from-listing) documenta el endpoint nuevo.
- **Manual:** [Manual de la API](../../../../manual-api/README.md)
- **Estándares:** [Estándares de API](../../../../standards/api.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── docs/
│   ├── ~ manual-api/README.md                  # para qué sirve, entradas, respuestas, errores y ejemplos
│   └── architecture/api-descargas/
│       ├── ~ README.md                         # índice con API-003
│       └── ~ flows/FL-001-ciclo-vida-trabajo.md # trabajo LISTING sin portal
└── tests/integration/
    └── + test_descarga_desde_listado.py        # listado ficticio, SOAP simulado y conciliación
```

## Plan de implementación

- [ ] **IT-01** — Actualizar `docs/manual-api/README.md` con el endpoint: para qué sirve, entradas con tipos, respuestas, errores y un ejemplo de llamada con el archivo del SRI.
- [ ] **IT-02** — Enlazar el `API-003` en el README de la capability y reflejar en `FL-001` el trabajo `LISTING` sin captcha.
- [ ] **IT-03** — Verificar que el OpenAPI generado incluye la ruta, sus errores y ejemplos, coherentes con el manual y el contrato.
- [ ] **IT-04** — Escribir la prueba de integración de punta a punta con un listado ficticio de varios meses y tipos, `respx` para el SOAP y un portal que falla si se abre.
- [ ] **IT-05** — Ejecutar pytest, Ruff, mypy, import-linter y `scripts/arch/verify.py`; todo debe pasar.

## Observaciones

Sin pendientes documentados.
