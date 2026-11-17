"""Pruebas unitarias de la clasificación: AUTORIZADO, NO_AUTORIZADO, mensaje 80 y sin resultados."""

from datetime import date

import pytest

from sri_descargas.domain.authorization_response import AuthorizationResponse
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.enums.missing_reason_enum import MissingReason
from sri_descargas.domain.job_models import SriMessage
from sri_descargas.domain.voucher_classification import (
    CLASSIFICATION_RULES,
    classify_authorization,
)
from sri_descargas.infrastructure.sri_web_service.soap_authorization_client import parse_response
from tests.unit.access_key_support import make_access_key
from tests.unit.soap_fixtures import KEYS, load_soap

_VOUCHER = "<factura/>"
_MESSAGE_80 = SriMessage(
    "80", "ERROR EN LA ESTRUCTURA DE LA CLAVE DE ACCESO", "Fecha fuera de rango"
)


def _response(
    status: str | None, voucher: str | None = _VOUCHER, *messages: SriMessage
) -> AuthorizationResponse:
    return AuthorizationResponse(status, None, None, None, voucher, tuple(messages))


@pytest.mark.parametrize(
    "fixture", ["autorizado_factura_1.1.0.xml", "autorizado_factura_2.1.0.xml"]
)
def test_an_authorized_response_is_downloaded(fixture: str) -> None:
    result = classify_authorization(parse_response(load_soap(fixture).encode()))

    assert result.downloaded
    assert (result.status, result.reason, result.sri_message) == (None, None, None)


def test_a_not_authorized_response_keeps_the_sri_status_and_message() -> None:
    result = classify_authorization(parse_response(load_soap("no_autorizado.xml").encode()))

    assert not result.downloaded
    assert result.status is KeyFinalStatus.NOT_AUTHORIZED
    assert result.reason == "NO AUTORIZADO"
    assert result.sri_message == SriMessage(
        "39", "FIRMA INVALIDA", "La firma del comprobante no es valida"
    )


def test_a_rejection_with_message_80_is_missing_because_it_is_out_of_range() -> None:
    result = classify_authorization(
        parse_response(load_soap("rechazada_fecha_fuera_de_rango.xml").encode())
    )

    assert result.status is KeyFinalStatus.MISSING
    assert result.reason == MissingReason.OUT_OF_RANGE.value == "FUERA_DE_RANGO"
    assert result.sri_message is not None
    assert (result.sri_message.identifier, result.sri_message.additional_info) == (
        "80",
        "La fecha de emision esta fuera del rango permitido",
    )


def test_a_rejection_without_message_80_is_not_authorized() -> None:
    result = classify_authorization(
        _response("RECHAZADA", None, SriMessage("43", "CLAVE REPETIDA", None))
    )

    assert result.status is KeyFinalStatus.NOT_AUTHORIZED
    assert result.reason == "RECHAZADA"


def test_message_80_only_counts_when_the_status_is_rejected() -> None:
    result = classify_authorization(_response("NO AUTORIZADO", None, _MESSAGE_80))

    assert result.status is KeyFinalStatus.NOT_AUTHORIZED


def test_a_response_without_authorizations_is_missing_because_it_was_not_found() -> None:
    result = classify_authorization(parse_response(load_soap("sin_resultados.xml").encode()))

    assert result.status is KeyFinalStatus.MISSING
    assert result.reason == MissingReason.NOT_FOUND.value == "NO_ENCONTRADO"
    assert result.sri_message is None


@pytest.mark.parametrize("voucher", [None, "", "   "])
def test_an_authorized_response_without_a_voucher_is_missing_because_the_xml_is_invalid(
    voucher: str | None,
) -> None:
    result = classify_authorization(_response("AUTORIZADO", voucher))

    assert result.status is KeyFinalStatus.MISSING
    assert result.reason == MissingReason.INVALID_XML.value == "XML_INVALIDO"


def test_the_first_sri_message_is_kept_when_there_are_several() -> None:
    first, second = SriMessage("1", "uno", None), SriMessage("2", "dos", None)

    result = classify_authorization(_response("NO AUTORIZADO", None, first, second))

    assert result.sri_message == first


def test_the_rules_are_a_table_not_branches_and_do_not_depend_on_the_voucher_type() -> None:
    assert len(CLASSIFICATION_RULES) >= 4
    response = _response("NO AUTORIZADO", None, SriMessage("39", "FIRMA INVALIDA", None))

    results = {classify_authorization(response) for _ in ("01", "04", "07")}

    assert len(results) == 1


def test_a_not_downloaded_key_is_built_with_its_type_date_and_attempts() -> None:
    key = make_access_key(date(2026, 10, 20), voucher_type="04", sequence=9)
    result = classify_authorization(parse_response(load_soap("no_autorizado.xml").encode()))

    not_downloaded = result.to_not_downloaded(key, attempts=2)

    assert not_downloaded.access_key == key
    assert not_downloaded.voucher_type == "04"
    assert not_downloaded.issue_date == date(2026, 10, 20)
    assert not_downloaded.status is KeyFinalStatus.NOT_AUTHORIZED
    assert not_downloaded.reason == "NO AUTORIZADO"
    assert not_downloaded.sri_message == result.sri_message
    assert not_downloaded.attempts == 2


def test_a_downloaded_result_cannot_become_a_not_downloaded_key() -> None:
    result = classify_authorization(_response("AUTORIZADO"))

    with pytest.raises(ValueError, match="descargada"):
        result.to_not_downloaded(KEYS["autorizado_v110"], attempts=1)
