"""Motor local para descargar comprobantes electrónicos recibidos del SRI (Ecuador).

Arquitectura hexagonal (puertos y adaptadores):
- ``domain``: reglas del negocio puras (clave de acceso, comprobante). No depende de nada externo.
- ``application``: casos de uso y puertos (interfaces) que el dominio necesita del exterior.
- ``infrastructure``: adaptadores concretos (portal SRI con Playwright, web service SOAP, SQLite).
- ``interfaces``: puntos de entrada (línea de comandos; más adelante, app de escritorio).
"""

__version__ = "0.1.0"
