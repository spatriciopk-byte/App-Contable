"""Pruebas de integración del arranque: solo 127.0.0.1, puerto configurable y puerto ocupado."""

import socket
from pathlib import Path
from typing import Any

import pytest
import uvicorn

from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.domain.enums.runner_kind_enum import RunnerKind
from sri_descargas.infrastructure.config.app_settings import AppSettings
from sri_descargas.interfaces.api import server
from sri_descargas.interfaces.api.server import ServerStartError, ensure_port_available, run_server

pytestmark = pytest.mark.integration


def _settings(port: int) -> AppSettings:
    return AppSettings(
        host="127.0.0.1",
        port=port,
        allowlist_file=Path("config") / "allowlist.dev.toml",
        output_dir=Path("salida"),
        logs_dir=Path("bitacora"),
        profiles_dir=Path("perfiles"),
        runner=RunnerKind.SIMULATED,
        listing_max_bytes=5_242_880,
    )


def _puerto_libre() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as candidato:
        candidato.bind(("127.0.0.1", 0))
        return int(candidato.getsockname()[1])


@pytest.mark.tc("TC-001", "TC-018")
def test_run_server_escucha_solo_en_127_0_0_1_en_el_puerto_configurado(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    llamadas: list[dict[str, Any]] = []

    def uvicorn_simulado(app: object, **opciones: Any) -> None:
        llamadas.append(opciones)

    monkeypatch.setattr(uvicorn, "run", uvicorn_simulado)
    puerto = _puerto_libre()

    run_server(_settings(puerto), Allowlist())

    assert llamadas == [{"host": "127.0.0.1", "port": puerto}]


@pytest.mark.tc("TC-020")
def test_ensure_port_available_con_puerto_libre_no_lanza_error() -> None:
    ensure_port_available("127.0.0.1", _puerto_libre())


@pytest.mark.tc("TC-020")
def test_ensure_port_available_con_puerto_ocupado_lanza_error_en_espanol() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as ocupante:
        ocupante.bind(("127.0.0.1", 0))
        ocupante.listen()
        puerto = int(ocupante.getsockname()[1])

        with pytest.raises(ServerStartError, match=f"El puerto {puerto} ya está en uso"):
            ensure_port_available("127.0.0.1", puerto)


@pytest.mark.tc("TC-020")
def test_run_server_con_puerto_ocupado_no_arranca_uvicorn(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    arrancado: list[bool] = []
    monkeypatch.setattr(server.uvicorn, "run", lambda *args, **kwargs: arrancado.append(True))

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as ocupante:
        ocupante.bind(("127.0.0.1", 0))
        ocupante.listen()
        puerto = int(ocupante.getsockname()[1])

        with pytest.raises(ServerStartError):
            run_server(_settings(puerto), Allowlist())

    assert arrancado == []
