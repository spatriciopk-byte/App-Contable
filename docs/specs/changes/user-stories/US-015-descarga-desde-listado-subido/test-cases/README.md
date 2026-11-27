# Casos de prueba — US-015

| TC | Perspectiva | Tipo de prueba | Estado | Prioridad | Criterio de aceptación |
|----|-------------|----------------|--------|-----------|------------------------|
| [TC-001](./TC-001-subir-listado-valido-happy.md) | Happy Path | API Test | Ready | High | AC-001 |
| [TC-002](./TC-002-subir-listado-sin-token-error.md) | Error | API Test | Ready | High | AC-001 |
| [TC-003](./TC-003-listado-varios-meses-y-tipos-happy.md) | Happy Path | Unit, API Test | Ready | High | AC-002 |
| [TC-004](./TC-004-listado-claves-repetidas-e-invalidas-limite.md) | Boundary | Unit | Ready | Medium | AC-002 |
| [TC-005](./TC-005-listado-sin-columnas-del-sri-error.md) | Error | Unit, API Test | Ready | High | AC-003 |
| [TC-006](./TC-006-listado-vacio-o-sin-claves-limite.md) | Boundary | Unit, API Test | Ready | Medium | AC-003 |
| [TC-007](./TC-007-identification-coincide-con-receptor-happy.md) | Happy Path | API Test | Ready | High | AC-004 |
| [TC-008](./TC-008-listado-con-dos-receptores-error.md) | Error | Unit, API Test | Ready | High | AC-004 |
| [TC-009](./TC-009-identification-distinta-del-receptor-error.md) | Error | API Test | Ready | High | AC-004 |
| [TC-010](./TC-010-descarga-sin-portal-hasta-completar-happy.md) | Happy Path | Integration | Ready | High | AC-005 |
| [TC-011](./TC-011-subir-con-trabajo-activo-error.md) | Error | API Test | Ready | High | AC-005 |
| [TC-012](./TC-012-cancelar-trabajo-listing-happy.md) | Happy Path | API Test | Ready | Medium | AC-005 |
| [TC-013](./TC-013-reanudar-sin-duplicar-en-pending-happy.md) | Happy Path | Integration | Ready | High | AC-006 |
| [TC-014](./TC-014-redescargar-si-falta-el-xml-limite.md) | Boundary | Unit, Integration | Ready | High | AC-006 |
| [TC-015](./TC-015-download-mode-desconocido-error.md) | Error | Unit, API Test | Ready | Medium | AC-006 |
| [TC-016](./TC-016-trabajo-del-portal-usa-el-servicio-compartido-happy.md) | Happy Path | Unit | Ready | High | AC-007 |
| [TC-017](./TC-017-limite-de-tamano-exacto-limite.md) | Boundary | API Test | Ready | High | AC-008 |
| [TC-018](./TC-018-cuerpo-enorme-sin-token-error.md) | Error | API Test | Ready | Medium | AC-008 |
| [TC-019](./TC-019-archivo-no-se-conserva-ni-se-registra-happy.md) | Happy Path | Integration | Ready | High | AC-008 |
| [TC-020](./TC-020-documentacion-de-la-api-completa-happy.md) | Happy Path | Integration | Ready | Medium | AC-009 |
