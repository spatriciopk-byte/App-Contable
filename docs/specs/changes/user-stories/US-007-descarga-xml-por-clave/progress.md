---
type: progress
work: US-007
status: Done
kind: user-story
created: "2026-11-18 09:00"
updated: "2026-11-18 12:40"
---
# Progreso

## US-007-descarga-xml-por-clave: Descarga y guardado del XML autorizado por clave de acceso

## Unidades

### TK-001: Cliente SOAP del web service de autorización

<!-- unit:id=TK-001 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-18 09:00
**Finalizado:** 2026-11-18 09:50
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/domain/authorization_response.py
+ src/sri_descargas/domain/authorization_errors.py
+ src/sri_descargas/application/ports/authorization_service.py
+ src/sri_descargas/infrastructure/sri_web_service/soap_authorization_client.py
+ tests/unit/test_soap_authorization_client.py
+ tests/unit/soap_fixtures.py
+ tests/integration/fixtures/soap/autorizado_factura_1.1.0.xml
+ tests/integration/fixtures/soap/autorizado_factura_2.1.0.xml
+ tests/integration/fixtures/soap/no_autorizado.xml
+ tests/integration/fixtures/soap/rechazada_fecha_fuera_de_rango.xml
+ tests/integration/fixtures/soap/sin_resultados.xml
+ tests/integration/fixtures/soap/fallo_soap.xml
+ tests/integration/fixtures/soap/claves.json
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.
- Las respuestas SOAP de `fixtures/soap/` son **sintéticas**: reproducen la estructura observada en LAB-001 con datos ficticios (emisor `9999999999001`, claves generadas); no se copió nada de `claves_prueba.txt` ni de `salida/` de los laboratorios. No se ha consultado al SRI real.
- `security/CR-006` (warning) suma ahora `soap_authorization_client.py` por la URL del servicio (`cel.sri.gob.ec`), igual que `portal_selectors.py`; queda pendiente la decisión sobre mover las URLs a los entornos.

**Decisiones adicionales:**
- La URL del servicio es el parámetro `service_url` de `create_authorization_client`, con la constante `DEFAULT_SERVICE_URL` como único valor por defecto (opción elegida con el usuario).
- `AuthorizationResponse.status` es `None` cuando el SRI no devuelve ninguna autorización (`numeroComprobantes = 0`); la clasificación de TK-002 decide qué estado le corresponde.
- Los fallos se separan en `TransientAuthorizationError` (timeout, error de red, 3xx, 5xx, 429 y cuerpo ilegible o sin la estructura esperada) y `AuthorizationServiceError` (otros 4xx y `Fault` de SOAP); TK-003 solo reintenta los primeros. Un dominio fuera de la lista blanca lanza `OutboundUrlBlockedError` y no se reintenta.
- Si el SRI devuelve varias autorizaciones se toma la `AUTORIZADO`; si no, la primera. La respuesta se lee con un parser que no resuelve entidades externas ni accede a la red.
- Ambiente, fecha y número de autorización se conservan como texto, tal como los informa el SRI.

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.

### TK-002: Clasificación de la respuesta en estados de clave, sin ramas por tipo

<!-- unit:id=TK-002 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-18 10:00
**Finalizado:** 2026-11-18 10:25
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/domain/voucher_classification.py
+ src/sri_descargas/domain/enums/missing_reason_enum.py
+ tests/unit/test_voucher_classification.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.

**Decisiones adicionales:**
- Las reglas son la tabla `CLASSIFICATION_RULES` (la primera que aplica decide): mensaje 80 con `RECHAZADA` → `FALTANTE`/`FUERA_DE_RANGO`; sin autorización → `FALTANTE`/`NO_ENCONTRADO`; estado distinto de `AUTORIZADO` → `NO_AUTORIZADO`; `AUTORIZADO` sin comprobante → `FALTANTE`/`XML_INVALIDO`; el resto, descargado. Se añadieron las reglas de `NO_ENCONTRADO` y `XML_INVALIDO` (motivos del SRS-001) que el plan no listaba.
- El motivo de `NO_AUTORIZADO` es el estado literal que informa el SRI (`NO AUTORIZADO`, `RECHAZADA`, `ANULADO`...), porque `AC-003` pide conservar «el estado del SRI».
- Si el SRI devuelve varios mensajes se conserva el primero (el mensaje 80, en su caso); `NotDownloadedKey` admite un solo `SriMessage`.
- La validez del XML del comprobante (bien formado) la comprueba el almacén (TK-004, con lxml); el dominio solo exige que el comprobante no venga vacío, porque no importa librerías de terceros.
- Nuevo enum `MissingReason` (`NO_ENCONTRADO`, `RED_AGOTADA`, `FUERA_DE_RANGO`, `XML_INVALIDO`); `RED_AGOTADA` lo usa TK-003/TK-005 al agotar los reintentos.

### TK-003: Reintentos con espera creciente y concurrencia limitada

<!-- unit:id=TK-003 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-18 10:40
**Finalizado:** 2026-11-18 11:10
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/infrastructure/http/retry_policy.py
~ src/sri_descargas/domain/authorization_errors.py
~ src/sri_descargas/domain/authorization_response.py
~ src/sri_descargas/application/ports/authorization_service.py
+ tests/unit/test_retry_policy.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.

**Decisiones adicionales:**
- «Máximo 6 intentos» (TK) frente a «reintentar como máximo 6 veces con esperas de 1 a 32 s» (AC-006): se implementaron **6 reintentos tras el primer intento** (7 intentos en total), con esperas de 1, 2, 4, 8, 16 y 32 s, que son justo seis esperas. Los reintentos son configurables (`max_retries`).
- `RetryingAuthorizationService` decora el `AuthorizationService`, aplica el límite de cupos en **cada** intento y expone `authorize_counted` (nuevo puerto `CountedAuthorizationService` y `CountedAuthorization` en el dominio) para que TK-005 registre los intentos de cada clave.
- Al agotarse los reintentos lanza `RetriesExhaustedError` (intentos y motivo); la clave pasará a `FALTANTE`/`RED_AGOTADA` en TK-005. Los errores definitivos y el bloqueo de la lista blanca no se reintentan.
- El límite de simultáneas es `ConcurrencyLimiter` (semáforo, 5 por defecto según LAB-001); queda por conectarlo al ejecutor real (US-008), que lanzará las consultas en paralelo. Las esperas entre reintentos no escuchan aún la señal de cancelación.

### TK-004: Guardado del XML por mes de emisión y reutilización de XML existentes

<!-- unit:id=TK-004 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-18 11:20
**Finalizado:** 2026-11-18 11:55
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/application/ports/voucher_xml_store.py
+ src/sri_descargas/infrastructure/filesystem/xml_voucher_store.py
+ src/sri_descargas/domain/enums/existing_xml_state_enum.py
~ src/sri_descargas/domain/authorization_errors.py
+ tests/unit/test_xml_voucher_store.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.
- IT-01 (mes de emisión desde los dígitos 1–8) ya estaba hecho en `domain/access_key.py` por US-006 TK-002; aquí solo se reutiliza `issue_month`, sin tocar `test_access_key.py`.

**Decisiones adicionales:**
- El XML guardado es la `<autorizacion>` del SRI (estado, número, fecha, ambiente) con el comprobante en un bloque CDATA, no el comprobante suelto (AC-002).
- `existing_state` devuelve `ABSENT` / `VALID` / `INVALID` (nuevo enum `ExistingXmlState`). Es válido solo si es una `autorizacion` con estado `AUTORIZADO` cuyo comprobante es XML bien formado y trae la misma `claveAcceso`; si no, hay que descargarlo de nuevo (AC-005). Un error de lectura del disco cuenta como `INVALID`.
- Un comprobante ausente o mal formado lanza `InvalidVoucherXmlError` (nuevo, en `authorization_errors.py`) antes de escribir nada; TK-005 lo convierte en `FALTANTE`/`XML_INVALIDO`.
- Los errores de disco se convierten en `JobFailedError(STORAGE_ERROR)` con un mensaje fijo que no incluye la ruta ni la identificación. La escritura es un archivo temporal en la misma carpeta y `os.replace`; ante un fallo se borra el temporal.
- Los XML se leen con un parser que no resuelve entidades externas ni accede a la red.

### TK-005: Caso de uso DownloadVoucherXml y prueba de integración

<!-- unit:id=TK-005 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-18 12:05
**Finalizado:** 2026-11-18 12:40
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/application/use_cases/download_voucher_xml.py
+ tests/unit/test_download_voucher_xml.py
+ tests/integration/test_descarga_xml_sri.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.
- **Sin verificar con el web service real** (manual, con LAB-001): las respuestas de `fixtures/soap/` son sintéticas. Sigue pendiente la pregunta de LAB-001 sobre comprobantes antiguos.
- Nada de esto se conecta todavía a `create_app` ni al ejecutor real: lo orquesta US-008 (TK-003).

**Decisiones adicionales:**
- `execute(identification, access_key)` devuelve un `KeyResult` (descargada, reutilizada, intentos y la `NotDownloadedKey` si no se descargó). El registro en `KeyStateRepository` no se hace por clave porque `record` reemplaza todo el conjunto del trabajo: lo hace `execute_all(job_id, identificación, claves, cancel)`, que procesa varias claves a la vez (5 por defecto) y registra al final las no descargadas, también cuando hay un error grave.
- Un `AuthorizationServiceError` (fallo definitivo del web service) detiene el trabajo con `SRI_UNAVAILABLE`; un `STORAGE_ERROR` también se propaga, sin ocultarlo. `RetriesExhaustedError` deja la clave `FALTANTE`/`RED_AGOTADA` con los intentos hechos, y un comprobante mal formado `FALTANTE`/`XML_INVALIDO`.
- Una clave con XML existente válido devuelve `reused=True` y `attempts=0`, sin consultar (AC-005); uno corrupto se descarga de nuevo.
- La concurrencia queda en dos niveles: `execute_all` limita cuántas claves se procesan a la vez y `ConcurrencyLimiter` (TK-003) cuántas consultas al SRI están en curso.

