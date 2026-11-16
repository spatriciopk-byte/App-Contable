# DG-002: Componentes de la API local

**Tipo:** Componentes (C4)

Responde dónde vive cada pieza de la API local dentro de la arquitectura hexagonal
([ADR-002](../../../adr/ADR-002-arquitectura-hexagonal.md), [ADR-006](../../../adr/ADR-006-api-http-local-fastapi.md))
y en qué dirección se llaman. Cubre la API y su relación con los casos de uso y puertos; no detalla los adaptadores
del SRI ni la persistencia, que pertenecen al motor de descargas.

## Diagrama

```mermaid
C4Component
  Person_Ext(consumidora, "Aplicación consumidora", "App contable o Postman en el mismo equipo")
  Container_Boundary(motor, "Motor sri_descargas (proceso local)") {
    Component(config, "Configuración de arranque", "interfaces (punto de entrada)", "Lee puerto, destino y carpeta de logs de variable de entorno o argumento; crea y comprueba las carpetas; si fallan, el servidor no arranca")
    Component(api, "API HTTP", "FastAPI + uvicorn, interfaces/api", "Rutas /v1/downloads y /health; traduce errores a MD-006; compone las dependencias")
    Component(token, "TokenValidator", "Puerto, application/ports", "Valida el token Bearer; en v1 acepta cualquier token no vacío")
    Component(registro, "Registro de trabajos", "En memoria", "Guarda los trabajos MD-002; garantiza un solo trabajo activo y entrega su avance para el 409 JOB_IN_PROGRESS")
    Component(casos, "Casos de uso de descarga", "application/use_cases", "Ejecutan la descarga o el reintento y actualizan estado, progreso y resumen")
    Component(adaptadores, "Adaptadores", "infrastructure", "sri_portal (Playwright + Edge), sri_web_service (httpx + lxml), persistence (SQLite y archivos)")
  }
  Rel(consumidora, api, "Crea, consulta, cancela y reintenta trabajos", "HTTP JSON en 127.0.0.1, Bearer")
  Rel(config, api, "Arranca con puerto, destino y logs ya validados", "llamada Python")
  Rel(config, adaptadores, "Entrega destino y carpeta de logs", "inyección al arrancar")
  Rel(api, token, "Valida el token", "llamada Python")
  Rel(api, registro, "Crea y consulta trabajos", "llamada Python")
  Rel(registro, casos, "Lanza la ejecución en segundo plano", "llamada Python")
  Rel(casos, adaptadores, "Usa a través de los puertos", "llamada Python")
```

## Notas

- **Configuración de arranque:** `<destino>` y la carpeta de logs no llegan por la API ([MD-001](../models/MD-001-solicitud-descarga.md#carpetas-de-salida-y-de-logs-fuera-de-la-solicitud)); se resuelven una sola vez al arrancar, antes de abrir el puerto, y se inyectan en los adaptadores de persistencia y bitácora. Si no se puede crear o escribir en alguna, el proceso termina sin servir peticiones ([FL-001](../flows/FL-001-ciclo-vida-trabajo.md#arranque-del-servidor)).
- La API valida el cuerpo y fija el rango efectivo (recorte de `date_to` al día actual) antes de pedir turno al registro; los casos de uso reciben el rango efectivo, los tipos y el `download_mode` a través del puerto de ejecución (AC-012 y AC-017 de US-002) y recorren el rango mes a mes y día a día sin pasar del día actual.
- Las dependencias apuntan hacia adentro: `interfaces/api` → `application` → `domain`; los adaptadores implementan los puertos de `application/ports` y la API los inyecta al arrancar (ADR-002).
- El contrato HTTP del componente «API HTTP» está en [API-001](../apis/API-001-trabajos-descarga.md) y [API-002](../apis/API-002-salud-servicio.md); el ciclo que siguen registro y casos de uso, en [FL-001](../flows/FL-001-ciclo-vida-trabajo.md).
- La capa exacta del «Registro de trabajos» (servicio de `application` o detalle de `interfaces/api`) y los nombres de los casos de uso no están decididos: ver Observaciones del [README](../README.md).
