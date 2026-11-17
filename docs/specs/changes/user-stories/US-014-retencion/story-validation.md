---
type: story-validation
story: ./README.md
updated: 2026-11-17
story_points: 3
---
# Validación — US-014: Comprobante de retención (07): descarga, Excel y RIDE

## Complejidad sugerida

- **Story points:** 3
- **Justificación:** agrega un manejador al marco existente; riesgo bajo si el marco de factura queda sólido.

## INVEST

| Letra | Criterio      | Resultado | Notas |
| ----- | ------------- | --------- | ----- |
| **I** | Independiente | Met | Depende solo del marco de manejadores. |
| **N** | Negociable | Met | Las columnas se ajustan a la sección 9.1. |
| **V** | Valiosa | Met | Completa el conjunto de comprobantes del mes. |
| **E** | Estimable | Partial | Requiere la muestra real del XML de este tipo. |
| **S** | Pequeña | Met | Un manejador. |
| **T** | Testeable | Met | Se prueba con XML anonimizados del tipo. |

## Definition of Ready (DoR)

| Criterio DoR | Estado | Notas |
| ------------ | ------ | ----- |
| Dependencias listas | Met | [US-010](../US-010-ride-pdf-factura/README.md) definida. |
| Inputs/outputs claros | Met | Entradas y salidas definidas. |
| Repositorios definidos | Met | App-Contable, existente. |
| Sin decisiones técnicas pendientes | Met | Sin decisiones nuevas: reutiliza ADR-007. |
| Referencias de UI | N/A | Sin interfaz propia. |
| Sin aclaraciones pendientes | Partial | Falta la muestra de comprobantes de este tipo. |
