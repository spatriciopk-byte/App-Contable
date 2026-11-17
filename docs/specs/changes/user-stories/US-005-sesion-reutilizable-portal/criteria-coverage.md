# Reporte de cobertura — US-005-sesion-reutilizable-portal

**Veredicto:** ⚠️ Aprobado con observaciones
**Fecha:** 2026-11-17 16:35
**Rama:** feature/US-005-sesion-reutilizable-portal
**Commit:** a3978a7
**Trabajo:** [US-005](./README.md)

## Resumen

Los siete criterios están cubiertos por pruebas automatizadas que pasan, pero las que tocan el portal real (AC-001, AC-002) se ejecutaron contra una página simulada: la verificación manual con el portal queda pendiente.

**Pruebas:** caché fresca de `quality-check` (commit a3978a7, 2026-11-17). unit `PASS` · pruebas-integracion `PASS`.

**Cobertura de criterios de aceptación**

| Total | ✅ Cubierto | ⚠️ Parcial | ❌ Sin cubrir |
| ----- | --------- | --------- | ------------ |
| 7     | 7         | 0         | 0            |

## Cobertura por criterio

| Criterio | Descripción | Estado | Observaciones |
| -------- | ----------- | ------ | ------------- |
| AC-001 | Sesión reutilizable mediante un puerto; reutiliza la sesión guardada vigente | ✅ Cubierto | Mapeo inferido (la US no tiene test cases). Con página simulada; falta la prueba manual con el portal real. |
| AC-002 | Espera de captcha hasta 5 minutos y `CAPTCHA_TIMEOUT` con evento de error y captura | ✅ Cubierto | Mapeo inferido. Los selectores del desafío no están verificados contra el portal real. |
| AC-003 | Un solo intento de login; rechazo → `SRI_CREDENTIALS_REJECTED` en español | ✅ Cubierto | Mapeo inferido. |
| AC-004 | Sin clave guardada ni logs; sin servicios de resolución de captcha | ✅ Cubierto | Mapeo inferido. «Sin servicio de captcha» lo garantiza además `security/CR-003` (estático). |
| AC-005 | URLs y selectores en un único módulo | ✅ Cubierto | Mapeo inferido; además `security/CR-004`. |
| AC-006 | Navegador cerrado al terminar, fallar o cancelarse | ✅ Cubierto | Mapeo inferido. Con un navegador simulado. |
| AC-007 | Sesión reutilizable por cualquier consulta | ✅ Cubierto | Mapeo inferido. |

## Matriz de trazabilidad

| Criterio | TC | Tipo | Evidencia | Ejecución | Resultado |
| -------- | -- | ---- | --------- | --------- | --------- |
| AC-001 | — | Unit | `tests/unit/test_portal_session_logic.py` | quality-check | ✅ Pasó |
| AC-001 | — | Unit | `tests/unit/test_portal_session_port.py` | quality-check | ✅ Pasó |
| AC-002 | — | Unit | `tests/unit/test_captcha_waiter.py` | quality-check | ✅ Pasó |
| AC-003 | — | Unit | `tests/unit/test_portal_session_logic.py` | quality-check | ✅ Pasó |
| AC-004 | — | Unit | `tests/unit/test_portal_credentials.py` | quality-check | ✅ Pasó |
| AC-004 | — | Unit | `tests/unit/test_portal_session_logic.py` | quality-check | ✅ Pasó |
| AC-005 | — | Unit | `tests/unit/test_portal_selectors.py` | quality-check | ✅ Pasó |
| AC-006 | — | Unit | `tests/unit/test_portal_session_logic.py` | quality-check | ✅ Pasó |
| AC-007 | — | Unit | `tests/unit/test_portal_session_port.py` | quality-check | ✅ Pasó |

## Observaciones y pendientes

- AC-001 y AC-002: la prueba contra el portal real es manual (credenciales de `%USERPROFILE%\.app-contable\.env`) y no se ejecutó; confirmar también los selectores del captcha.
- El adaptador de `sri_portal/` queda fuera de la cobertura por configuración del proyecto.

<!-- coverage-verify:verdict=APPROVED_WITH_NOTES · fingerprint=262086201c301efc6c262e967441c5a13ade21f7 · spec=34a4a1c43f4663208b2bca5fa60e620f2f06e9fc · generated=2026-11-17 -->
