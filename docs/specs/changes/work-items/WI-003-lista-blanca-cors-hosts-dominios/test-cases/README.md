# Casos de prueba — WI-003: Lista blanca editable de orígenes CORS, hosts entrantes y dominios salientes

| TC | Perspectiva | Tipo de prueba | Estado | Prioridad | Criterio de aceptación |
|----|-------------|----------------|--------|-----------|------------------------|
| [TC-001](./TC-001-ac001-varios-origenes-solo-listados-limite.md) | Boundary | API Test | Ready | Alta | AC-001 |
| [TC-002](./TC-002-ac001-origen-con-esquema-o-puerto-distinto-limite.md) | Boundary | API Test | Ready | Alta | AC-001 |
| [TC-003](./TC-003-ac002-host-rechazado-formato-unico-error.md) | Error | API Test | Ready | Alta | AC-002 |
| [TC-004](./TC-004-ac002-host-con-puerto-permitido-limite.md) | Boundary | API Test | Ready | Media | AC-002 |
| [TC-005](./TC-005-ac003-guardian-dominio-listado-permitido-happy.md) | Happy Path | Unit | Ready | Alta | AC-003 |
| [TC-006](./TC-006-ac003-guardian-dominio-no-listado-bloquea-error.md) | Error | Unit, Integration | Ready | Alta | AC-003 |
| [TC-007](./TC-007-ac003-guardian-sufijo-falso-y-subdominio-limite.md) | Boundary | Unit | Ready | Alta | AC-003 |
| [TC-008](./TC-008-ac003-cliente-redireccion-a-dominio-no-permitido-error.md) | Error | Integration | Ready | Alta | AC-003 |
| [TC-009](./TC-009-ac003-bloqueo-registrado-sin-datos-sensibles-error.md) | Error | Unit | Ready | Alta | AC-003 |
| [TC-010](./TC-010-ac004-editar-lista-y-reiniciar-aplica-el-cambio-happy.md) | Happy Path | Integration | Ready | Media | AC-004 |
| [TC-011](./TC-011-ac005-dominio-y-aplicacion-no-importan-tomllib-happy.md) | Happy Path | Unit | Ready | Media | AC-005 |
| [TC-012](./TC-012-ac006-toml-con-sintaxis-invalida-error.md) | Error | Unit, Integration | Ready | Alta | AC-006 |
| [TC-013](./TC-013-ac006-entradas-vacias-o-solo-espacios-limite.md) | Boundary | Unit | Ready | Alta | AC-006 |
| [TC-014](./TC-014-ac006-valor-comodin-en-las-tres-listas-error.md) | Error | Unit | Ready | Alta | AC-006 |
| [TC-015](./TC-015-ac006-seccion-o-clave-ausente-error.md) | Error | Unit | Ready | Alta | AC-006 |
| [TC-016](./TC-016-ac007-allowlist-versionada-con-valores-por-defecto-happy.md) | Happy Path | Unit | Ready | Alta | AC-007 |
| [TC-017](./TC-017-ac007-comentarios-explican-como-editar-happy.md) | Happy Path | Unit | Ready | Baja | AC-007 |
| [TC-018](./TC-018-ac008-documentacion-de-listas-y-host-not-allowed-happy.md) | Happy Path | Integration | Ready | Media | AC-008 |
| [TC-019](./TC-019-ac009-criterios-de-seguridad-y-api-verificados-happy.md) | Happy Path | Unit | Ready | Media | AC-009 |
| [TC-020](./TC-020-ac010-bateria-de-calidad-completa-happy.md) | Happy Path | Manual | Ready | Alta | AC-010 |
| [TC-021](./TC-021-ac011-host-de-escucha-en-la-lista-arranca-happy.md) | Happy Path | Unit | Ready | Alta | AC-011 |
| [TC-022](./TC-022-ac011-host-de-escucha-fuera-de-la-lista-error.md) | Error | Unit, Integration | Ready | Alta | AC-011 |
| [TC-023](./TC-023-ac011-host-no-local-permitido-si-figura-en-la-lista-limite.md) | Boundary | Unit | Ready | Alta | AC-011 |
| [TC-024](./TC-024-ac012-ambiente-por-defecto-es-dev-happy.md) | Happy Path | Unit | Ready | Alta | AC-012 |
| [TC-025](./TC-025-ac012-ambiente-qa-o-prod-por-variable-happy.md) | Happy Path | Unit | Ready | Alta | AC-012 |
| [TC-026](./TC-026-ac012-ambiente-desconocido-o-archivo-ausente-error.md) | Error | Unit | Ready | Alta | AC-012 |
| [TC-027](./TC-027-ac012-variable-obligatoria-sin-definir-error.md) | Error | Unit | Ready | Alta | AC-012 |
| [TC-028](./TC-028-ac012-sin-valores-por-defecto-en-el-codigo-happy.md) | Happy Path | Unit | Ready | Alta | AC-012 |
| [TC-029](./TC-029-ac013-archivos-env-versionados-sin-secretos-happy.md) | Happy Path | Unit | Ready | Alta | AC-013 |
| [TC-030](./TC-030-ac007-origenes-cors-por-ambiente-limite.md) | Boundary | Unit | Ready | Media | AC-007 |
