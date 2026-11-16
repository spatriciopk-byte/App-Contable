---
type: story-validation
story: ./README.md
updated: 2026-11-16
story_points: 3
---
# Validación — US-003: Cancelar y reintentar trabajos de descarga

## Complejidad sugerida

- **Story points:** 3
- **Justificación:** dos endpoints sobre el ciclo de vida ya existente; la cancelación es cooperativa vía el puerto de ejecución y el reintento reutiliza la consulta al web service; riesgo bajo.

## INVEST

| Letra | Criterio      | Resultado | Notas |
| ----- | ------------- | --------- | ----- |
| **I** | Independiente | Met | Depende solo de US-002, que se implementa antes. |
| **N** | Negociable    | Met | Detalles como el mensaje o la política de interrupción al apagar el servidor son ajustables. |
| **V** | Valiosa       | Met | Evita descargas innecesarias y completa los faltantes sin repetir trabajo. |
| **E** | Estimable     | Met | Casos y códigos de error definidos en el SRS-001. |
| **S** | Pequeña       | Met | Dos endpoints. |
| **T** | Testeable     | Met | Se prueba con un ejecutor simulado que respeta la cancelación y claves en distintos estados. |

## Definition of Ready (DoR)

| Criterio DoR                       | Estado | Notas |
| ---------------------------------- | ------ | ----- |
| Dependencias listas                | Met | Depende de [US-002](../US-002-crear-consultar-trabajos-descarga/README.md), definida y lista para implementarse primero. |
| Inputs/outputs claros              | Met | Entradas y respuestas de FR-024 y FR-025 en el SRS-001. |
| Repositorios definidos             | Met | App-Contable, existente. |
| Sin decisiones técnicas pendientes | Met | ADR-006 y ADR-007 aceptados. |
| Referencias de UI                  | N/A | Sin interfaz gráfica. |
| Sin aclaraciones pendientes        | Met | Ninguna. |
