# Arquitectura de la solución: descarga SRI + app de escritorio + licencias

> Complementa [propuesta-descarga-facturas-sri.md](propuesta-descarga-facturas-sri.md).
> Requisitos acordados:
> - Lo importante es **obtener la información del SRI**, de forma **rápida y sin fallas**.
> - La data debe llegar a una **app de escritorio**, que después hará más flujos (contabilidad, reportes, etc.).
> - Se cobra **pago único o mensual**, administrado desde **otra app (panel admin)**.
> - **Una sola clave de licencia** que yo distribuyo y que sirve para todo (app de escritorio y extensión).
> - **No tener que estar actualizando** la extensión ni la app cuando el SRI cambie.
> - **Cero herramientas pagadas** (solo software libre y planes gratuitos).

---

## 1. Decisión principal

### ✅ El robot (Playwright) va **dentro de la app de escritorio**. La extensión es opcional.

Razones:

| Tema | Extensión de Chrome | Playwright dentro de la app de escritorio |
|---|---|---|
| Actualizaciones | Cada cambio de código pasa por revisión de Chrome Web Store (días) | La app se autoactualiza (GitHub Releases, gratis) |
| Captcha | Lo resuelve el usuario | Igual: se abre una ventana real de Edge/Chrome y el usuario lo resuelve si aparece |
| Licencia | Tendría que validar por su cuenta | La valida la app; un solo lugar |
| Entrega de datos a la app | Necesita un puente (localhost) | Ya está dentro: escribe directo en la base local |
| Instalación | App + extensión (2 pasos) | Solo la app |
| Costo | Cuenta de desarrollador de Chrome: USD 5 una vez | USD 0 |

**Truco clave:** Playwright puede controlar el **Microsoft Edge que ya viene instalado en Windows** (`channel: "msedge"`). No hay que distribuir Chromium (~150 MB), y como es un navegador real con perfil propio, el captcha suele pasar sin problemas.

Si más adelante quieres la extensión igual, se conecta a la app de escritorio por `http://127.0.0.1:<puerto>`. **No necesita licencia propia**: la app es la que tiene la licencia, así que se usa **una sola clave** (ver §6).

---

## 2. Vista general

```
                    ┌────────────────────────────────────────────┐
                    │  NUBE (gratis): Cloudflare Workers + D1    │
                    │                                            │
   Tú (admin) ────► │  Panel Admin  ─►  API de Licencias         │
                    │  - clientes        - /activate             │
                    │  - planes          - /refresh              │
                    │  - claves          - /recipes  (recetas)   │
                    │  - pagos manuales  - /deactivate           │
                    └──────────────────────┬─────────────────────┘
                                           │ HTTPS (token firmado Ed25519)
                                           ▼
┌───────────────────────────────────────────────────────────────────────┐
│ APP DE ESCRITORIO (Electron + TypeScript) – PC del cliente            │
│                                                                       │
│  ┌─────────────┐   ┌──────────────────────────┐   ┌────────────────┐  │
│  │ Licencia    │   │ MOTOR SRI                │   │ Otros módulos  │  │
│  │ (token,     │──►│ 1. Portal (Playwright +  │   │ (contabilidad, │  │
│  │ huella PC)  │   │    Edge) → claves de     │   │ reportes, IVA, │  │
│  └─────────────┘   │    acceso                │   │ gastos...)     │  │
│                    │ 2. WS SOAP SRI → XML     │   └───────▲────────┘  │
│                    │ 3. Parser → SQLite       │───────────┘           │
│                    └──────────────────────────┘   lee SQLite / XML    │
│                                 ▲                                     │
│        (opcional) Extensión ────┘ http://127.0.0.1:47321              │
└───────────────────────────────────────────────────────────────────────┘
```

---

## 3. Stack 100 % gratuito

| Pieza | Tecnología | Costo |
|---|---|---|
| App de escritorio | **Electron + TypeScript + React** | Gratis |
| Automatización del portal | **playwright-core** + Edge del sistema | Gratis |
| Web service SRI | `fetch` nativo con sobre SOAP (sin librerías) | Gratis |
| Base de datos local | **SQLite** (`better-sqlite3`) | Gratis |
| Parseo XML | `fast-xml-parser` | Gratis |
| Instalador + autoupdate | `electron-builder` + `electron-updater` + **GitHub Releases** | Gratis |
| Servidor de licencias | **Cloudflare Workers** (100 000 peticiones/día gratis) | Gratis |
| BD del servidor | **Cloudflare D1** (SQLite, 5 GB gratis) | Gratis |
| Panel admin | **Cloudflare Pages** + login protegido con **Cloudflare Access** (gratis hasta 50 usuarios) | Gratis |
| Firma de licencias | Ed25519 (incluido en Node `crypto` y en Workers WebCrypto) | Gratis |
| Cobros | Transferencia/depósito y tú activas la clave en el panel | Gratis (más adelante: Payphone/PayPal, que cobran comisión) |

> Por qué Electron y no Python: Playwright es nativo de Node, una sola base de código TypeScript sirve para la app, el servidor (Workers) y la extensión, y el autoupdate es estándar.
> Alternativa válida: Python + PySide6 + Playwright + PyInstaller (el autoupdate es más artesanal).

---

## 4. Motor SRI: rápido y sin fallas

### 4.1 Flujo

```
[Usuario elige RUC + período]
   │
   ▼
1. Abrir Edge (perfil persistente por RUC) → login
   - Si la sesión sigue activa, no se vuelve a pedir la clave
   - Si sale captcha → la ventana queda visible y el usuario lo resuelve
   │
   ▼
2. Por cada mes × tipo de comprobante: consultar → descargar el reporte .txt
   │                                   (guardar en /raw, nunca se borra)
   ▼
3. Extraer las claves de acceso → tabla `cola_descarga` (estado = PENDIENTE)
   │
   ▼
4. Web service SOAP: 4–6 en paralelo, reintentos con espera creciente
   │   → XML a /xml/{RUC}/{AAAA-MM}/{clave}.xml → estado = DESCARGADO
   ▼
5. Parsear XML → tablas `comprobante`, `detalle`, `impuesto` → estado = PROCESADO
   │
   ▼
6. CONCILIACIÓN: (# claves del .txt) == (# XML procesados)?
   → Reporte: OK / faltantes / errores, con botón "Reintentar faltantes"
```

### 4.2 Reglas para que "no falle"

1. **Separar el paso frágil del paso estable.** El portal (frágil) solo entrega la lista; los XML (estables) salen del web service.
2. **Todo es idempotente.** La clave de acceso es la llave primaria; si se repite, no se duplica nada. Se puede relanzar el proceso las veces que haga falta.
3. **Puntos de control.** El estado de cada clave queda en SQLite. Si se va la luz o internet, se **continúa donde quedó**.
4. **Reintentos con espera creciente** (1 s, 2 s, 4 s, 8 s… máximo 6) solo para errores de red o 5xx. "NO AUTORIZADO" no se reintenta: se registra.
5. **Concurrencia limitada** (4–6) en el web service: rápido, pero sin provocar bloqueos.
6. **Validación final obligatoria:** el usuario siempre ve cuántos comprobantes había y cuántos se descargaron.
7. **Recetas remotas** (ver §5): si el SRI cambia la página, se arregla sin reinstalar.
8. **Pruebas de humo diarias:** un trabajo tuyo (en tu PC o en GitHub Actions gratis) corre la receta con tu propio RUC y te avisa si se rompió **antes** que los clientes.
9. **Bitácora + capturas** en cada error del portal (`page.screenshot`), para diagnosticar rápido.

### 4.3 Descarga XML por SOAP (sin librerías)

```ts
const WS = "https://cel.sri.gob.ec/comprobantes-electronicos-ws/AutorizacionComprobantesOffline";

export async function descargarXml(clave: string): Promise<string | null> {
  const body = `<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
      xmlns:ec="http://ec.gob.sri.ws.autorizacion">
    <soapenv:Header/>
    <soapenv:Body>
      <ec:autorizacionComprobante>
        <claveAccesoComprobante>${clave}</claveAccesoComprobante>
      </ec:autorizacionComprobante>
    </soapenv:Body>
  </soapenv:Envelope>`;

  const res = await fetch(WS, {
    method: "POST",
    headers: { "Content-Type": "text/xml; charset=utf-8" },
    body,
    signal: AbortSignal.timeout(30_000),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);        // → se reintenta
  const xml = await res.text();
  if (!xml.includes("<estado>AUTORIZADO</estado>")) return null; // → se registra, no se reintenta
  return xml; // guardar tal cual: contiene <comprobante><![CDATA[...]]></comprobante>
}
```

### 4.4 Cola con concurrencia y reintentos

```ts
import pLimit from "p-limit";

const limit = pLimit(5);

async function conReintentos<T>(fn: () => Promise<T>, max = 6): Promise<T> {
  for (let i = 0; ; i++) {
    try { return await fn(); }
    catch (e) {
      if (i >= max) throw e;
      await new Promise(r => setTimeout(r, 1000 * 2 ** i));
    }
  }
}

export async function procesarPendientes(db: DB) {
  const pendientes = db.prepare("SELECT clave FROM cola_descarga WHERE estado='PENDIENTE'").all();
  await Promise.all(pendientes.map(({ clave }) => limit(async () => {
    try {
      const xml = await conReintentos(() => descargarXml(clave));
      if (xml) { guardarXml(clave, xml); marcar(db, clave, "DESCARGADO"); }
      else marcar(db, clave, "NO_AUTORIZADO");
    } catch (e) { marcar(db, clave, "ERROR", String(e)); }
  })));
}
```

---

## 5. "No tener que estar actualizando": recetas remotas

Lo que más cambia en el SRI son las **URLs, los selectores y el orden de los pasos**. Eso **no se programa dentro de la app**: se descarga como **datos JSON firmados** desde tu servidor.

```json
{
  "version": "2026.11.13-1",
  "minAppVersion": "1.0.0",
  "login": {
    "url": "https://srienlinea.sri.gob.ec/...",
    "usuario": "#usuario",
    "clave": "#password",
    "enviar": "#kc-login",
    "exito": "text=Cerrar sesión"
  },
  "recibidos": {
    "url": "https://srienlinea.sri.gob.ec/...comprobantes-recibidos",
    "anio": "#frmPrincipal\\:ano",
    "mes": "#frmPrincipal\\:mes",
    "dia": "#frmPrincipal\\:dia",
    "tipo": "#frmPrincipal\\:cmbTipoComprobante",
    "consultar": "#btnRecaptcha",
    "descargarReporte": "#frmPrincipal\\:lnkTxtlistado",
    "sinDatos": "text=No existen datos"
  },
  "txt": { "separador": "\t", "columnaClave": "CLAVE_ACCESO" }
}
```
> Los selectores son **ilustrativos**: hay que sacarlos del portal real.

- La app pide `/recipes` con su token de licencia → verifica la **firma Ed25519** → la guarda en caché.
- Si el SRI cambia algo, **editas el JSON en el panel admin** y en minutos todos los clientes funcionan, sin reinstalar nada.
- Bonus antipiratería: **solo las licencias válidas reciben recetas nuevas**. Una copia crackeada deja de funcionar en cuanto el SRI cambia algo.
- Si en algún momento hace falta cambiar código de verdad, `electron-updater` instala la versión nueva en segundo plano (desde GitHub Releases).

> Las extensiones MV3 de Chrome no pueden descargar *código* remoto, pero sí *datos* (JSON). Así que esta misma estrategia también sirve si usas la extensión.

---

## 6. Licencias: una sola clave para todo

### 6.1 Conceptos

- **Clave de licencia** (la que tú entregas): `SRI-7KQ4-M2XP-9HTD-W3LA`
- **Plan:** `MENSUAL` (vence cada mes y tú lo renuevas al recibir el pago), `ANUAL` o `VITALICIO` (pago único).
- **Límites del plan:** número de equipos y número de RUC (por ejemplo, un plan para contadores con 20 RUC).
- **Token de activación:** JSON firmado por tu servidor con Ed25519. La app lo verifica **sin internet**, usando la llave pública que lleva incluida.

### 6.2 Flujo

```
Cliente paga (transferencia) ─► Tú en el Panel Admin: "crear/renovar licencia"
                                        │
                                        ▼
                         Envías la clave al cliente (WhatsApp/correo)
                                        │
App escritorio: "Ingresar clave" ──► POST /activate {clave, huellaEquipo}
                                        │  servidor valida plan, vencimiento y nº de equipos
                                        ▼
                         ◄── token firmado {plan, rucsMax, expira, huella, emitido}
                                        │
App: guarda el token; cada 24 h ──► POST /refresh  (renueva o revoca)
     Sin internet: sigue funcionando hasta 7 días (período de gracia)
```

- **Extensión (si la usas):** no pide clave. Le pregunta a la app de escritorio (`127.0.0.1`) si hay una licencia activa. **Una sola clave en total.**
- **Cambio de PC:** el cliente pulsa "Desactivar" (o tú lo haces desde el panel) y libera el cupo.

### 6.3 Verificar el token en la app

```ts
import { verify, createPublicKey } from "node:crypto";

const PUBLIC_KEY = createPublicKey(`-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEA...tu-llave-publica...
-----END PUBLIC KEY-----`);

export function validarToken(token: string, huellaLocal: string) {
  const [payloadB64, firmaB64] = token.split(".");
  const ok = verify(null, Buffer.from(payloadB64), PUBLIC_KEY, Buffer.from(firmaB64, "base64url"));
  if (!ok) return { valida: false, motivo: "firma" };
  const p = JSON.parse(Buffer.from(payloadB64, "base64url").toString());
  if (p.huella !== huellaLocal) return { valida: false, motivo: "equipo" };
  if (p.expira && Date.now() > p.expira) return { valida: false, motivo: "vencida" };
  return { valida: true, plan: p.plan, rucsMax: p.rucsMax, expira: p.expira };
}
```

### 6.4 Endpoint de activación (Cloudflare Worker)

```ts
export default {
  async fetch(req: Request, env: Env) {
    const url = new URL(req.url);
    if (req.method === "POST" && url.pathname === "/activate") {
      const { clave, huella } = await req.json<any>();
      const lic = await env.DB.prepare("SELECT * FROM licencias WHERE clave=? AND estado='ACTIVA'")
        .bind(clave).first<any>();
      if (!lic) return Response.json({ error: "Licencia inválida" }, { status: 403 });
      if (lic.expira && Date.now() > lic.expira) return Response.json({ error: "Vencida" }, { status: 402 });

      const { n } = await env.DB.prepare("SELECT COUNT(*) n FROM activaciones WHERE licencia_id=?")
        .bind(lic.id).first<any>();
      const existe = await env.DB.prepare("SELECT 1 FROM activaciones WHERE licencia_id=? AND huella=?")
        .bind(lic.id, huella).first();
      if (!existe && n >= lic.equipos_max) return Response.json({ error: "Límite de equipos" }, { status: 409 });
      if (!existe) await env.DB.prepare("INSERT INTO activaciones(licencia_id,huella,fecha) VALUES(?,?,?)")
        .bind(lic.id, huella, Date.now()).run();

      const token = await firmar(env.PRIVATE_KEY, {
        plan: lic.plan, rucsMax: lic.rucs_max, expira: lic.expira, huella, emitido: Date.now(),
      });
      return Response.json({ token });
    }
    return new Response("Not found", { status: 404 });
  },
};
```

### 6.5 Tablas del servidor (D1)

```sql
CREATE TABLE clientes   (id INTEGER PRIMARY KEY, nombre TEXT, contacto TEXT, creado INTEGER);
CREATE TABLE licencias  (id INTEGER PRIMARY KEY, cliente_id INTEGER, clave TEXT UNIQUE,
                         plan TEXT, rucs_max INTEGER, equipos_max INTEGER,
                         expira INTEGER NULL, estado TEXT);      -- ACTIVA | SUSPENDIDA | REVOCADA
CREATE TABLE activaciones (id INTEGER PRIMARY KEY, licencia_id INTEGER, huella TEXT, fecha INTEGER,
                           ultimo_refresh INTEGER, UNIQUE(licencia_id, huella));
CREATE TABLE pagos      (id INTEGER PRIMARY KEY, licencia_id INTEGER, monto REAL, metodo TEXT,
                         referencia TEXT, fecha INTEGER, periodo_hasta INTEGER);
CREATE TABLE recetas    (version TEXT PRIMARY KEY, json TEXT, firma TEXT, activa INTEGER, creada INTEGER);
```

### 6.6 Panel Admin (la "otra app" que administra)
- Crear cliente → generar clave → elegir plan, límite de RUC y de equipos.
- Registrar pago → extiende `expira` automáticamente (+1 mes / +1 año / vitalicio).
- Suspender o revocar una licencia, liberar equipos.
- Ver activaciones y la última conexión de cada cliente.
- Editar y publicar **recetas** del SRI (con botón "Probar").
- Hosting gratis: Cloudflare Pages, con acceso solo para tu correo mediante Cloudflare Access.

---

## 7. Contrato de datos para los otros flujos de la app

El Motor SRI **solo escribe**; los demás módulos (o una app futura) **solo leen**. Así puedes crecer sin romper la descarga.

```
%APPDATA%/AppContable/
  data.db                    ← SQLite (contrato estable, versionado)
  xml/{RUC}/{AAAA-MM}/{clave}.xml
  raw/{RUC}/{AAAA-MM}/{tipo}.txt
  logs/
```

```sql
CREATE TABLE contribuyente (ruc TEXT PRIMARY KEY, razon_social TEXT, perfil_navegador TEXT);
CREATE TABLE cola_descarga (clave TEXT PRIMARY KEY, ruc_receptor TEXT, periodo TEXT,
                            estado TEXT, intentos INTEGER DEFAULT 0, error TEXT, actualizado INTEGER);
CREATE TABLE comprobante  (clave TEXT PRIMARY KEY, ruc_receptor TEXT, tipo TEXT,
                           ruc_emisor TEXT, razon_social_emisor TEXT,
                           serie TEXT, secuencial TEXT, fecha_emision TEXT, fecha_autorizacion TEXT,
                           subtotal_0 REAL, subtotal_iva REAL, iva REAL, descuento REAL, total REAL,
                           xml_path TEXT, origen TEXT);
CREATE TABLE detalle      (clave TEXT, linea INTEGER, codigo TEXT, descripcion TEXT,
                           cantidad REAL, precio_unitario REAL, descuento REAL, subtotal REAL,
                           PRIMARY KEY (clave, linea));
CREATE TABLE impuesto     (clave TEXT, linea INTEGER, codigo TEXT, codigo_porcentaje TEXT,
                           tarifa REAL, base REAL, valor REAL);
CREATE TABLE sincronizacion (id INTEGER PRIMARY KEY, ruc TEXT, desde TEXT, hasta TEXT,
                             esperados INTEGER, descargados INTEGER, errores INTEGER,
                             inicio INTEGER, fin INTEGER, estado TEXT);
```

Si alguna vez la "otra app" está separada, la app de escritorio expone el mismo contrato en `http://127.0.0.1:47321/api/comprobantes?ruc=&desde=&hasta=` (solo local, con un token generado en el equipo).

---

## 8. Seguridad de las credenciales del SRI

- Las claves del SRI **nunca salen del PC del cliente** (no pasan por tu servidor). Esto baja mucho tu riesgo legal (LOPDP).
- Se guardan cifradas con **`safeStorage` de Electron** (usa DPAPI de Windows, gratis y ligado al usuario de Windows).
- Opción "no recordar clave": se pide en cada sincronización.
- El perfil del navegador por RUC conserva la sesión, para no tener que hacer login (ni captcha) cada vez.

---

## 9. Estructura del repositorio sugerida (monorepo)

```
App-Contable/
  apps/
    desktop/          Electron (main + renderer React)
    admin/            Panel admin (Cloudflare Pages)
    license-api/      Cloudflare Worker (licencias + recetas)
    extension/        (opcional, más adelante)
  packages/
    sri-core/         Motor SRI: portal, SOAP, parser, clave de acceso
    license-core/     Firma/verificación Ed25519, formato del token
    shared-types/     Tipos y contrato de datos
  docs/
```

`sri-core` es independiente de Electron: se puede probar sola desde la consola y reutilizar en cualquier otra app.

---

## 10. Plan de trabajo

| Fase | Entregable | Tiempo aprox. |
|---|---|---|
| 1 | `sri-core` por consola: .txt → SOAP → XML → SQLite, con conciliación | 1–2 semanas |
| 2 | Automatizar el portal con Playwright + Edge + recetas JSON locales | 1–2 semanas |
| 3 | App Electron: login de RUC, selector de período, progreso, reintentos, exportar Excel | 2–3 semanas |
| 4 | `license-api` (Worker + D1) + activación en la app + recetas remotas firmadas | 1–2 semanas |
| 5 | Panel Admin (clientes, licencias, pagos, recetas) | 1–2 semanas |
| 6 | Instalador + autoupdate (GitHub Releases) + prueba de humo diaria | 1 semana |
| 7 | (Opcional) Extensión de Chrome conectada a la app por localhost | 1–2 semanas |

---

## 11. Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| El SRI cambia el portal | Recetas remotas firmadas + prueba de humo diaria |
| Captcha más agresivo | Navegador real (Edge) visible + el usuario lo resuelve; perfil persistente |
| Web service del SRI lento o caído | Cola persistente, reintentos y botón "Reintentar faltantes" |
| Piratería de la app | Token firmado + huella del equipo + recetas solo para licencias válidas |
| Pérdida de datos local | XML y .txt originales guardados siempre; la base se puede reconstruir desde ellos |
| Límites del plan gratuito de Cloudflare | 100 000 peticiones/día ≈ miles de clientes (cada cliente hace pocas al día) |
| Firma de código en Windows (aviso de SmartScreen) | Al inicio se acepta el aviso; más adelante, certificado (es pago y opcional) |
