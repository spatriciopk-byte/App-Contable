"""Clasificación de la autorización del SRI en el resultado de una clave (FR-014, FR-020).

Las reglas se declaran en una tabla ordenada: la primera que aplica decide el resultado. Son las
mismas para cualquier tipo de comprobante, así que un tipo nuevo no exige tocar este módulo.
"""

from collections.abc import Callable
from dataclasses import dataclass

from sri_descargas.domain.access_key import issue_date, voucher_type_code
from sri_descargas.domain.authorization_response import AuthorizationResponse
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.enums.missing_reason_enum import MissingReason
from sri_descargas.domain.job_models import NotDownloadedKey, SriMessage

STATUS_AUTHORIZED = "AUTORIZADO"
STATUS_REJECTED = "RECHAZADA"
OUT_OF_RANGE_MESSAGE_ID = "80"


@dataclass(frozen=True)
class KeyClassification:
    """Resultado de una clave tras consultar al SRI.

    Attributes:
        downloaded: ``True`` si el SRI autorizó el comprobante y se puede guardar su XML.
        status: Estado final de la clave si no se descargó; ``None`` si se descargó.
        reason: Motivo de ``FALTANTE`` o estado del SRI de ``NO_AUTORIZADO``; ``None`` si no aplica.
        sri_message: Primer mensaje del SRI, si lo hay, para el resumen del trabajo.
    """

    downloaded: bool
    status: KeyFinalStatus | None
    reason: str | None
    sri_message: SriMessage | None

    def to_not_downloaded(self, access_key: str, attempts: int) -> NotDownloadedKey:
        """Arma la clave no descargada con su tipo y su fecha de emisión leídos de la clave.

        Raises:
            ValueError: Si la clave quedó descargada, o si no es una clave de 49 dígitos.
        """
        if self.downloaded or self.status is None:
            raise ValueError("Una clave descargada no puede registrarse como no descargada.")
        return NotDownloadedKey(
            access_key=access_key,
            voucher_type=voucher_type_code(access_key),
            issue_date=issue_date(access_key),
            status=self.status,
            reason=self.reason,
            sri_message=self.sri_message,
            attempts=attempts,
        )


@dataclass(frozen=True)
class ClassificationRule:
    """Una regla: si ``applies`` se cumple, ``classify`` produce el resultado."""

    applies: Callable[[AuthorizationResponse], bool]
    classify: Callable[[AuthorizationResponse], KeyClassification]


def _first_message(response: AuthorizationResponse) -> SriMessage | None:
    """Primer mensaje del SRI, o ``None`` si no hubo."""
    return response.messages[0] if response.messages else None


def _message_80(response: AuthorizationResponse) -> SriMessage | None:
    """Mensaje de identificador ``80`` (fecha fuera de rango), si el SRI lo devolvió."""
    return next((m for m in response.messages if m.identifier == OUT_OF_RANGE_MESSAGE_ID), None)


def _is_out_of_range(response: AuthorizationResponse) -> bool:
    return response.status == STATUS_REJECTED and _message_80(response) is not None


def _has_no_authorization(response: AuthorizationResponse) -> bool:
    return response.status is None


def _is_not_authorized(response: AuthorizationResponse) -> bool:
    return response.status != STATUS_AUTHORIZED


def _has_no_voucher(response: AuthorizationResponse) -> bool:
    return not (response.voucher_xml or "").strip()


def _always(response: AuthorizationResponse) -> bool:
    return True


def _missing(
    reason: MissingReason, message: SriMessage | None = None
) -> Callable[[AuthorizationResponse], KeyClassification]:
    """Resultado ``FALTANTE`` con un motivo fijo."""
    return lambda response: KeyClassification(
        False, KeyFinalStatus.MISSING, reason.value, message or _first_message(response)
    )


# Orden de aplicación: la primera regla que se cumple decide el resultado de la clave
CLASSIFICATION_RULES: tuple[ClassificationRule, ...] = (
    ClassificationRule(
        _is_out_of_range,
        lambda response: KeyClassification(
            False, KeyFinalStatus.MISSING, MissingReason.OUT_OF_RANGE.value, _message_80(response)
        ),
    ),
    ClassificationRule(_has_no_authorization, _missing(MissingReason.NOT_FOUND)),
    ClassificationRule(
        _is_not_authorized,
        lambda response: KeyClassification(
            False, KeyFinalStatus.NOT_AUTHORIZED, response.status, _first_message(response)
        ),
    ),
    ClassificationRule(_has_no_voucher, _missing(MissingReason.INVALID_XML)),
    ClassificationRule(_always, lambda response: KeyClassification(True, None, None, None)),
)


def classify_authorization(response: AuthorizationResponse) -> KeyClassification:
    """Clasifica la respuesta del SRI aplicando la primera regla que se cumple."""
    return next(rule.classify(response) for rule in CLASSIFICATION_RULES if rule.applies(response))
