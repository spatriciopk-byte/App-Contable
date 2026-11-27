---
type: story-validation
story: ./README.md
updated: 2026-11-27
story_points: 5
---
# Validación — US-015: Descarga de XML desde un listado del SRI subido

## Complejidad sugerida

- **Story points:** 5 (mismo valor que `story_points` del frontmatter)
- **Justificación:** extraer un caso de uso compartido del ejecutor real sin cambiar su comportamiento (riesgo de regresión), más un endpoint multipart con validaciones y su documentación; la lectura del listado y la descarga ya existen.

## INVEST

| Letra | Criterio      | Resultado | Notas |
| ----- | ------------- | --------- | ----- |
| **I** | Independiente | Partial   | Depende de US-006, US-007 y US-008, ya integradas; el refactor toca el ejecutor de US-008. |
| **N** | Negociable    | Met       | El límite de tamaño y los códigos de error concretos se pueden ajustar. |
| **V** | Valiosa       | Met       | Permite descargar con el listado ya obtenido cuando el portal falla. |
| **E** | Estimable     | Met       | Las piezas reutilizadas y el alcance están acotados. |
| **S** | Pequeña       | Met       | Un caso de uso, un endpoint y su documentación. |
| **T** | Testeable     | Met       | Cada AC se verifica con pruebas unitarias o de integración con listados ficticios. |

## Definition of Ready (DoR)

| Criterio DoR                       | Estado | Notas |
| ---------------------------------- | ------ | ----- |
| Dependencias listas                | Met    | US-006, US-007 y US-008 integradas. |
| Inputs/outputs claros              | Met    | Entrada multipart con el listado del SRI; salida `202` con `job_id` y errores `422`, `409`, `413`. |
| Repositorios definidos             | Met    | App-Contable. |
| Sin decisiones técnicas pendientes | Met    | Servicio compartido en proceso y origen del cliente decididos con el usuario. |
| Referencias de UI                  | N/A    | No tiene interfaz. |
| Sin aclaraciones pendientes        | Met    | Ninguna. |
