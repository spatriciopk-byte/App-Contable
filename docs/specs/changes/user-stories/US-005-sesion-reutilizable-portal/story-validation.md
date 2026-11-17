---
type: story-validation
story: ./README.md
updated: 2026-11-17
story_points: 8
---
# Validación — US-005: Sesión reutilizable del portal SRI en Línea

## Complejidad sugerida

- **Story points:** 8
- **Justificación:** automatización de navegador con estados de captcha y sesión persistente; incertidumbre sobre el portal real.

## INVEST

| Letra | Criterio      | Resultado | Notas |
| ----- | ------------- | --------- | ----- |
| **I** | Independiente | Met | Depende solo de la bitácora (US-004). |
| **N** | Negociable | Met | Los tiempos y mensajes son ajustables. |
| **V** | Valiosa | Met | Sin sesión no hay descarga desde el portal. |
| **E** | Estimable | Partial | El comportamiento real del captcha y de la sesión guardada se confirma en LAB-002. |
| **S** | Pequeña | Partial | Cubre login, captcha y credenciales; es el límite razonable para una sesión reutilizable. |
| **T** | Testeable | Met | Se prueba con un doble del puerto y, manualmente, con el portal. |

## Definition of Ready (DoR)

| Criterio DoR | Estado | Notas |
| ------------ | ------ | ----- |
| Dependencias listas | Met | [US-004](../US-004-bitacora-mensual-bot/README.md) definida. |
| Inputs/outputs claros | Met | Entradas (identificación, clave) y errores definidos en el SRS-001. |
| Repositorios definidos | Met | App-Contable, existente. |
| Sin decisiones técnicas pendientes | Partial | El perfil persistente y los tiempos dependen de lo que confirme LAB-002. |
| Referencias de UI | N/A | Sin interfaz propia: usa la ventana de Edge del portal. |
| Sin aclaraciones pendientes | Not Met | LAB-002 sin concluir. |
