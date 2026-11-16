r"""LAB-001: prueba de concepto del web service de autorización del SRI.

Dada una clave de acceso de 49 dígitos:
1. Valida su formato y su dígito verificador (módulo 11).
2. Muestra lo que contiene (fecha, tipo, RUC emisor, serie, secuencial).
3. Consulta el web service SOAP público del SRI y guarda el XML autorizado.
4. Lee del XML el emisor, el total y el IVA.

Uso:
    # Todas las claves de claves_prueba.txt (una por línea):
    .venv\Scripts\python.exe tests\laboratorios\LAB-001-web-service-autorizacion\descargar_xml.py
    # Una sola clave:
    .venv\Scripts\python.exe tests\laboratorios\LAB-001-web-service-autorizacion\descargar_xml.py <clave>
    # Otro archivo de claves con el mismo formato (p. ej. el que genera el LAB-002):
    .venv\Scripts\python.exe tests\laboratorios\LAB-001-web-service-autorizacion\descargar_xml.py <archivo.txt>

Esto NO es código de producción: es un experimento. Lo que se aprenda aquí se
reescribe después en src/ con pruebas.
"""

import sys
import time
from pathlib import Path

import httpx
from lxml import etree

# Endpoint de producción del web service de autorización (no requiere credenciales)
URL_WEB_SERVICE = (
    "https://cel.sri.gob.ec/comprobantes-electronicos-ws/AutorizacionComprobantesOffline"
)

# Nombres de los tipos de comprobante según los 2 dígitos de la clave de acceso
TIPOS_COMPROBANTE = {
    "01": "Factura",
    "03": "Liquidación de compra",
    "04": "Nota de crédito",
    "05": "Nota de débito",
    "06": "Guía de remisión",
    "07": "Comprobante de retención",
}

# Carpeta donde se guardan los XML descargados (ignorada por git: contiene datos reales)
CARPETA_SALIDA = Path(__file__).parent / "salida"

# Archivo con las claves reales de prueba (ignorado por git; plantilla: claves_prueba.ejemplo.txt)
ARCHIVO_CLAVES = Path(__file__).parent / "claves_prueba.txt"


def calcular_digito_verificador(primeros_48: str) -> int:
    """Calcula el dígito verificador módulo 11 que define la ficha técnica del SRI.

    Se multiplican los dígitos, de derecha a izquierda, por los factores 2..7 en ciclo.
    """
    factores = [2, 3, 4, 5, 6, 7]
    suma = sum(
        int(digito) * factores[posicion % 6]
        for posicion, digito in enumerate(reversed(primeros_48))
    )
    digito = 11 - (suma % 11)
    # Casos especiales definidos por el SRI
    if digito == 11:
        return 0
    if digito == 10:
        return 1
    return digito


def describir_clave(clave: str) -> dict[str, str]:
    """Separa la clave de acceso en sus partes. Lanza ValueError si no es válida."""
    if len(clave) != 49 or not clave.isdigit():
        raise ValueError("La clave de acceso debe tener exactamente 49 dígitos numéricos.")
    if calcular_digito_verificador(clave[:48]) != int(clave[48]):
        raise ValueError("El dígito verificador no coincide: la clave está mal copiada.")
    return {
        "fecha_emision": f"{clave[0:2]}/{clave[2:4]}/{clave[4:8]}",
        "tipo": TIPOS_COMPROBANTE.get(clave[8:10], f"Desconocido ({clave[8:10]})"),
        "ruc_emisor": clave[10:23],
        "ambiente": "Producción" if clave[23] == "2" else "Pruebas",
        "serie": f"{clave[24:27]}-{clave[27:30]}",
        "secuencial": clave[30:39],
    }


def construir_sobre_soap(clave: str) -> str:
    """Arma el mensaje SOAP que pide la autorización de una clave de acceso."""
    return (
        '<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" '
        'xmlns:ec="http://ec.gob.sri.ws.autorizacion">'
        "<soapenv:Header/>"
        "<soapenv:Body>"
        "<ec:autorizacionComprobante>"
        f"<claveAccesoComprobante>{clave}</claveAccesoComprobante>"
        "</ec:autorizacionComprobante>"
        "</soapenv:Body>"
        "</soapenv:Envelope>"
    )


def texto(nodo: etree._Element | None, ruta: str) -> str:
    """Devuelve el texto del primer elemento que coincide con la ruta XPath, o '-' si no existe."""
    if nodo is None:
        return "-"
    resultado = nodo.xpath(f"string({ruta})")
    return str(resultado).strip() or "-"


def leer_archivo_claves(ruta: Path) -> list[tuple[str, str]]:
    """Lee el archivo de claves de prueba: una clave por línea, con nota opcional.

    Formato de cada línea:  <clave de 49 dígitos>  [# nota opcional]
    Las líneas vacías y las que empiezan con '#' se ignoran.
    """
    claves = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        contenido, _, nota = linea.partition("#")
        if contenido.strip():
            claves.append((contenido.strip(), nota.strip()))
    return claves


def main() -> int:
    """Prueba una clave (argumento) o todas las del archivo de claves de prueba."""
    # Forzar UTF-8 en la consola de Windows para que se vean bien las tildes
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]

    # Con argumento: una clave o un archivo de claves (p. ej. el que genera el LAB-002).
    # Sin argumento: todas las de ARCHIVO_CLAVES
    if len(sys.argv) == 2 and Path(sys.argv[1]).is_file():
        claves = leer_archivo_claves(Path(sys.argv[1]))
        print(f"Probando {len(claves)} clave(s) de {sys.argv[1]}")
    elif len(sys.argv) == 2:
        claves = [(sys.argv[1].strip(), "")]
    elif ARCHIVO_CLAVES.exists():
        claves = leer_archivo_claves(ARCHIVO_CLAVES)
        print(f"Probando {len(claves)} clave(s) de {ARCHIVO_CLAVES.name}")
    else:
        print(__doc__)
        print(f"No existe {ARCHIVO_CLAVES}: cópialo desde claves_prueba.ejemplo.txt")
        return 2

    # Ejecutar cada prueba y acumular el resultado para el resumen final
    resumen = []
    for clave, nota in claves:
        print("\n" + "=" * 70)
        print(f"Clave: {clave}  {('# ' + nota) if nota else ''}")
        print("=" * 70)
        try:
            estado, segundos, mensaje = probar_clave(clave)
        except (ValueError, httpx.HTTPError, etree.XMLSyntaxError) as error:
            estado, segundos, mensaje = "ERROR", 0.0, str(error)
            print(f"  Error: {error}")
        fecha = f"{clave[0:2]}/{clave[2:4]}/{clave[4:8]}" if len(clave) >= 8 else "-"
        resumen.append((fecha, estado, segundos, mensaje, nota))

    # Resumen: fecha de emisión, estado, tiempo y mensaje del SRI de cada clave
    print("\n" + "=" * 70)
    print("RESUMEN")
    print(f"{'Emisión':<11} {'Estado':<14} {'Tiempo':>7}  Mensaje / nota")
    for fecha, estado, segundos, mensaje, nota in resumen:
        detalle = " · ".join(parte for parte in (mensaje, nota) if parte)
        print(f"{fecha:<11} {estado:<14} {segundos:>6.2f}s  {detalle}")
    autorizados = sum(1 for fila in resumen if fila[1] == "AUTORIZADO")
    print(f"\n{autorizados} de {len(resumen)} autorizados. Detalle guardado en {CARPETA_SALIDA}")
    return 0 if autorizados == len(resumen) else 1


def probar_clave(clave: str) -> tuple[str, float, str]:
    """Valida una clave, consulta el web service y lee el XML.

    Devuelve (estado del SRI, segundos de la consulta, mensaje del SRI o '').
    """
    # 1 y 2. Validar y describir la clave
    partes = describir_clave(clave)
    print("Contenido de la clave de acceso:")
    for nombre, valor in partes.items():
        print(f"  {nombre:<14} {valor}")

    # 3. Consultar el web service y medir el tiempo
    print("\nConsultando el web service del SRI...")
    inicio = time.perf_counter()
    respuesta = httpx.post(
        URL_WEB_SERVICE,
        content=construir_sobre_soap(clave).encode("utf-8"),
        headers={"Content-Type": "text/xml; charset=utf-8"},
        timeout=30,
    )
    duracion = time.perf_counter() - inicio
    print(f"  HTTP {respuesta.status_code} en {duracion:.2f} s")
    respuesta.raise_for_status()

    # Guardar la respuesta completa tal cual llegó, para analizarla después
    CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)
    ruta_respuesta = CARPETA_SALIDA / f"{clave}_respuesta_soap.xml"
    ruta_respuesta.write_bytes(respuesta.content)

    # Leer la respuesta SOAP ignorando los namespaces con local-name()
    raiz = etree.fromstring(respuesta.content)
    autorizacion = raiz.find(".//{*}autorizacion")  # primer nodo <autorizacion>, si existe
    numero_comprobantes = texto(raiz, "//*[local-name()='numeroComprobantes']")
    estado = texto(autorizacion, "*[local-name()='estado']")
    print(f"  Comprobantes encontrados: {numero_comprobantes}")
    print(f"  Estado: {estado}")

    if estado != "AUTORIZADO":
        # Mensaje e información adicional que explica el rechazo
        mensaje = " — ".join(
            parte
            for parte in (
                texto(autorizacion, ".//*[local-name()='mensaje']/*[local-name()='mensaje']"),
                texto(autorizacion, ".//*[local-name()='informacionAdicional']"),
            )
            if parte != "-"
        )
        print(f"  Mensaje: {mensaje or '-'}")
        print(f"  Respuesta guardada en: {ruta_respuesta}")
        return estado, duracion, mensaje

    print(f"  Fecha de autorización: {texto(autorizacion, "*[local-name()='fechaAutorizacion']")}")

    # 4. El comprobante viene como texto (CDATA) dentro de <comprobante>: se vuelve a parsear
    xml_comprobante = texto(autorizacion, "*[local-name()='comprobante']")
    ruta_xml = CARPETA_SALIDA / f"{clave}.xml"
    ruta_xml.write_text(xml_comprobante, encoding="utf-8")
    comprobante = etree.fromstring(xml_comprobante.encode("utf-8"))

    print("\nDatos leídos del XML:")
    print(f"  Emisor:       {texto(comprobante, '//infoTributaria/razonSocial')}")
    print(f"  RUC emisor:   {texto(comprobante, '//infoTributaria/ruc')}")
    print(f"  Comprador:    {texto(comprobante, '//razonSocialComprador')}")
    print(f"  Fecha:        {texto(comprobante, '//fechaEmision')}")
    print(f"  Subtotal:     {texto(comprobante, '//totalSinImpuestos')}")
    # Suma del valor de todos los impuestos con código 2 (IVA)
    iva = comprobante.xpath("sum(//totalConImpuestos/totalImpuesto[codigo='2']/valor)")
    print(f"  IVA:          {float(iva):.2f}")
    print(f"  Total:        {texto(comprobante, '//importeTotal')}")
    print(f"\nXML guardado en: {ruta_xml}")
    return estado, duracion, ""


if __name__ == "__main__":
    sys.exit(main())
