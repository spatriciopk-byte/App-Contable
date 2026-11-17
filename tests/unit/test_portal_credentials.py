"""Pruebas unitarias de las credenciales del portal: la clave no se filtra por ningún camino."""

import copy
import logging
import pickle

import pytest

from sri_descargas.domain.portal_credentials import PortalCredentials

_PASSWORD = "Cl4ve-F1ctic1a"  # pragma: allowlist secret
_RUC = "1790012345001"


def _credentials() -> PortalCredentials:
    return PortalCredentials(identification=_RUC, password=_PASSWORD)


def test_keeps_the_identification_and_the_password_in_memory() -> None:
    credentials = _credentials()

    assert credentials.identification == _RUC
    assert credentials.password == _PASSWORD


def test_the_password_does_not_appear_in_repr_str_or_format() -> None:
    credentials = _credentials()

    for text in (repr(credentials), str(credentials), f"{credentials}", f"{credentials!r}"):
        assert _PASSWORD not in text


def test_the_identification_is_masked_in_text() -> None:
    text = repr(_credentials())

    assert "17xxxxxxxx001" in text
    assert _RUC not in text


def test_the_password_does_not_reach_the_logs(caplog: pytest.LogCaptureFixture) -> None:
    credentials = _credentials()

    with caplog.at_level(logging.DEBUG):
        logging.getLogger("prueba").info("credenciales %s y %r", credentials, credentials)

    assert _PASSWORD not in caplog.text
    assert _RUC not in caplog.text


def test_the_credentials_cannot_be_serialized_or_copied() -> None:
    credentials = _credentials()

    with pytest.raises(TypeError):
        pickle.dumps(credentials)
    with pytest.raises(TypeError):
        copy.deepcopy(credentials)


def test_the_credentials_are_immutable() -> None:
    with pytest.raises(AttributeError):
        _credentials().password = "otra"  # type: ignore[misc]


def test_equal_credentials_are_equal_without_exposing_the_password() -> None:
    assert _credentials() == _credentials()
    assert _credentials() != PortalCredentials(identification=_RUC, password="otra")
