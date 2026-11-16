"""Pruebas unitarias del punto de entrada ``python -m sri_descargas``."""

import pytest

from sri_descargas import __main__ as punto_de_entrada
from sri_descargas import __version__
from sri_descargas.__main__ import main
from sri_descargas.infrastructure.config.app_settings import (
    HOST_ENV_VARIABLE,
    PORT_ENV_VARIABLE,
    AppSettings,
)
from sri_descargas.interfaces.api.server import ServerStartError


def test_main_con_version_muestra_la_version_instalada(
    capsys: pytest.CaptureFixture[str],
) -> None:
    codigo = main(["--version"])

    assert codigo == 0
    assert capsys.readouterr().out.strip() == f"sri_descargas {__version__}"


@pytest.mark.tc("TC-018")
def test_main_sin_argumentos_arranca_el_servidor_con_el_puerto_por_defecto(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    arrancados: list[AppSettings] = []
    monkeypatch.setattr(punto_de_entrada, "run_server", arrancados.append)
    monkeypatch.delenv("SRI_DESCARGAS_PORT", raising=False)

    codigo = main([])

    assert codigo == 0
    assert arrancados == [AppSettings(port=8765)]


@pytest.mark.tc("TC-019")
def test_main_con_port_arranca_el_servidor_en_ese_puerto(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    arrancados: list[AppSettings] = []
    monkeypatch.setattr(punto_de_entrada, "run_server", arrancados.append)

    main(["--port", "9100"])

    assert arrancados == [AppSettings(port=9100)]


@pytest.mark.tc("TC-019")
def test_main_con_puerto_invalido_muestra_el_error_en_espanol_y_devuelve_1(
    capsys: pytest.CaptureFixture[str],
) -> None:
    codigo = main(["--port", "abc"])

    assert codigo == 1
    assert "entre 1 y 65535" in capsys.readouterr().err


@pytest.mark.tc("TC-020")
def test_main_con_puerto_ocupado_muestra_el_error_y_devuelve_1(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def puerto_ocupado(settings: AppSettings) -> None:
        raise ServerStartError("El puerto 8765 ya está en uso en 127.0.0.1.")

    monkeypatch.setattr(punto_de_entrada, "run_server", puerto_ocupado)

    codigo = main([])

    assert codigo == 1
    assert "ya está en uso" in capsys.readouterr().err


@pytest.mark.tc("WI-002/TC-008", "WI-002/TC-017")
@pytest.mark.parametrize("host", ["", "0.0.0.0", "192.168.1.20"])
def test_main_con_host_invalido_devuelve_1_nombrando_la_variable_y_no_arranca(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], host: str
) -> None:
    arrancados: list[AppSettings] = []
    monkeypatch.setattr(punto_de_entrada, "run_server", arrancados.append)
    monkeypatch.setenv(HOST_ENV_VARIABLE, host)

    codigo = main([])

    assert codigo == 1
    assert HOST_ENV_VARIABLE in capsys.readouterr().err
    assert arrancados == []


@pytest.mark.tc("WI-002/TC-006")
def test_main_con_puerto_invalido_en_el_entorno_devuelve_1_nombrando_la_variable(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(punto_de_entrada, "run_server", lambda settings: None)
    monkeypatch.setenv(PORT_ENV_VARIABLE, "70000")

    codigo = main([])

    assert codigo == 1
    assert PORT_ENV_VARIABLE in capsys.readouterr().err
