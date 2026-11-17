---
type: story-validation
story: ./README.md
updated: 2026-11-17
story_points: 8
---
# Validación — US-008: Ejecutor real de descargas: conciliación, reanudación y modos

## Complejidad sugerida

- **Story points:** 8
- **Justificación:** orquesta tres capacidades, cuatro modos de descarga y reanudación; muchos escenarios de estado.

## INVEST

| Letra | Criterio      | Resultado | Notas |
| ----- | ------------- | --------- | ----- |
| **I** | Independiente | Partial | Depende de tres historias; es inevitable por ser la que las integra. |
| **N** | Negociable | Met | Los modos y mensajes están fijados, el orden interno es negociable. |
| **V** | Valiosa | Met | Entrega la descarga real de punta a punta. |
| **E** | Estimable | Met | Reglas de estado definidas en el SRS-001. |
| **S** | Pequeña | Partial | Es grande; podría separarse reanudación y modos si crece. |
| **T** | Testeable | Met | Se prueba con dobles de sesión, listado y descargador. |

## Definition of Ready (DoR)

| Criterio DoR | Estado | Notas |
| ------------ | ------ | ----- |
| Dependencias listas | Partial | US-005 y US-006 siguen en `Draft`. |
| Inputs/outputs claros | Met | Entradas, estados y resultados definidos. |
| Repositorios definidos | Met | App-Contable, existente. |
| Sin decisiones técnicas pendientes | Met | ADR-002, ADR-006 y ADR-007 aceptados. |
| Referencias de UI | N/A | Sin interfaz propia. |
| Sin aclaraciones pendientes | Partial | Depende de lo que cierre LAB-002 en US-005 y US-006. |
