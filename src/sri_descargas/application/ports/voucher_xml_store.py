"""Puerto VoucherXmlStore: guarda y revisa el XML autorizado de cada clave, sin conocer el disco."""

from pathlib import Path
from typing import Protocol

from sri_descargas.domain.authorization_response import AuthorizationResponse
from sri_descargas.domain.enums.existing_xml_state_enum import ExistingXmlState


class VoucherXmlStore(Protocol):
    """Conserva el XML autorizado de cada comprobante en la carpeta del mes de su emisión."""

    def save(self, identification: str, access_key: str, response: AuthorizationResponse) -> Path:
        """Guarda la autorización completa, con el comprobante dentro, en el mes de la clave.

        Args:
            identification: Identificación del cliente.
            access_key: Clave de acceso; sus dígitos 1 a 8 fijan el mes de emisión.
            response: Autorización ``AUTORIZADO`` que devolvió el SRI.

        Returns:
            La ruta del XML guardado.

        Raises:
            InvalidVoucherXmlError: Si el comprobante falta o no es un XML bien formado.
            JobFailedError: ``STORAGE_ERROR`` si el disco no permite escribir.
        """
        ...

    def existing_state(self, identification: str, access_key: str) -> ExistingXmlState:
        """Indica si ya hay un XML de la clave y si es una autorización válida.

        Returns:
            ``ABSENT`` si no existe, ``VALID`` si es una autorización ``AUTORIZADO`` de esa
            clave con su comprobante, o ``INVALID`` si existe pero no sirve (hay que descargarlo
            de nuevo).
        """
        ...
