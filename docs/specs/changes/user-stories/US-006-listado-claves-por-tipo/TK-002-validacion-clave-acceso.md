---
id: TK-002
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-002: Validación de la clave de acceso y mes de emisión

## Descripción

Validar una clave de acceso (49 dígitos y dígito verificador módulo 11) y obtener su mes de emisión de los dígitos 1–8, en el módulo de dominio de claves, para que el listado marque las inválidas y archive cada clave en su mes.

## Dependencias

- `domain/access_key.py` — se crea aquí o se amplía si US-007 TK-004 ya lo creó con el mes de emisión.
- Regla módulo 11 del SRI — dígito verificador.

## Referencias

- **Arquitectura:** [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/domain/
│   └── ~ access_key.py                        # validación módulo 11 y mes de emisión
└── tests/unit/
    └── ~ test_access_key.py                   # válidas, longitud, dígito verificador
```

## Plan de implementación

- [x] **IT-01** — Implementar la validación de 49 dígitos numéricos y del dígito verificador módulo 11.
- [x] **IT-02** — Calcular el mes de emisión `AAAA-MM` de los dígitos 1–8 (reutilizar la función de US-007 si ya existe).
  Coordinar con US-007 TK-004 para no duplicar.
- [x] **IT-03** — Escribir pruebas unitarias con claves válidas, de longitud incorrecta y con dígito verificador inválido.

## Observaciones

- Si US-007 TK-004 aún no se implementó, esta tarea crea el módulo y esa lo reutiliza.
