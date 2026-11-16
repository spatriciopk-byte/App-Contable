r"""LAB-003: prueba integral portal → listado de claves → web service → XML.

Une los dos laboratorios anteriores en una sola corrida:

1. Pide período, tipos, usuario y contraseña (igual que el LAB-002; la contraseña no se guarda).
2. LAB-002: inicia sesión en SRI en Línea, descarga el listado .txt de cada tipo y genera el archivo
   de claves con el formato de claves_prueba.txt del LAB-001.
3. LAB-001: descarga el XML autorizado de cada clave del web service SOAP de autorización, con
   5 intentos por clave y espera creciente (2, 4, 8 y 16 s) ante fallas transitorias (p. ej. el
   HTTP 302 intermitente del SRI).
4. Pasada final: espera un momento y vuelve a intentar las claves que quedaron con falla transitoria.
5. Compara el importe total del listado con el del XML y deja un resumen en salida\, que avisa qué
   comprobantes NO entregó el web service SOAP del SRI y por qué. Esas claves quedan además en
   salida\claves_faltantes.txt para reintentarlas luego con --claves.

Uso (pide todo en pantalla):
    .venv\Scripts\python.exe tests\laboratorios\LAB-003-prueba-integral\prueba_integral.py

Con el período en la línea de comandos (año mes día [tipos]); usuario y contraseña se piden igual:
    .venv\Scripts\python.exe tests\laboratorios\LAB-003-prueba-integral\prueba_integral.py 2026 11 0

Saltar el portal y usar un archivo de claves ya generado (LAB-002 o claves_faltantes.txt):
    .venv\Scripts\python.exe tests\laboratorios\LAB-003-prueba-integral\prueba_integral.py --claves <archivo.txt>

Esto NO es código de producción: es un experimento. salida\ está ignorada por git porque contiene
datos reales del contribuyente.
"""

import json
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

# Los laboratorios no son paquetes: se agregan sus carpetas al path para reutilizar sus funciones
LABORATORIOS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LABORATORIOS / "LAB-001-web-service-autorizacion"))
sys.path.insert(0, str(LABORATORIOS / "LAB-002-portal-comprobantes-recibidos"))

import descargar_xml as lab001  # noqa: E402
import explorar_portal as lab002  # noqa: E402
import httpx  # noqa: E402
from lxml import etree  # noqa: E402

SALIDA = Path(__file__).parent / "salida"
ARCHIVO_FALTANTES = SALIDA / "claves_faltantes.txt"
SERVICIO_SOAP = f"Web service SOAP de autorización del SRI ({lab001.URL_WEB_SERVICE})"

# Reintentos ante fallas de red o HTTP (incluye redirecciones, que nunca se siguen)
INTENTOS = 5
ESPERA_INICIAL_S = 2.0  # esperas entre intentos: 2, 4, 8 y 16 s
# Pausa antes de la pasada final, para dar tiempo al SRI a recuperarse
ESPERA_PASADA_FINAL_S = 30.0

# Estados que el SRI responde de verdad (no se reintentan) frente a fallas del servicio
FALLA_TRANSITORIA = "FALLA_TRANSITORIA"


def descargar_con_reintentos(clave: str) -> dict[str, Any]:
    """Descarga el XML de una clave con el LAB-001, reintentando con espera creciente.

    Devuelve estado, segundos, mensaje, intentos y el código HTTP del último fallo (si hubo).
    """
    espera = ESPERA_INICIAL_S
    ultimo, http = "", None
    for intento in range(1, INTENTOS + 1):
        try:
            estado, segundos, mensaje = lab001.probar_clave(clave)
            if estado == "-":  # el SRI respondió sin ningún comprobante para esa clave
                estado = "NO_ENCONTRADO"
                mensaje = mensaje or "El SRI respondió 0 comprobantes para esta clave."
            return {"estado": estado, "segundos": round(segundos, 2), "mensaje": mensaje,
                    "intentos": intento, "http": None}
        except ValueError as error:  # clave mal formada: no tiene sentido reintentar
            return {"estado": "CLAVE_INVALIDA", "segundos": 0.0, "mensaje": str(error),
                    "intentos": intento, "http": None}
        except (httpx.HTTPError, etree.XMLSyntaxError) as error:
            ultimo = str(error).splitlines()[0]
            if isinstance(error, httpx.HTTPStatusError):
                http = error.response.status_code
            if intento < INTENTOS:
                print(f"  ⟳ Intento {intento}/{INTENTOS} falló ({ultimo}); reintento en {espera:.0f} s")
                time.sleep(espera)
                espera *= 2
    return {"estado": FALLA_TRANSITORIA, "segundos": 0.0, "mensaje": ultimo,
            "intentos": INTENTOS, "http": http}


def descargar_todas(claves: list[tuple[str, str]]) -> list[dict[str, Any]]:
    """Primera pasada sobre todas las claves y pasada final sobre las que fallaron por el servicio."""
    resultados = []
    for numero_clave, (clave, nota) in enumerate(claves, start=1):
        print("\n" + "-" * 70 + f"\n[{numero_clave}/{len(claves)}] {clave}  # {nota}")
        resultados.append({"clave": clave, "nota": nota, "pasadas": 1,
                           **descargar_con_reintentos(clave)})

    pendientes = [fila for fila in resultados if fila["estado"] == FALLA_TRANSITORIA]
    if pendientes:
        print("\n" + "=" * 70)
        print(f"PASADA FINAL: {len(pendientes)} clave(s) con falla transitoria. "
              f"Espero {ESPERA_PASADA_FINAL_S:.0f} s antes de reintentar...")
        time.sleep(ESPERA_PASADA_FINAL_S)
        for numero_clave, fila in enumerate(pendientes, start=1):
            print("\n" + "-" * 70
                  + f"\n[final {numero_clave}/{len(pendientes)}] {fila['clave']}  # {fila['nota']}")
            intentos_previos = fila["intentos"]
            fila.update(descargar_con_reintentos(fila["clave"]))
            fila["intentos"] += intentos_previos
            fila["pasadas"] = 2
    return resultados


def numero(texto: str) -> float | None:
    """Convierte un importe del listado o del XML a número (acepta coma o punto decimal)."""
    try:
        return round(float(texto.strip().replace(",", ".")), 2)
    except (ValueError, AttributeError):
        return None


def importe_xml(clave: str) -> float | None:
    """Lee importeTotal del XML guardado (las retenciones no lo tienen)."""
    ruta = lab001.CARPETA_SALIDA / f"{clave}.xml"
    if not ruta.exists():
        return None
    comprobante = etree.fromstring(ruta.read_bytes())
    return numero(str(comprobante.xpath("string(//importeTotal)")))


def importes_listado(registro: dict[str, Any] | None) -> dict[str, float | None]:
    """Importe total de cada clave según los listados .txt del portal."""
    importes: dict[str, float | None] = {}
    for consulta in (registro or {}).get("consultas", []):
        if consulta.get("estado") == "DESCARGADO":
            for fila in lab002.leer_listado(lab002.DESCARGAS / consulta["archivo"]):
                importes[fila[lab002.COLUMNA_CLAVE].strip()] = numero(fila.get("IMPORTE_TOTAL", ""))
    return importes


def obtener_claves(argumentos: list[str]) -> tuple[Path | None, dict[str, Any] | None, float]:
    """Paso 1-2: genera el archivo de claves con el LAB-002, o usa uno dado con --claves."""
    if argumentos[:1] == ["--claves"] and len(argumentos) == 2:
        # Para cruzar importes se usan los listados de la última corrida del LAB-002, si existe
        resumen_lab002 = lab002.SALIDA / "resumen.json"
        registro = (
            json.loads(resumen_lab002.read_text(encoding="utf-8"))
            if resumen_lab002.exists() else None
        )
        return Path(argumentos[1]), registro, 0.0
    anio, mes, dia, tipos, credenciales = lab002.pedir_datos(argumentos)
    inicio = time.perf_counter()
    registro, ruta_claves = lab002.descargar_listados(anio, mes, dia, tipos, credenciales)
    del credenciales  # no mantener la contraseña en memoria más de lo necesario
    lab002.imprimir_resumen(registro, ruta_claves)
    return ruta_claves, registro, time.perf_counter() - inicio


def escribir_faltantes(faltantes: list[dict[str, Any]]) -> None:
    """Deja las claves no descargadas en un archivo con el formato de claves_prueba.txt."""
    if not faltantes:
        ARCHIVO_FALTANTES.unlink(missing_ok=True)
        return
    lineas = [
        f"# Claves que el web service SOAP del SRI no entregó ({datetime.now():%Y-%m-%d %H:%M}).",
        "# Reintentar con: prueba_integral.py --claves <este archivo>. CONTIENE DATOS REALES.",
    ]
    lineas += [f"{fila['clave']}  # {fila['nota']}" for fila in faltantes]
    ARCHIVO_FALTANTES.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def imprimir_faltantes(faltantes: list[dict[str, Any]]) -> None:
    """Avisa qué comprobantes no entregó el web service SOAP y qué respondió el SRI."""
    print("\n" + "-" * 70)
    if not faltantes:
        print(f"✓ {SERVICIO_SOAP}:\n  entregó el XML de todos los comprobantes.")
        return
    print(f"⚠ {len(faltantes)} COMPROBANTE(S) NO DESCARGADO(S) por el {SERVICIO_SOAP}:")
    for fila in faltantes:
        http = f"HTTP {fila['http']} · " if fila.get("http") else ""
        print(f"  ✗ {fila['nota'] or '(sin nota)'}")
        print(f"      Clave:     {fila['clave']}")
        print(f"      Estado:    {fila['estado']} tras {fila['intentos']} intento(s) "
              f"en {fila['pasadas']} pasada(s)")
        print(f"      Respuesta: {http}{fila['mensaje'] or 'sin mensaje del SRI'}")
    print(f"  Claves guardadas en {ARCHIVO_FALTANTES} para reintentarlas con --claves.")


def main() -> int:
    """Ejecuta la prueba integral y deja el resumen en salida\\resumen.json."""
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    ruta_claves, registro, segundos_portal = obtener_claves(sys.argv[1:])
    if ruta_claves is None or not ruta_claves.is_file():
        print("✗ No hay archivo de claves: no se puede continuar.")
        return 1

    # Pasos 3-4: XML de cada clave (se guardan en la salida de este laboratorio) y pasada final
    SALIDA.mkdir(parents=True, exist_ok=True)
    lab001.CARPETA_SALIDA = SALIDA / "xml"
    claves = lab001.leer_archivo_claves(ruta_claves)
    print(f"\nDescargando {len(claves)} XML del {SERVICIO_SOAP}...")
    inicio = time.perf_counter()
    resultados = descargar_todas(claves)
    segundos_xml = time.perf_counter() - inicio

    # Paso 5: cruzar el importe del listado con el del XML
    del_listado = importes_listado(registro)
    for fila in resultados:
        listado, xml = del_listado.get(fila["clave"]), None
        if fila["estado"] == "AUTORIZADO":
            xml = importe_xml(fila["clave"])
        fila["importe_listado"], fila["importe_xml"] = listado, xml
        fila["importes_coinciden"] = None if listado is None or xml is None else listado == xml

    # Resumen
    autorizados = sum(1 for f in resultados if f["estado"] == "AUTORIZADO")
    con_reintento = sum(1 for f in resultados if f["intentos"] > 1)
    recuperadas = sum(1 for f in resultados if f["pasadas"] == 2 and f["estado"] == "AUTORIZADO")
    faltantes = [f for f in resultados if f["estado"] != "AUTORIZADO"]
    diferencias = [f for f in resultados if f["importes_coinciden"] is False]
    por_estado: dict[str, int] = {}
    for fila in resultados:
        por_estado[fila["estado"]] = por_estado.get(fila["estado"], 0) + 1
    escribir_faltantes(faltantes)
    resumen = {
        "fecha": datetime.now().isoformat(),
        "archivo_claves": str(ruta_claves),
        "servicio_soap": lab001.URL_WEB_SERVICE,
        "claves": len(resultados),
        "autorizados": autorizados,
        "por_estado": por_estado,
        "con_reintento": con_reintento,
        "recuperadas_en_pasada_final": recuperadas,
        "no_descargados_por_soap": [
            {k: f[k] for k in ("clave", "nota", "estado", "http", "mensaje", "intentos", "pasadas")}
            for f in faltantes
        ],
        "importes_distintos": len(diferencias),
        "segundos_portal": round(segundos_portal, 1),
        "segundos_xml": round(segundos_xml, 1),
        "resultados": resultados,
    }
    (SALIDA / "resumen.json").write_text(
        json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print("\n" + "=" * 70)
    print("RESUMEN DE LA PRUEBA INTEGRAL")
    print(f"  Claves en el listado:          {len(resultados)}")
    print(f"  XML autorizados:               {autorizados}")
    print(f"  No descargados por el SOAP:    {len(faltantes)}")
    print(f"  Por estado:                    {por_estado}")
    print(f"  Necesitaron reintento:         {con_reintento}")
    print(f"  Recuperadas en pasada final:   {recuperadas}")
    print(f"  Importes distintos:            {len(diferencias)}")
    for fila in diferencias:
        print(f"    {fila['clave']}: listado {fila['importe_listado']} ≠ XML {fila['importe_xml']}")
    print(f"  Tiempo portal:                 {segundos_portal:.1f} s")
    print(f"  Tiempo web service:            {segundos_xml:.1f} s")
    imprimir_faltantes(faltantes)
    print(f"\nDetalle en {SALIDA / 'resumen.json'}")
    return 0 if not faltantes and not diferencias else 1


if __name__ == "__main__":
    sys.exit(main())
