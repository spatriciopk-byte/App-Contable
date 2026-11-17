"""Pruebas unitarias del almacén de XML: ruta por mes, XML válido o corrupto y STORAGE_ERROR."""

import os
from pathlib import Path

import pytest
from lxml import etree

from sri_descargas.domain.authorization_errors import InvalidVoucherXmlError
from sri_descargas.domain.authorization_response import AuthorizationResponse
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.existing_xml_state_enum import ExistingXmlState
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.infrastructure.filesystem.output_layout import OutputLayout
from sri_descargas.infrastructure.filesystem.xml_voucher_store import XmlVoucherStore
from sri_descargas.infrastructure.sri_web_service.soap_authorization_client import parse_response
from tests.unit.soap_fixtures import KEYS, load_soap

_RUC = "1790012345001"
_KEY = KEYS["autorizado_v110"]
_OTHER_KEY = KEYS["autorizado_v210"]


def _response(fixture: str = "autorizado_factura_1.1.0.xml") -> AuthorizationResponse:
    return parse_response(load_soap(fixture).encode())


def _store(tmp_path: Path) -> XmlVoucherStore:
    return XmlVoucherStore(OutputLayout(tmp_path))


def _xml_dir(tmp_path: Path, month: str = "2026-10") -> Path:
    return tmp_path / _RUC / month / "xml"


def test_the_xml_is_saved_in_the_issue_month_folder_of_the_client(tmp_path: Path) -> None:
    path = _store(tmp_path).save(_RUC, _KEY, _response())

    assert path == _xml_dir(tmp_path) / f"{_KEY}.xml"
    assert path.is_file()


def test_each_key_goes_to_the_month_its_own_digits_indicate(tmp_path: Path) -> None:
    other = _response("autorizado_factura_2.1.0.xml")

    first = _store(tmp_path).save(_RUC, _KEY, _response())
    second = _store(tmp_path).save(_RUC, _OTHER_KEY, other)

    assert first.parent == second.parent == _xml_dir(tmp_path, "2026-10")


def test_the_file_holds_the_full_authorization_with_the_voucher_inside(tmp_path: Path) -> None:
    response = _response()

    path = _store(tmp_path).save(_RUC, _KEY, response)

    root = etree.parse(str(path)).getroot()
    assert root.tag == "autorizacion"
    assert [root.findtext(tag) for tag in ("estado", "numeroAutorizacion")] == [
        "AUTORIZADO",
        response.authorization_number,
    ]
    assert root.findtext("fechaAutorizacion") == response.authorization_date
    assert root.findtext("ambiente") == response.environment
    voucher = etree.fromstring((root.findtext("comprobante") or "").encode())
    assert voucher.tag == "factura"
    assert voucher.findtext("infoTributaria/claveAcceso") == _KEY


def test_the_file_is_utf_8_with_declaration(tmp_path: Path) -> None:
    path = _store(tmp_path).save(_RUC, _KEY, _response())

    assert path.read_bytes().startswith(b"<?xml")
    assert "PRODUCCIÓN" in path.read_text(encoding="utf-8")


def test_saving_again_replaces_the_file_and_leaves_no_temporary_files(tmp_path: Path) -> None:
    store = _store(tmp_path)

    store.save(_RUC, _KEY, _response())
    path = store.save(_RUC, _KEY, _response())

    assert sorted(p.name for p in path.parent.iterdir()) == [f"{_KEY}.xml"]


def test_a_write_failure_is_a_storage_error_and_leaves_no_partial_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def failing_replace(source: object, target: object) -> None:
        raise OSError("disco lleno")

    monkeypatch.setattr(os, "replace", failing_replace)

    with pytest.raises(JobFailedError) as error:
        _store(tmp_path).save(_RUC, _KEY, _response())

    assert error.value.code is ErrorCode.STORAGE_ERROR
    assert "XML" in error.value.message
    assert list(_xml_dir(tmp_path).iterdir()) == []


def test_a_folder_that_cannot_be_created_is_a_storage_error(tmp_path: Path) -> None:
    (tmp_path / _RUC).write_text("no soy una carpeta", encoding="utf-8")

    with pytest.raises(JobFailedError) as error:
        _store(tmp_path).save(_RUC, _KEY, _response())

    assert error.value.code is ErrorCode.STORAGE_ERROR


def test_the_storage_error_message_does_not_expose_the_identification(tmp_path: Path) -> None:
    (tmp_path / _RUC).write_text("x", encoding="utf-8")

    with pytest.raises(JobFailedError) as error:
        _store(tmp_path).save(_RUC, _KEY, _response())

    assert _RUC not in error.value.message


def test_a_voucher_that_is_not_well_formed_xml_is_rejected_and_nothing_is_written(
    tmp_path: Path,
) -> None:
    broken = AuthorizationResponse("AUTORIZADO", "1", "2026-10-21", "PRODUCCIÓN", "<factura>", ())

    with pytest.raises(InvalidVoucherXmlError):
        _store(tmp_path).save(_RUC, _KEY, broken)

    assert not (tmp_path / _RUC).exists()


def test_a_response_without_a_voucher_is_rejected(tmp_path: Path) -> None:
    empty = AuthorizationResponse("AUTORIZADO", "1", None, None, None, ())

    with pytest.raises(InvalidVoucherXmlError):
        _store(tmp_path).save(_RUC, _KEY, empty)


def test_an_identification_that_could_leave_the_folder_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="dígitos"):
        _store(tmp_path).save("../fuera", _KEY, _response())


def test_a_key_without_a_saved_xml_is_absent(tmp_path: Path) -> None:
    assert _store(tmp_path).existing_state(_RUC, _KEY) is ExistingXmlState.ABSENT


def test_a_saved_authorized_xml_is_valid(tmp_path: Path) -> None:
    store = _store(tmp_path)
    store.save(_RUC, _KEY, _response())

    assert store.existing_state(_RUC, _KEY) is ExistingXmlState.VALID


@pytest.mark.parametrize(
    "content",
    [
        "",
        "no es xml",
        "<autorizacion><estado>AUTORIZADO</estado></autorizacion>",
        "<autorizacion><estado>NO AUTORIZADO</estado>"
        "<comprobante>&lt;factura/&gt;</comprobante></autorizacion>",
        "<otra><estado>AUTORIZADO</estado></otra>",
        '<?xml version="1.0"?><!DOCTYPE x [<!ENTITY e SYSTEM "file:///etc/passwd">]>'
        "<autorizacion>&e;</autorizacion>",
    ],
)
def test_a_corrupt_or_unauthorized_existing_xml_is_invalid(tmp_path: Path, content: str) -> None:
    folder = _xml_dir(tmp_path)
    folder.mkdir(parents=True)
    (folder / f"{_KEY}.xml").write_text(content, encoding="utf-8")

    assert _store(tmp_path).existing_state(_RUC, _KEY) is ExistingXmlState.INVALID


def test_an_existing_xml_of_another_access_key_is_invalid(tmp_path: Path) -> None:
    store = _store(tmp_path)
    saved = store.save(_RUC, _OTHER_KEY, _response("autorizado_factura_2.1.0.xml"))
    (saved.parent / f"{_KEY}.xml").write_bytes(saved.read_bytes())

    assert store.existing_state(_RUC, _KEY) is ExistingXmlState.INVALID
    assert store.existing_state(_RUC, _OTHER_KEY) is ExistingXmlState.VALID


def test_a_voucher_with_its_own_cdata_section_is_still_saved_and_read_back(
    tmp_path: Path,
) -> None:
    voucher = (
        f"<factura><infoTributaria><claveAcceso>{_KEY}</claveAcceso></infoTributaria>"
        "<infoAdicional><![CDATA[dato]]></infoAdicional></factura>"
    )
    response = AuthorizationResponse("AUTORIZADO", "1", "2026-10-21", "PRODUCCIÓN", voucher, ())
    store = _store(tmp_path)

    path = store.save(_RUC, _KEY, response)

    assert etree.parse(str(path)).getroot().findtext("comprobante") == voucher
    assert store.existing_state(_RUC, _KEY) is ExistingXmlState.VALID
