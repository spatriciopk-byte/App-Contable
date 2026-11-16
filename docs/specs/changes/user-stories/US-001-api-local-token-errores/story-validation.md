---
type: story-validation
story: ./README.md
updated: 2026-11-16
story_points: 3
---
# Validación — US-001: Servidor de API local con token Bearer y errores uniformes

## Complejidad sugerida

- **Story points:** 3
- **Justificación:** servidor HTTP mínimo con un puerto de validación, un manejador de errores central y un endpoint de salud; alcance acotado y sin integración externa, con riesgo bajo.

## INVEST

| Letra | Criterio      | Resultado | Notas |
| ----- | ------------- | --------- | ----- |
| **I** | Independiente | Met | No depende de otra historia; es la base de US-002 y US-003. |
| **N** | Negociable    | Met | El mecanismo de registro del validador y el puerto se pueden ajustar sin cambiar los criterios. |
| **V** | Valiosa       | Met | Habilita invocar el motor desde otra aplicación o Postman de forma segura. |
| **E** | Estimable     | Met | Decisión tecnológica tomada en ADR-006. |
| **S** | Pequeña       | Met | Un servidor, un puerto y un manejador de errores. |
| **T** | Testeable     | Met | Cada criterio se prueba con el cliente HTTP de pruebas y un `TokenValidator` simulado. |

## Definition of Ready (DoR)

| Criterio DoR                       | Estado | Notas |
| ---------------------------------- | ------ | ----- |
| Dependencias listas                | Met | Sin dependencias de otras historias; ADR-006 y ADR-007 aceptados. |
| Inputs/outputs claros              | Met | Cabecera Bearer de entrada y formato de error de salida definidos en el SRS-001 (sección 8.1). |
| Repositorios definidos             | Met | App-Contable, existente. |
| Sin decisiones técnicas pendientes | Met | FastAPI y uvicorn decididos en ADR-006. |
| Referencias de UI                  | N/A | Sin interfaz gráfica. |
| Sin aclaraciones pendientes        | Met | Ninguna. |
