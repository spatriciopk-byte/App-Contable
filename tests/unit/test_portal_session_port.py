"""Pruebas unitarias del puerto PortalSession: cualquier consulta del portal lo usa igual."""

from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager

import pytest

from sri_descargas.application.ports.job_runner import ProgressReporter
from sri_descargas.application.ports.portal_session import PortalSession
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.portal_credentials import PortalCredentials

_CREDENTIALS = PortalCredentials("1790012345001", "x")  # pragma: allowlist secret


class _FakeSession:
    """Sesión de prueba que entrega una página de texto y registra su cierre."""

    def __init__(self, fail_with: ErrorCode | None = None) -> None:
        """Puede simular un fallo al abrir la sesión."""
        self.closed = False
        self._fail_with = fail_with

    def open(
        self, credentials: PortalCredentials, reporter: ProgressReporter
    ) -> AbstractContextManager[str]:
        return self._session()

    @contextmanager
    def _session(self) -> Iterator[str]:
        if self._fail_with is not None:
            raise JobFailedError(self._fail_with, "Fallo simulado.")
        try:
            yield "pagina-autenticada"
        finally:
            self.closed = True


def _list_vouchers(session: PortalSession[str]) -> str:
    """Consulta genérica del portal: usa la sesión sin conocer su implementación."""
    with session.open(_CREDENTIALS, reporter=None) as page:  # type: ignore[arg-type]
        return f"listado con {page}"


def test_any_portal_query_uses_the_session_without_knowing_the_adapter() -> None:
    session = _FakeSession()

    assert _list_vouchers(session) == "listado con pagina-autenticada"


def test_the_session_is_released_when_the_query_ends() -> None:
    session = _FakeSession()

    _list_vouchers(session)

    assert session.closed


def test_the_session_is_released_when_the_query_fails() -> None:
    session = _FakeSession()

    with pytest.raises(RuntimeError), session.open(_CREDENTIALS, reporter=None) as _:  # type: ignore[arg-type]
        raise RuntimeError("falla la consulta")

    assert session.closed


def test_the_session_reports_the_documented_failures_as_job_errors() -> None:
    session = _FakeSession(ErrorCode.SRI_CREDENTIALS_REJECTED)

    with pytest.raises(JobFailedError) as error:
        _list_vouchers(session)

    assert error.value.code is ErrorCode.SRI_CREDENTIALS_REJECTED
