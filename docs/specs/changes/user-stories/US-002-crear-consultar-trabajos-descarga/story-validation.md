---
type: story-validation
story: ./README.md
updated: 2026-11-16
story_points: 5
---
# Validación — US-002: Crear y consultar trabajos de descarga

## Complejidad sugerida

- **Story points:** 5
- **Justificación:** validación de parámetros (incluidos los dígitos verificadores de cédula y RUC), ciclo de vida del trabajo con un solo trabajo a la vez y un puerto de ejecución; sin integración externa real, con riesgo medio por las reglas de validación.

## INVEST

| Letra | Criterio      | Resultado | Notas |
| ----- | ------------- | --------- | ----- |
| **I** | Independiente | Met | Depende solo de US-001, que se implementa antes; no depende de la descarga real. |
| **N** | Negociable    | Met | El detalle de los campos y de la validación se puede ajustar sin cambiar el valor. |
| **V** | Valiosa       | Met | Permite pedir una descarga y seguir su avance desde otra aplicación. |
| **E** | Estimable     | Met | Reglas de validación y estados definidos en el SRS-001. |
| **S** | Pequeña       | Met | Dos endpoints y un ciclo de vida; la descarga real queda fuera. |
| **T** | Testeable     | Met | Se prueba con el cliente HTTP de pruebas y un ejecutor simulado. |

## Definition of Ready (DoR)

| Criterio DoR                       | Estado | Notas |
| ---------------------------------- | ------ | ----- |
| Dependencias listas                | Met | Depende de [US-001](../US-001-api-local-token-errores/README.md), definida y lista para implementarse primero. |
| Inputs/outputs claros              | Met | Datos de entrada de FR-001 y estados y resultado de la sección 1.3 del SRS-001. |
| Repositorios definidos             | Met | App-Contable, existente. |
| Sin decisiones técnicas pendientes | Met | ADR-006 y ADR-007 aceptados. |
| Referencias de UI                  | N/A | Sin interfaz gráfica. |
| Sin aclaraciones pendientes        | Met | Los dos puntos de Observaciones son supuestos documentados que no bloquean. |
