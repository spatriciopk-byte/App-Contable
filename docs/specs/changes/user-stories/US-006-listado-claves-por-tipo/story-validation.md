---
type: story-validation
story: ./README.md
updated: 2026-11-17
story_points: 5
---
# Validación — US-006: Listado de claves de acceso recibidas por tipo de comprobante

## Complejidad sugerida

- **Story points:** 5
- **Justificación:** automatización del portal con filtros y descarga de archivos, más validación de claves; incertidumbre por el formato aún sin cerrar.

## INVEST

| Letra | Criterio      | Resultado | Notas |
| ----- | ------------- | --------- | ----- |
| **I** | Independiente | Met | Depende solo de la sesión del portal (US-005). |
| **N** | Negociable | Met | El diseño del registro de tipos es negociable. |
| **V** | Valiosa | Met | Sin listado no se conocen las claves a descargar. |
| **E** | Estimable | Partial | El formato real del listado se confirma en LAB-002. |
| **S** | Pequeña | Met | Un solo puerto con su registro. |
| **T** | Testeable | Met | Se prueba con listados grabados. |

## Definition of Ready (DoR)

| Criterio DoR | Estado | Notas |
| ------------ | ------ | ----- |
| Dependencias listas | Met | [US-005](../US-005-sesion-reutilizable-portal/README.md) definida. |
| Inputs/outputs claros | Partial | Entradas y salidas definidas; el formato del listado está por confirmar. |
| Repositorios definidos | Met | App-Contable, existente. |
| Sin decisiones técnicas pendientes | Met | ADR-007 define el patrón de registro. |
| Referencias de UI | N/A | Sin interfaz propia. |
| Sin aclaraciones pendientes | Not Met | LAB-002 sin concluir. |
