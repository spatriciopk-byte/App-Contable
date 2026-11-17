---
type: story-validation
story: ./README.md
updated: 2026-11-17
story_points: 5
---
# Validación — US-007: Descarga y guardado del XML autorizado por clave de acceso

## Complejidad sugerida

- **Story points:** 5
- **Justificación:** cliente SOAP con reintentos, clasificación de respuestas y guardado en disco; validado en LAB-001; riesgo medio.

## INVEST

| Letra | Criterio      | Resultado | Notas |
| ----- | ------------- | --------- | ----- |
| **I** | Independiente | Met | Solo requiere el estado de claves ya implementado. |
| **N** | Negociable | Met | Los tiempos de espera son ajustables. |
| **V** | Valiosa | Met | Entrega los XML, núcleo del producto. |
| **E** | Estimable | Met | Comportamiento y mensajes conocidos por LAB-001. |
| **S** | Pequeña | Met | Un descargador y su clasificación. |
| **T** | Testeable | Met | Se prueba con respuestas grabadas. |

## Definition of Ready (DoR)

| Criterio DoR | Estado | Notas |
| ------------ | ------ | ----- |
| Dependencias listas | Met | US-003 implementada. |
| Inputs/outputs claros | Met | Entradas, rutas y estados definidos en el SRS-001. |
| Repositorios definidos | Met | App-Contable, existente. |
| Sin decisiones técnicas pendientes | Met | ADR-004 y ADR-011 aceptados. |
| Referencias de UI | N/A | Sin interfaz. |
| Sin aclaraciones pendientes | Met | Ninguna. |
