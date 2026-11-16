# Casos de prueba — US-001: Servidor de API local con token Bearer y errores uniformes

| TC | Perspectiva | Tipo de prueba | Estado | Prioridad | Criterio de aceptación |
|----|-------------|----------------|--------|-----------|------------------------|
| [TC-001](./TC-001-servidor-solo-loopback-happy.md) | Happy Path | Integration, E2E | Ready | Alta | AC-001 |
| [TC-002](./TC-002-servidor-conexion-externa-error.md) | Error | Manual | Ready | Alta | AC-001 |
| [TC-003](./TC-003-health-sin-token-happy.md) | Happy Path | API Test | Ready | Alta | AC-002 |
| [TC-004](./TC-004-health-authorization-invalida-limite.md) | Boundary | API Test | Ready | Media | AC-002 |
| [TC-005](./TC-005-ruta-protegida-token-valido-happy.md) | Happy Path | API Test | Ready | Alta | AC-003 |
| [TC-006](./TC-006-ruta-protegida-sin-token-error.md) | Error | API Test | Ready | Alta | AC-003 |
| [TC-007](./TC-007-ruta-protegida-esquema-vacio-limite.md) | Boundary | API Test | Ready | Media | AC-003 |
| [TC-008](./TC-008-token-no-vacio-aceptado-happy.md) | Happy Path | Unit, API Test | Ready | Alta | AC-004 |
| [TC-009](./TC-009-token-vacio-o-espacios-limite.md) | Boundary | Unit | Ready | Media | AC-004 |
| [TC-010](./TC-010-validador-rechaza-token-error.md) | Error | API Test | Ready | Alta | AC-005 |
| [TC-011](./TC-011-validador-sesion-invalida-error.md) | Error | API Test | Ready | Alta | AC-005 |
| [TC-012](./TC-012-validador-permisos-insuficientes-error.md) | Error | API Test | Ready | Alta | AC-005 |
| [TC-013](./TC-013-error-formato-unico-happy.md) | Happy Path | Unit, API Test | Ready | Alta | AC-006 |
| [TC-014](./TC-014-error-detalle-opcional-limite.md) | Boundary | Unit | Ready | Baja | AC-006 |
| [TC-015](./TC-015-error-inesperado-sin-trazas-error.md) | Error | Unit, API Test | Ready | Alta | AC-007 |
| [TC-016](./TC-016-token-no-aparece-en-logs-error.md) | Error | Integration | Ready | Alta | AC-008 |
| [TC-017](./TC-017-sustituir-validador-sin-tocar-endpoints-happy.md) | Happy Path | Integration | Ready | Media | AC-009 |
| [TC-018](./TC-018-puerto-por-defecto-happy.md) | Happy Path | Unit, Integration | Ready | Media | AC-010 |
| [TC-019](./TC-019-puerto-configurable-limite.md) | Boundary | Unit | Ready | Media | AC-010 |
| [TC-020](./TC-020-puerto-ocupado-error.md) | Error | Integration | Ready | Alta | AC-010 |
| [TC-021](./TC-021-ruta-inexistente-error.md) | Error | API Test | Ready | Media | AC-011 |
| [TC-022](./TC-022-metodo-no-permitido-error.md) | Error | API Test | Ready | Media | AC-011 |
| [TC-023](./TC-023-endpoints-documentados-en-manual-happy.md) | Happy Path | Integration | Ready | Media | AC-012 |
| [TC-024](./TC-024-codigos-de-error-en-manual-limite.md) | Boundary | Integration | Ready | Media | AC-012 |
| [TC-025](./TC-025-host-no-permitido-error.md) | Error | API Test | Ready | Alta | AC-001 |
| [TC-026](./TC-026-cors-origen-permitido-happy.md) | Happy Path | API Test | Ready | Alta | AC-001 |
| [TC-027](./TC-027-cors-origen-no-permitido-error.md) | Error | API Test | Ready | Alta | AC-001 |
| [TC-028](./TC-028-cors-lista-vacia-limite.md) | Boundary | API Test | Ready | Alta | AC-001 |
| [TC-029](./TC-029-host-configurable-por-entorno-happy.md) | Happy Path | Integration | Ready | Media | AC-001 |
| [TC-030](./TC-030-host-o-puerto-invalido-error.md) | Error | Integration | Ready | Alta | AC-001 |
| [TC-031](./TC-031-allowlist-invalida-error.md) | Error | Integration | Ready | Alta | AC-001 |
