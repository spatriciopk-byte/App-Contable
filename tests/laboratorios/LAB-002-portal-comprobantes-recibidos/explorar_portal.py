r"""LAB-002: descarga automática del listado de comprobantes recibidos del portal SRI en Línea.

Flujo completo, sin intervención salvo un captcha visible (si el SRI lo exige):

1. Pide en pantalla el período (año, mes y día; 0 = todos los días del mes), los tipos, el usuario
   (RUC/cédula) y la contraseña (oculta; solo en memoria, nunca se guarda ni se muestra).
   Regla: se puede pedir el mes en curso, pero NO el día de hoy ni fechas futuras.
2. Abre Microsoft Edge con un perfil propio del laboratorio (sin gestor de contraseñas).
3. Inicia sesión con el usuario y la contraseña escritos.
4. Abre «Comprobantes electrónicos recibidos», llena año, mes, día y tipo, pulsa «Consultar»
   (reCAPTCHA invisible) y descarga el listado (.txt) con «Descargar reporte».
5. Registra cada página (captura + HTML), los mensajes del portal y los archivos descargados.
6. Junta las claves de acceso de todos los listados en salida\claves_<período>.txt, con el mismo
   formato que claves_prueba.txt del LAB-001 (es la entrada del LAB-003).

Uso (pide todo en pantalla):
    .venv\Scripts\python.exe tests\laboratorios\LAB-002-portal-comprobantes-recibidos\explorar_portal.py

Uso con el período en la línea de comandos (año mes día [tipos], tipos separados por coma; por
defecto todos). El usuario y la contraseña se piden igual en pantalla:
    .venv\Scripts\python.exe tests\laboratorios\LAB-002-portal-comprobantes-recibidos\explorar_portal.py 2026 10 0 1,3

Esto NO es código de producción: es un experimento. Todo lo de salida\ queda fuera de git porque
contiene datos reales del contribuyente.
"""

import getpass
import json
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

from playwright.sync_api import Page, sync_playwright

# --- URLs del portal ----------------------------------------------------------------------------
URL_PORTAL = "https://srienlinea.sri.gob.ec/sri-en-linea/contribuyente/perfil"
URL_RECIBIDOS = (
    "https://srienlinea.sri.gob.ec/tuportal-internet/accederAplicacion.jspa?redireccion=57&idGrupo=55"
)

# --- Selectores (descubiertos en la primera corrida de este laboratorio) -------------------------
SELECTORES_USUARIO = ["#usuario", "input[name='usuario']"]
SELECTORES_CLAVE = ["#password", "input[type='password']"]
SELECTORES_ENVIAR = ["#kc-login", "button[type='submit']"]
SEL_ANIO = "[id='frmPrincipal:ano']"
SEL_MES = "[id='frmPrincipal:mes']"
SEL_DIA = "[id='frmPrincipal:dia']"
SEL_TIPO = "[id='frmPrincipal:cmbTipoComprobante']"
SEL_CONSULTAR = "[id='frmPrincipal:btnBuscar']"
SEL_DESCARGAR = "[id='frmPrincipal:lnkTxtlistado']"
# Contenedores habituales de mensajes en páginas PrimeFaces/JSF
SEL_MENSAJES = ".ui-messages, .ui-message, .ui-growl-message, [id*='mensaje'], [id*='Mensaje']"

# Tipos que ofrece el portal: valor del <select> -> nombre (la guía de remisión NO está)
TIPOS_PORTAL = {
    "1": "factura",
    "2": "liquidacion-compra",
    "3": "nota-credito",
    "4": "nota-debito",
    "6": "retencion",
}

# --- Carpetas del laboratorio (salida\ está ignorada por git) -----------------------------------
CARPETA = Path(__file__).parent
SALIDA = CARPETA / "salida"
PERFIL = SALIDA / "perfil_edge"
PAGINAS = SALIDA / "paginas"
DESCARGAS = SALIDA / "descargas"

# Listado .txt del portal: separado por tabulaciones, en Latin-1, con encabezado en la 1.ª línea
COLUMNA_CLAVE = "CLAVE_ACCESO"
CODIFICACION_LISTADO = "latin-1"
COLUMNAS_NOTA = ("TIPO_COMPROBANTE", "FECHA_EMISION", "SERIE_COMPROBANTE", "RAZON_SOCIAL_EMISOR")

# Script que vacía los campos de clave antes de guardar el HTML (por seguridad)
LIMPIAR_CLAVES = "() => document.querySelectorAll('input[type=password]').forEach(e => e.value = '')"


# ================================================================================================
# Período
# ================================================================================================
def validar_periodo(anio: int, mes: int, dia: int, hoy: date) -> str | None:
    """Valida el período pedido. Devuelve el mensaje de error, o None si es válido.

    Regla: se puede pedir el mes en curso, pero no el día de hoy ni fechas futuras.
    Con día 0 (todo el mes) basta con que el mes no sea futuro; el mes en curso se acepta salvo
    el día 1, porque ese mes solo tendría el día de hoy.
    """
    if not 2022 <= anio <= hoy.year:
        return f"El año debe estar entre 2022 y {hoy.year} (los que ofrece el portal)."
    if not 1 <= mes <= 12:
        return "El mes debe estar entre 1 y 12."
    if dia == 0:
        if (anio, mes) > (hoy.year, hoy.month):
            return "No se puede pedir un mes futuro."
        if (anio, mes) == (hoy.year, hoy.month) and hoy.day == 1:
            return "Hoy es día 1: el mes en curso solo tiene el día de hoy, que no se puede pedir."
        return None
    try:
        fecha = date(anio, mes, dia)
    except ValueError:
        return f"El día {dia} no existe en {mes:02d}/{anio}."
    if fecha >= hoy:
        return f"No se puede pedir el día de hoy ni una fecha futura ({fecha:%d/%m/%Y})."
    return None


def pedir_entero(mensaje: str) -> int:
    """Pide un número entero en la consola hasta que sea válido."""
    while True:
        texto = input(mensaje).strip()
        if texto.isdigit():
            return int(texto)
        print("  Escribe solo números.")


def pedir_periodo() -> tuple[int, int, int, list[str]]:
    """Pide año, mes, día y tipos en pantalla, validando la regla del período."""
    hoy = date.today()
    print(f"Período a descargar (hoy es {hoy:%d/%m/%Y}: el mes en curso sí, el día de hoy no).")
    while True:
        anio = pedir_entero("  Año (ej. 2026): ")
        mes = pedir_entero("  Mes (1-12): ")
        dia = pedir_entero("  Día (1-31, o 0 para todo el mes): ")
        error = validar_periodo(anio, mes, dia, hoy)
        if error is None:
            break
        print(f"  ✗ {error} Vuelve a intentarlo.\n")
    print("  Tipos: " + ", ".join(f"{valor}={nombre}" for valor, nombre in TIPOS_PORTAL.items()))
    while True:
        texto = input("  Tipos separados por coma (Enter = todos): ").strip()
        tipos = [t.strip() for t in texto.split(",") if t.strip()] or list(TIPOS_PORTAL)
        if all(t in TIPOS_PORTAL for t in tipos):
            return anio, mes, dia, tipos
        print("  ✗ Tipo desconocido. Usa los números de la lista.")


def leer_periodo_de_argumentos(argumentos: list[str]) -> tuple[int, int, int, list[str]]:
    """Lee 'año mes día [tipos]' de la línea de comandos y aplica la misma validación."""
    anio, mes, dia = (int(x) for x in argumentos[:3])
    tipos = argumentos[3].split(",") if len(argumentos) > 3 else list(TIPOS_PORTAL)
    error = validar_periodo(anio, mes, dia, date.today())
    if error:
        raise SystemExit(f"Período inválido: {error}")
    if not all(t in TIPOS_PORTAL for t in tipos):
        raise SystemExit(f"Tipos válidos: {', '.join(TIPOS_PORTAL)}")
    return anio, mes, dia, tipos


# ================================================================================================
# Credenciales y navegador
# ================================================================================================
def pedir_credenciales() -> tuple[str, str]:
    """Pide en pantalla el usuario y la contraseña de SRI en Línea (la contraseña no se ve).

    Solo viven en memoria durante la ejecución: no se guardan, no se registran ni se imprimen.
    """
    print("\nCredenciales de SRI en Línea (no se guardan).")
    while True:
        usuario = input("  Usuario (RUC o cédula): ").strip()
        if usuario.isdigit() and len(usuario) in (10, 13):
            break
        print("  ✗ Escribe una cédula (10 dígitos) o un RUC (13 dígitos).")
    while True:
        clave_sri = getpass.getpass("  Contraseña (no se muestra al escribir): ")
        if clave_sri:
            return usuario, clave_sri
        print("  ✗ La contraseña no puede estar vacía.")


def preparar_perfil() -> None:
    """Crea el perfil del laboratorio con el gestor de contraseñas y el autocompletado desactivados."""
    preferencias = PERFIL / "Default" / "Preferences"
    if not preferencias.exists():
        preferencias.parent.mkdir(parents=True, exist_ok=True)
        preferencias.write_text(
            json.dumps(
                {
                    "credentials_enable_service": False,
                    "profile": {"password_manager_enabled": False},
                    "autofill": {"profile_enabled": False, "credit_card_enabled": False},
                }
            ),
            encoding="utf-8",
        )


def primer_selector(page: Page, candidatos: list[str], espera_ms: int = 4_000) -> str | None:
    """Devuelve el primer selector visible de la lista, o None si ninguno aparece."""
    for selector in candidatos:
        try:
            page.wait_for_selector(selector, state="visible", timeout=espera_ms)
            return selector
        except Exception:
            continue
    return None


def guardar_pagina(page: Page, nombre: str, registro: dict[str, Any]) -> None:
    """Guarda captura y HTML de la página actual (sin valores de campos de clave)."""
    try:
        page.evaluate(LIMPIAR_CLAVES)
        page.screenshot(path=str(PAGINAS / f"{nombre}.png"), full_page=True)
        (PAGINAS / f"{nombre}.html").write_text(page.content(), encoding="utf-8")
        registro["paginas"].append({"nombre": nombre, "url": page.url, "titulo": page.title()})
    except Exception as error:
        print(f"  (no se pudo guardar la página {nombre}: {error})")


def leer_mensajes(page: Page) -> list[str]:
    """Devuelve los textos de mensajes visibles del portal (errores, avisos, «sin datos»)."""
    textos = []
    for elemento in page.locator(SEL_MENSAJES).all():
        try:
            if elemento.is_visible():
                texto = " ".join(elemento.inner_text().split())
                if texto and texto not in textos:
                    textos.append(texto)
        except Exception:
            continue
    return textos


def iniciar_sesion(page: Page, credenciales: tuple[str, str], registro: dict[str, Any]) -> bool:
    """Inicia sesión con el usuario y la contraseña escritos si la página pide login.

    Devuelve True si hay sesión.
    """
    page.goto(URL_PORTAL)
    sel_usuario = primer_selector(page, SELECTORES_USUARIO, espera_ms=8_000)
    if sel_usuario is None:
        print("  Sesión ya iniciada (perfil persistente del laboratorio).")
        return True
    sel_clave = primer_selector(page, SELECTORES_CLAVE)
    sel_enviar = primer_selector(page, SELECTORES_ENVIAR)
    if not (sel_clave and sel_enviar):
        print("  ✗ No se reconoció el formulario de login.")
        return False
    page.fill(sel_usuario, credenciales[0])
    page.fill(sel_clave, credenciales[1])
    page.click(sel_enviar)
    page.wait_for_load_state("networkidle", timeout=60_000)
    if primer_selector(page, SELECTORES_CLAVE, espera_ms=3_000):
        mensajes = leer_mensajes(page)
        guardar_pagina(page, "error-login", registro)
        print(f"  ✗ El portal rechazó el inicio de sesión: {mensajes or 'sin mensaje'}")
        return False
    print("  ✓ Sesión iniciada.")
    return True


# ================================================================================================
# Consulta y descarga
# ================================================================================================
def seleccionar(page: Page, selector: str, valor: str) -> None:
    """Elige una opción de un <select> y espera a que terminen las recargas parciales (AJAX)."""
    page.select_option(selector, valor)
    page.wait_for_load_state("networkidle", timeout=30_000)
    page.wait_for_timeout(500)


def consultar_y_descargar(
    page: Page, anio: int, mes: int, dia: int, tipo: str, registro: dict[str, Any]
) -> dict[str, Any]:
    """Consulta un período y tipo, y descarga el listado .txt si hay resultados."""
    nombre_tipo = TIPOS_PORTAL[tipo]
    etiqueta = f"{anio}-{mes:02d}-{'todos' if dia == 0 else f'{dia:02d}'}_{nombre_tipo}"
    resultado: dict[str, Any] = {"periodo": etiqueta, "tipo": nombre_tipo, "inicio": datetime.now().isoformat()}
    print(f"\n[{etiqueta}]")

    # Llenar el formulario: el orden importa (año y mes recargan la lista de días)
    seleccionar(page, SEL_ANIO, str(anio))
    seleccionar(page, SEL_MES, str(mes))
    seleccionar(page, SEL_DIA, str(dia))
    seleccionar(page, SEL_TIPO, tipo)

    # Consultar: dispara el reCAPTCHA invisible y una petición AJAX
    page.click(SEL_CONSULTAR)
    try:
        page.wait_for_load_state("networkidle", timeout=60_000)
    except Exception:
        pass
    page.wait_for_timeout(2_000)
    resultado["mensajes"] = leer_mensajes(page)
    for mensaje in resultado["mensajes"]:
        print(f"  Mensaje del portal: {mensaje}")
    guardar_pagina(page, f"{etiqueta}_consulta", registro)

    # Descargar el listado
    try:
        with page.expect_download(timeout=60_000) as espera:
            page.click(SEL_DESCARGAR)
        descarga = espera.value
        destino = DESCARGAS / f"{etiqueta}{Path(descarga.suggested_filename).suffix or '.txt'}"
        descarga.save_as(destino)
        lineas = destino.read_text(encoding="utf-8", errors="replace").splitlines()
        resultado.update(
            estado="DESCARGADO",
            archivo=destino.name,
            nombre_sugerido=descarga.suggested_filename,
            lineas=len(lineas),
        )
        print(f"  ✓ Listado descargado: {destino.name} ({len(lineas)} líneas)")
        for linea in lineas[:3]:
            print(f"      {linea[:180]}")
    except Exception as error:
        resultado.update(estado="SIN_DESCARGA", error=str(error).splitlines()[0])
        guardar_pagina(page, f"{etiqueta}_error", registro)
        print(f"  ✗ No se descargó el listado: {resultado['error']}")
    return resultado


def leer_listado(ruta: Path) -> list[dict[str, str]]:
    """Lee un listado .txt del portal: una fila (columna -> valor) por comprobante con clave válida."""
    lineas = [x for x in ruta.read_text(encoding=CODIFICACION_LISTADO).splitlines() if x.strip()]
    if not lineas:
        return []
    columnas = lineas[0].split("\t")
    if COLUMNA_CLAVE not in columnas:
        raise ValueError(f"{ruta.name} no tiene la columna {COLUMNA_CLAVE}.")
    filas = [dict(zip(columnas, linea.split("\t"), strict=False)) for linea in lineas[1:]]
    return [fila for fila in filas if len(fila.get(COLUMNA_CLAVE, "").strip()) == 49]


def escribir_archivo_claves(registro: dict[str, Any], destino: Path) -> int:
    """Junta las claves de todos los listados descargados con el formato de claves_prueba.txt.

    Una clave por línea y, después de '#', una nota: tipo · fecha de emisión · serie · emisor.
    Las claves repetidas se escriben una sola vez. Devuelve cuántas claves escribió.
    """
    vistas: set[str] = set()
    lineas = [
        f"# Claves de acceso del período {registro['etiqueta']} (generado por el LAB-002 el "
        f"{datetime.now():%Y-%m-%d %H:%M}).",
        "# Mismo formato que claves_prueba.txt del LAB-001. CONTIENE DATOS REALES: no versionar.",
    ]
    for consulta in registro["consultas"]:
        if consulta.get("estado") != "DESCARGADO":
            continue
        for fila in leer_listado(DESCARGAS / consulta["archivo"]):
            clave = fila[COLUMNA_CLAVE].strip()
            if clave not in vistas:
                vistas.add(clave)
                nota = " · ".join(fila.get(c, "").strip() or "-" for c in COLUMNAS_NOTA)
                lineas.append(f"{clave}  # {nota}")
    destino.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return len(vistas)


def descargar_listados(
    anio: int, mes: int, dia: int, tipos: list[str], credenciales: tuple[str, str]
) -> tuple[dict[str, Any], Path | None]:
    """Inicia sesión, descarga el listado de cada tipo y escribe el archivo de claves.

    Devuelve el registro de la ejecución y la ruta del archivo de claves (None si no hubo
    sesión). También lo usa el LAB-003.
    """
    for carpeta in (PAGINAS, DESCARGAS):
        carpeta.mkdir(parents=True, exist_ok=True)
    preparar_perfil()
    etiqueta = f"{anio}-{mes:02d}-{'todos' if dia == 0 else f'{dia:02d}'}"
    registro: dict[str, Any] = {
        "inicio": datetime.now().isoformat(),
        "etiqueta": etiqueta,
        "periodo": {"anio": anio, "mes": mes, "dia": dia, "tipos": tipos},
        "paginas": [],
        "consultas": [],
    }
    ruta_claves: Path | None = None

    with sync_playwright() as p:
        contexto = p.chromium.launch_persistent_context(
            str(PERFIL), channel="msedge", headless=False, accept_downloads=True,
            no_viewport=True, args=["--start-maximized"],
        )
        page = contexto.pages[0] if contexto.pages else contexto.new_page()
        try:
            print("\nIniciando sesión...")
            if iniciar_sesion(page, credenciales, registro):
                print("Abriendo «Comprobantes electrónicos recibidos»...")
                page.goto(URL_RECIBIDOS, timeout=60_000)
                page.wait_for_selector(SEL_ANIO, timeout=60_000)
                guardar_pagina(page, "recibidos", registro)
                for tipo in tipos:
                    registro["consultas"].append(consultar_y_descargar(page, anio, mes, dia, tipo, registro))
                ruta_claves = SALIDA / f"claves_{etiqueta}.txt"
                registro["claves"] = escribir_archivo_claves(registro, ruta_claves)
                registro["archivo_claves"] = str(ruta_claves)
        finally:
            registro["fin"] = datetime.now().isoformat()
            (SALIDA / "resumen.json").write_text(
                json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            contexto.close()
    return registro, ruta_claves


def pedir_datos(argumentos: list[str]) -> tuple[int, int, int, list[str], tuple[str, str]]:
    """Pide período (o lo lee de los argumentos), tipos y credenciales. También lo usa el LAB-003."""
    anio, mes, dia, tipos = (
        leer_periodo_de_argumentos(argumentos) if len(argumentos) >= 3 else pedir_periodo()
    )
    return anio, mes, dia, tipos, pedir_credenciales()


def imprimir_resumen(registro: dict[str, Any], ruta_claves: Path | None) -> None:
    """Muestra el resultado de cada consulta y dónde quedó el archivo de claves."""
    print("\n" + "=" * 70)
    print("RESUMEN DEL PORTAL")
    for consulta in registro["consultas"]:
        detalle = consulta.get("archivo") or consulta.get("error", "")
        mensajes = " | ".join(consulta.get("mensajes", []))
        print(f"  {consulta['periodo']:<35} {consulta['estado']:<13} {detalle} {mensajes}")
    if ruta_claves is not None:
        print(f"\n{registro['claves']} clave(s) de acceso en {ruta_claves}")
    print(f"Detalle en {SALIDA / 'resumen.json'}")


def main() -> int:
    """Pide los datos, descarga los listados y genera el archivo de claves."""
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    anio, mes, dia, tipos, credenciales = pedir_datos(sys.argv[1:])
    registro, ruta_claves = descargar_listados(anio, mes, dia, tipos, credenciales)
    del credenciales  # no mantener la contraseña en memoria más de lo necesario
    imprimir_resumen(registro, ruta_claves)
    if ruta_claves is not None:
        print("Para bajar sus XML (LAB-001):")
        print(
            r"  .venv\Scripts\python.exe tests\laboratorios\LAB-001-web-service-autorizacion"
            rf"\descargar_xml.py {ruta_claves}"
        )
    return 0 if ruta_claves is not None else 1


if __name__ == "__main__":
    sys.exit(main())
