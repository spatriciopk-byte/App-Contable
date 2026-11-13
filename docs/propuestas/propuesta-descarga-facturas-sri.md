# Descarga automática de facturas del SRI (Ecuador): propuesta técnica y de negocio

> Objetivo: que un usuario (persona natural, empresa o contador) ingrese sus credenciales del SRI y un período, y el sistema descargue **todos los comprobantes electrónicos recibidos** (XML + PDF/RIDE) de ese período, listos para contabilidad, declaraciones y gastos personales.

---

## 1. Cómo funciona hoy el SRI (la base de todo)

### 1.1 Lo que hace el usuario a mano
1. Entra a **SRI en Línea** (`srienlinea.sri.gob.ec`) con RUC/cédula y clave.
2. Va a **Facturación Electrónica → Consultas → Comprobantes electrónicos recibidos**.
3. Filtra por **año, mes, día (o "Todos")** y **tipo de comprobante** (factura, nota de crédito, retención, liquidación de compra, etc.).
4. Resuelve un **captcha** (Google reCAPTCHA) y consulta.
5. Descarga uno por uno el XML/PDF, o descarga el **reporte en .txt** con el listado.

### 1.2 El dato clave: la **clave de acceso** (49 dígitos)
Cada comprobante electrónico autorizado tiene una clave de acceso única:

| Posición | Longitud | Contenido |
|---|---|---|
| 1–8 | 8 | Fecha de emisión (ddmmaaaa) |
| 9–10 | 2 | Tipo de comprobante (01 factura, 03 liq. compra, 04 NC, 05 ND, 06 guía, 07 retención) |
| 11–23 | 13 | RUC del emisor |
| 24 | 1 | Ambiente (1 pruebas, 2 producción) |
| 25–30 | 6 | Serie (establecimiento + punto de emisión) |
| 31–39 | 9 | Secuencial |
| 40–47 | 8 | Código numérico |
| 48 | 1 | Tipo de emisión |
| 49 | 1 | Dígito verificador (módulo 11) |

### 1.3 El atajo: el web service público de autorización
El SRI expone un servicio **SOAP público** (el mismo que usan los facturadores) que, dada una clave de acceso, **devuelve el XML autorizado completo**, sin necesidad de login ni captcha:

```
Producción: https://cel.sri.gob.ec/comprobantes-electronicos-ws/AutorizacionComprobantesOffline?wsdl
Pruebas:    https://celcer.sri.gob.ec/comprobantes-electronicos-ws/AutorizacionComprobantesOffline?wsdl
Método:     autorizacionComprobante(claveAccesoComprobante)
```

**Conclusión estratégica:**
> La parte difícil (login + captcha) solo se necesita para **obtener la lista de claves de acceso** del período. La descarga de los XML se hace después, de forma masiva y estable, contra el web service.

```
[Credenciales + período] → (portal SRI, login + captcha) → listado .txt con claves de acceso
                                                              │
                                                              ▼
                                   (Web service SOAP, sin login) → XML autorizado por clave
                                                              │
                                                              ▼
                                       Parseo → Base de datos → RIDE PDF propio → Excel/ZIP/API
```

> ⚠️ Verifica siempre las URLs, campos del .txt y flujos del portal antes de construir: el SRI cambia la interfaz con cierta frecuencia y sin aviso.

---

## 2. Propuestas de solución (de menor a mayor complejidad)

### Propuesta A — Extensión de Chrome (la más rápida y la más segura legalmente) ⭐ Recomendada para el MVP
El usuario inicia sesión **él mismo** en el SRI en su navegador; la extensión, dentro de esa sesión, recorre los meses/tipos, descarga los listados y luego baja los XML por el web service.

- **Ventajas**
  - **No almacenas credenciales** de nadie → mínimo riesgo legal y de seguridad.
  - El captcha lo resuelve el humano (normalmente 1 vez por consulta) → no violas mecanismos anti-bot.
  - Costo de infraestructura casi cero; se puede lanzar en 3–6 semanas.
- **Desventajas**
  - No es 100 % desatendido (el usuario debe estar presente).
  - Depende del DOM del portal (mantenimiento cuando el SRI cambia la página).
- **Stack:** Chrome Extension Manifest V3 + TypeScript, JSZip para empaquetar, opcional backend para guardar historial y cobrar suscripción.

### Propuesta B — SaaS con robot en servidor (headless browser)
El usuario guarda sus credenciales (cifradas) en tu plataforma; un worker con navegador automatizado entra al SRI, consulta y descarga.

- **Ventajas:** experiencia "mágica": programar descargas automáticas cada mes, multi-RUC para contadores.
- **Desventajas / retos reales**
  - **Captcha:** el portal usa reCAPTCHA. Opciones: (1) *human-in-the-loop*: el sistema te notifica y el usuario resuelve el captcha en una ventana remota; (2) servicios de resolución de captcha (2Captcha, CapSolver…) → **zona gris legal y de términos de uso; riesgo de bloqueo de IP**. Recomiendo la opción 1.
  - **Custodia de credenciales de terceros:** la clave del SRI permite mucho más que consultar (declarar, anular, etc.). Implica responsabilidad fuerte bajo la **LOPDP** (Ley Orgánica de Protección de Datos Personales).
  - Bloqueos por IP / rate limiting si muchas cuentas salen de la misma IP.
- **Stack sugerido**
  - Backend: **Python + FastAPI** (o Node + NestJS)
  - Automatización: **Playwright** (más robusto que Selenium)
  - Colas: **Celery/RQ + Redis** (cada descarga es un job)
  - BD: **PostgreSQL** (comprobantes, emisores, ítems)
  - Archivos: S3 / Cloudflare R2 (XML y PDF)
  - Secretos: cifrado AES-256-GCM con llave en KMS (AWS KMS / GCP KMS / Vault)
  - Frontend: Next.js / React

### Propuesta C — Ingesta por correo electrónico (sin credenciales del SRI)
Por ley, el emisor envía el XML y RIDE al correo del receptor. Conectas el correo del cliente (Gmail API / Microsoft Graph con OAuth) y extraes automáticamente los adjuntos XML.

- **Ventajas:** 100 % automático, sin captcha, sin clave del SRI, OAuth es estándar y seguro.
- **Desventajas:** no captura comprobantes que el emisor no envió o que llegaron a otro correo → **úsala como complemento**, y valida cada clave contra el web service del SRI para confirmar que está autorizada.

### Propuesta D — Híbrida (la versión "producto serio")
1. **Correo** (C) para ingesta continua automática.
2. **Extensión** (A) para la conciliación mensual completa contra el SRI ("¿me falta algo?").
3. **Web service** para validar estado y bajar XML.
4. Opcional: **robot en servidor** (B) solo para clientes que lo pidan expresamente con consentimiento firmado.

Esto te da cobertura del ~100 % con el menor riesgo.

---

## 3. Arquitectura de referencia (Propuesta D)

```
┌──────────────┐   ┌───────────────────┐   ┌─────────────────────┐
│ Extensión    │   │ Web app (Next.js)  │   │ Conector correo     │
│ Chrome (SRI) │   │ Dashboard / Pagos  │   │ Gmail/Outlook OAuth │
└──────┬───────┘   └─────────┬─────────┘   └──────────┬──────────┘
       │ claves de acceso    │ REST                    │ XML adjuntos
       ▼                     ▼                         ▼
┌──────────────────────────────────────────────────────────────────┐
│ API (FastAPI)  ── encola jobs ──►  Redis  ──►  Workers (Celery)  │
└──────────────────────────────────────────────────────────────────┘
                                      │
          ┌───────────────────────────┼───────────────────────────┐
          ▼                           ▼                           ▼
  WS SOAP SRI (XML)          Parser XML → PostgreSQL       Generador RIDE PDF
                                      │                     → S3 / R2
                                      ▼
                  Exportes: Excel, ZIP, ATS, gastos personales, API contable
```

### Modelo de datos mínimo
- `contribuyente` (RUC, razón social, plan)
- `comprobante` (clave_acceso PK, tipo, fecha_emision, fecha_autorizacion, ruc_emisor, subtotal_0, subtotal_iva, iva, total, estado, xml_path, pdf_path, origen [sri|correo])
- `comprobante_detalle` (ítems, código, descripción, cantidad, precio, impuestos)
- `emisor` (RUC, razón social, actividad → para clasificar gastos)
- `job_descarga` (período, estado, progreso, errores)

---

## 4. Código de ejemplo (Python)

### 4.1 Validar y parsear una clave de acceso
```python
def digito_verificador(clave48: str) -> int:
    factores = [2, 3, 4, 5, 6, 7]
    total = sum(int(d) * factores[i % 6] for i, d in enumerate(reversed(clave48)))
    dv = 11 - (total % 11)
    return 0 if dv == 11 else 1 if dv == 10 else dv


def parsear_clave(clave: str) -> dict:
    assert len(clave) == 49 and clave.isdigit()
    assert digito_verificador(clave[:48]) == int(clave[48]), "Dígito verificador inválido"
    return {
        "fecha": f"{clave[4:8]}-{clave[2:4]}-{clave[0:2]}",
        "tipo": clave[8:10],
        "ruc_emisor": clave[10:23],
        "ambiente": clave[23],
        "serie": f"{clave[24:27]}-{clave[27:30]}",
        "secuencial": clave[30:39],
    }
```

### 4.2 Descargar el XML autorizado desde el web service
```python
# pip install zeep lxml
from zeep import Client
from zeep.transports import Transport
import requests

WSDL = "https://cel.sri.gob.ec/comprobantes-electronicos-ws/AutorizacionComprobantesOffline?wsdl"
session = requests.Session()
client = Client(WSDL, transport=Transport(session=session, timeout=30))


def descargar_xml(clave: str) -> str | None:
    resp = client.service.autorizacionComprobante(claveAccesoComprobante=clave)
    autorizaciones = resp.autorizaciones.autorizacion if resp.autorizaciones else []
    for a in autorizaciones:
        if a.estado == "AUTORIZADO":
            # a.comprobante contiene el XML del comprobante (como texto)
            return f"""<?xml version="1.0" encoding="UTF-8"?>
<autorizacion>
  <estado>{a.estado}</estado>
  <numeroAutorizacion>{a.numeroAutorizacion}</numeroAutorizacion>
  <fechaAutorizacion>{a.fechaAutorizacion}</fechaAutorizacion>
  <ambiente>{a.ambiente}</ambiente>
  <comprobante><![CDATA[{a.comprobante}]]></comprobante>
</autorizacion>"""
    return None
```
> Aplica *rate limiting* (p. ej. 2–5 req/s), reintentos con backoff y caché por clave: nunca descargues dos veces la misma.

### 4.3 Esqueleto del robot del portal (Playwright) — Propuesta B
```python
# pip install playwright && playwright install chromium
from playwright.sync_api import sync_playwright


def obtener_listado(ruc: str, clave: str, anio: int, mes: int, tipo: str, carpeta: str):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # headful para captcha humano
        page = browser.new_page()
        page.goto("https://srienlinea.sri.gob.ec/sri-en-linea/contribuyente/perfil")
        # 1. Login  (los selectores son ILUSTRATIVOS: inspecciona el portal real)
        page.fill("#usuario", ruc)
        page.fill("#password", clave)
        page.click("#kc-login")
        # 2. Navegar a Comprobantes electrónicos recibidos
        # 3. Seleccionar año/mes/día=Todos/tipo
        # 4. Captcha → esperar a que el usuario lo resuelva (human-in-the-loop)
        # 5. Click en "Descargar reporte" y guardar el .txt
        with page.expect_download() as d:
            page.click("text=Descargar reporte")
        d.value.save_as(f"{carpeta}/{ruc}_{anio}{mes:02d}_{tipo}.txt")
        browser.close()
```

### 4.4 Leer el .txt del listado
El reporte es un archivo delimitado por tabulaciones con columnas como tipo de comprobante, serie, RUC y razón social del emisor, fechas, **clave de acceso**, número de autorización e importe total (los nombres exactos pueden variar). Basta extraer la columna de clave de acceso y encolar `descargar_xml` por cada una.

---

## 5. Valor agregado (lo que hace que paguen)

Descargar XML es solo la puerta de entrada; el negocio está en lo que haces con ellos:

1. **Excel/CSV consolidado** por período con base 0 %, base IVA, IVA, total, emisor.
2. **Clasificación automática de gastos personales** (vivienda, salud, educación, alimentación, vestimenta, turismo) por RUC/actividad del emisor → anexo y proyección de gastos personales para el Impuesto a la Renta. *Muy demandado por personas naturales en relación de dependencia.*
3. **Apoyo a la declaración de IVA** (crédito tributario de compras del mes).
4. **Conciliación**: comprobantes en SRI vs. registrados en la contabilidad / vs. recibidos por correo.
5. **Retenciones recibidas** consolidadas.
6. **Exportación/integración** con sistemas contables (Contífico, Siigo, Odoo, QuickBooks, Excel con plantillas).
7. **RIDE PDF** regenerado desde el XML con plantilla propia.
8. **Alertas**: proveedor con factura anulada, comprobantes faltantes, montos atípicos.
9. **Multi-RUC para contadores**: un panel con todos sus clientes y descargas programadas.

---

## 6. Modelo de negocio

| Segmento | Dolor principal | Plan sugerido (referencial) |
|---|---|---|
| Persona natural (dependencia) | Gastos personales anuales | Pago único anual USD 5–15 |
| RISE / Emprendedor (RIMPE) | Declaraciones mensuales | USD 3–8 / mes |
| PYME | Contabilidad de compras | USD 15–40 / mes |
| **Contador / estudio contable** | Decenas de RUC cada mes | USD 1–3 por RUC/mes, mínimo 10 RUC ⭐ |

- **Mejor canal de entrada:** contadores (un cliente = muchos RUC, alto dolor, recurrente).
- Freemium: descarga gratis 1 mes / 50 comprobantes; pago para Excel, histórico y multi-RUC.
- Pagos locales: Payphone, Kushki, Datafast, transferencia; internacionales: Stripe/Paddle si aplica.

---

## 7. Aspectos legales y de seguridad (no los saltes)

- **LOPDP (Ecuador, 2021):** las facturas contienen datos personales (cédulas, nombres, consumos de salud). Necesitas política de privacidad, consentimiento explícito, finalidad limitada, derecho de eliminación y, según volumen, delegado de protección de datos.
- **Credenciales del SRI:** si las guardas, cifra con KMS, nunca las registres en logs, permite revocación, y obtén **autorización/mandato escrito** del contribuyente. Lo ideal es **no guardarlas** (Propuesta A o C).
- **Términos de uso del SRI:** automatizar el portal no es una API oficial. Evita resolver captchas con servicios de terceros, respeta tiempos entre consultas y no generes carga excesiva. Considera consultar con un abogado tributario/tecnológico antes de escalar.
- **Seguridad:** 2FA en tu plataforma, cifrado en reposo (S3 SSE / R2), acceso por roles, auditoría de quién descargó qué.
- **Firma de responsabilidad:** deja claro en términos y condiciones que el usuario es responsable de sus declaraciones; tú facilitas datos.

---

## 8. Roadmap sugerido

| Fase | Duración | Entregable |
|---|---|---|
| 0. Validación | 1–2 sem | Entrevistar 10–15 contadores; prototipo manual con script Python (txt → WS → Excel) |
| 1. MVP | 3–6 sem | Extensión Chrome + descarga XML vía WS + Excel + ZIP |
| 2. Producto | 6–10 sem | Web app con cuentas, historial en PostgreSQL, RIDE PDF, pagos, multi-RUC |
| 3. Automatización | 4–8 sem | Conector Gmail/Outlook, conciliación SRI vs. correo, alertas |
| 4. Valor contable | continuo | Gastos personales, apoyo IVA, integraciones contables, API pública |

### Costos estimados de infraestructura (MVP)
- Servidor (Railway / Render / VPS Hetzner): USD 10–30/mes
- PostgreSQL gestionado: USD 0–25/mes
- Almacenamiento R2/S3: < USD 5/mes al inicio
- Dominio + correo: ~USD 20/año

---

## 9. Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| El SRI cambia el portal | Selectores centralizados, tests diarios de humo, depender del portal solo para el listado |
| Captcha más agresivo | Human-in-the-loop; ingesta por correo como respaldo |
| Bloqueo de IP (servidor) | Extensión en el navegador del usuario (IP del usuario); rate limiting |
| Web service caído o lento | Colas con reintentos y backoff; reprocesamiento automático |
| Fuga de datos | Cifrado, no guardar claves, mínimos privilegios, auditoría |
| Competencia local | Diferenciarse en valor agregado (gastos personales, multi-RUC, conciliación), no solo en "descargar" |

---

## 10. Recomendación final

1. **Empieza con un script Python** que tome el `.txt` descargado manualmente y baje todos los XML por el web service → Excel. Valídalo con contadores reales en 1–2 semanas.
2. **Lanza la extensión de Chrome** (Propuesta A) como MVP comercial: rápida, barata y sin custodiar claves.
3. **Crece hacia la plataforma híbrida** (Propuesta D) con correo + conciliación + valor contable, enfocado en **contadores multi-RUC**.
4. Deja el robot con credenciales en servidor (Propuesta B) solo como opción premium, con consentimiento firmado y asesoría legal.

---

### Próximos pasos posibles en este repo
- [ ] Script `descargar_xml.py` (txt → WS → carpeta XML + Excel)
- [ ] Parser de XML de factura v1.0.0 / v1.1.0 / v2.1.0 a modelo de datos
- [ ] Prototipo de extensión Chrome (Manifest V3)
- [ ] Generador de RIDE PDF
