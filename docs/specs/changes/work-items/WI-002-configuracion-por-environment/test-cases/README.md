# Casos de prueba — WI-002: Cargar los valores fijos desde variables de entorno (`.env`)

| TC | Perspectiva | Tipo de prueba | Estado | Prioridad | Criterio de aceptación |
|----|-------------|----------------|--------|-----------|------------------------|
| [TC-001](./TC-001-ac001-valores-desde-dotenv-happy.md) | Happy Path | Unit, Integration | Ready | Alta | AC-001 |
| [TC-002](./TC-002-ac001-valores-desde-entorno-del-proceso-happy.md) | Happy Path | Unit | Ready | Alta | AC-001 |
| [TC-003](./TC-003-ac002-argumento-port-prevalece-happy.md) | Happy Path | Unit | Ready | Alta | AC-002 |
| [TC-004](./TC-004-ac002-entorno-prevalece-sobre-dotenv-limite.md) | Boundary | Unit | Ready | Alta | AC-002 |
| [TC-005](./TC-005-ac002-valores-por-defecto-happy.md) | Happy Path | Unit | Obsolete | Media | AC-002 |
| [TC-006](./TC-006-ac003-puerto-no-numerico-error.md) | Error | Unit | Ready | Alta | AC-003 |
| [TC-007](./TC-007-ac003-puerto-limites-1-y-65535-limite.md) | Boundary | Unit | Ready | Alta | AC-003 |
| [TC-008](./TC-008-ac003-host-vacio-en-dotenv-error.md) | Error | Unit, Integration | Ready | Alta | AC-003 |
| [TC-009](./TC-009-ac004-sin-literales-fuera-de-la-configuracion-happy.md) | Happy Path | Unit | Obsolete | Media | AC-004 |
| [TC-010](./TC-010-ac005-env-ejemplo-documenta-variables-happy.md) | Happy Path | Unit | Obsolete | Media | AC-005 |
| [TC-011](./TC-011-ac005-env-ignorado-por-git-limite.md) | Boundary | Unit | Ready | Alta | AC-005 |
| [TC-012](./TC-012-ac006-pydantic-settings-declarado-happy.md) | Happy Path | Unit | Ready | Media | AC-006 |
| [TC-013](./TC-013-ac007-api-documenta-variables-happy.md) | Happy Path | Integration | Ready | Media | AC-007 |
| [TC-014](./TC-014-ac007-especificaciones-reflejan-regla-host-happy.md) | Happy Path | Manual | Ready | Media | AC-007 |
| [TC-015](./TC-015-ac008-bateria-de-calidad-completa-happy.md) | Happy Path | Manual | Ready | Alta | AC-008 |
| [TC-016](./TC-016-ac009-hosts-locales-permitidos-happy.md) | Happy Path | Unit | Obsolete | Alta | AC-009 |
| [TC-017](./TC-017-ac009-host-no-local-rechazado-error.md) | Error | Unit, Integration | Obsolete | Alta | AC-009 |
