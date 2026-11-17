"""Pruebas unitarias del punto de entrada ``python -m sri_descargas``."""

from pathlib import Path

import pytest

from sri_descargas import __main__ as punto_de_entrada
from sri_descargas import __version__
from sri_descargas.__main__ import main
from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.infrastructure.config.app_settings import (
    ALLOWLIST_ENV_VARIABLE,
    HOST_ENV_VARIABLE,
    LOGS_DIR_ENV_VARIABLE,
    OUTPUT_DIR_ENV_VARIABLE,
    PORT_ENV_VARIABLE,
    PROFILES_DIR_ENV_VARIABLE,
    AppSettings,
)
from sri_descargas.interfaces.api.server import ServerStartError


@pytest.fixture(autouse=True)
def isolated_folders(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Dirige las carpetas de destino y de logs a ``tmp_path``: ninguna prueba toca Documentos."""
    monkeypatch.setenv(OUTPUT_DIR_ENV_VARIABLE, str(tmp_path / "salida"))
    monkeypatch.setenv(LOGS_DIR_ENV_VARIABLE, str(tmp_path / "bitacora"))
    monkeypatch.setenv(PROFILES_DIR_ENV_VARIABLE, str(tmp_path / "perfiles"))


def _dev_value(name: str) -> str:
    """Lee un valor de ``.env.dev``, la fuente de los valores por defecto del ambiente dev."""
    for line in Path(".env.dev").read_text(encoding="utf-8").splitlines():
        if line.startswith(f"{name}="):
            return line.split("=", 1)[1]
    raise AssertionError(name)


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
    monkeypatch.setattr(
        punto_de_entrada, "run_server", lambda settings, allowlist: arrancados.append(settings)
    )
    monkeypatch.delenv("SRI_DESCARGAS_PORT", raising=False)

    codigo = main([])

    assert codigo == 0
    assert [(valores.host, valores.port) for valores in arrancados] == [
        (_dev_value("SRI_DESCARGAS_HOST"), int(_dev_value("SRI_DESCARGAS_PORT")))
    ]


@pytest.mark.tc("TC-019")
def test_main_con_port_arranca_el_servidor_en_ese_puerto(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    arrancados: list[AppSettings] = []
    monkeypatch.setattr(
        punto_de_entrada, "run_server", lambda settings, allowlist: arrancados.append(settings)
    )

    main(["--port", "9100"])

    assert [valores.port for valores in arrancados] == [9100]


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
    def puerto_ocupado(settings: AppSettings, allowlist: Allowlist) -> None:
        raise ServerStartError("El puerto 8765 ya está en uso en 127.0.0.1.")

    monkeypatch.setattr(punto_de_entrada, "run_server", puerto_ocupado)

    codigo = main([])

    assert codigo == 1
    assert "ya está en uso" in capsys.readouterr().err


@pytest.mark.tc("WI-002/TC-008", "WI-003/TC-022")
@pytest.mark.parametrize("host", ["", "0.0.0.0", "192.168.1.20"])
def test_main_con_host_invalido_devuelve_1_nombrando_la_variable_y_no_arranca(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], host: str
) -> None:
    arrancados: list[AppSettings] = []
    monkeypatch.setattr(
        punto_de_entrada, "run_server", lambda settings, allowlist: arrancados.append(settings)
    )
    monkeypatch.setenv(HOST_ENV_VARIABLE, host)

    codigo = main([])

    assert codigo == 1
    assert HOST_ENV_VARIABLE in capsys.readouterr().err
    assert arrancados == []


@pytest.mark.tc("WI-002/TC-006")
def test_main_con_puerto_invalido_en_el_entorno_devuelve_1_nombrando_la_variable(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(punto_de_entrada, "run_server", lambda settings, allowlist: None)
    monkeypatch.setenv(PORT_ENV_VARIABLE, "70000")

    codigo = main([])

    assert codigo == 1
    assert PORT_ENV_VARIABLE in capsys.readouterr().err


def _write_allowlist(folder: Path, hosts: str = '["127.0.0.1", "localhost"]') -> Path:
    path = folder / "allowlist.toml"
    path.write_text(
        "[cors]\nallowed_origins = []\n"
        f"[inbound]\nallowed_hosts = {hosts}\n"
        '[outbound]\nallowed_domains = ["cel.sri.gob.ec"]\n',
        encoding="utf-8",
    )
    return path


@pytest.fixture
def started(monkeypatch: pytest.MonkeyPatch) -> list[tuple[AppSettings, Allowlist]]:
    """Reemplaza ``run_server`` y devuelve los arranques registrados."""
    calls: list[tuple[AppSettings, Allowlist]] = []
    monkeypatch.setattr(
        punto_de_entrada,
        "run_server",
        lambda settings, allowlist: calls.append((settings, allowlist)),
    )
    return calls


@pytest.mark.tc("WI-003/TC-021")
def test_main_arranca_si_el_host_de_escucha_figura_en_la_lista(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, started: list[tuple[AppSettings, Allowlist]]
) -> None:
    monkeypatch.setenv(ALLOWLIST_ENV_VARIABLE, str(_write_allowlist(tmp_path)))
    monkeypatch.setenv(HOST_ENV_VARIABLE, "localhost")

    codigo = main([])

    assert codigo == 0
    assert started[0][0].host == "localhost"
    assert started[0][1].allowed_domains == ("cel.sri.gob.ec",)


@pytest.mark.tc("WI-003/TC-022")
def test_main_con_host_de_escucha_fuera_de_la_lista_devuelve_1_nombrando_variable_y_lista(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    started: list[tuple[AppSettings, Allowlist]],
) -> None:
    monkeypatch.setenv(ALLOWLIST_ENV_VARIABLE, str(_write_allowlist(tmp_path)))
    monkeypatch.setenv(HOST_ENV_VARIABLE, "::1")

    codigo = main([])

    error = capsys.readouterr().err
    assert codigo == 1
    assert HOST_ENV_VARIABLE in error
    assert "[inbound] allowed_hosts" in error
    assert started == []


@pytest.mark.tc("WI-003/TC-023")
def test_main_permite_un_host_no_local_solo_si_el_operador_lo_agrego_a_la_lista(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    started: list[tuple[AppSettings, Allowlist]],
) -> None:
    monkeypatch.setenv(HOST_ENV_VARIABLE, "192.168.1.20")
    listed = _write_allowlist(tmp_path, '["127.0.0.1", "192.168.1.20"]')
    monkeypatch.setenv(ALLOWLIST_ENV_VARIABLE, str(listed))

    assert main([]) == 0
    assert len(started) == 1

    monkeypatch.setenv(ALLOWLIST_ENV_VARIABLE, str(_write_allowlist(tmp_path)))

    assert main([]) == 1
    assert HOST_ENV_VARIABLE in capsys.readouterr().err
    assert len(started) == 1


@pytest.mark.tc("WI-003/TC-012", "WI-003/TC-013", "WI-003/TC-014", "WI-003/TC-015")
@pytest.mark.parametrize(
    ("content", "expected"),
    [
        ("[cors", "no es un TOML válido"),
        (
            '[cors]\nallowed_origins = ["*"]\n[inbound]\nallowed_hosts = []\n'
            "[outbound]\nallowed_domains = []\n",
            "[cors] allowed_origins",
        ),
        (
            '[cors]\nallowed_origins = [""]\n[inbound]\nallowed_hosts = []\n'
            "[outbound]\nallowed_domains = []\n",
            "[cors] allowed_origins",
        ),
        ("[cors]\nallowed_origins = []\n", "[inbound]"),
    ],
)
def test_main_con_lista_blanca_invalida_devuelve_1_sin_iniciar_el_servidor(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    started: list[tuple[AppSettings, Allowlist]],
    content: str,
    expected: str,
) -> None:
    path = tmp_path / "allowlist.toml"
    path.write_text(content, encoding="utf-8")
    monkeypatch.setenv(ALLOWLIST_ENV_VARIABLE, str(path))

    codigo = main([])

    assert codigo == 1
    assert expected in capsys.readouterr().err
    assert started == []


@pytest.mark.tc("WI-003/TC-012", "TC-031")
def test_main_con_archivo_de_lista_blanca_ausente_devuelve_1(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    started: list[tuple[AppSettings, Allowlist]],
) -> None:
    monkeypatch.setenv(ALLOWLIST_ENV_VARIABLE, str(tmp_path / "no-existe.toml"))

    assert main([]) == 1
    assert "No se encontró el archivo de lista blanca" in capsys.readouterr().err
    assert started == []


@pytest.mark.tc("US-002/TC-046")
def test_main_con_carpetas_por_argumento_prevalecen_sobre_el_entorno(
    tmp_path: Path, started: list[tuple[AppSettings, Allowlist]]
) -> None:
    output, logs = tmp_path / "arg-salida", tmp_path / "arg-logs"

    codigo = main(["--output-dir", str(output), "--logs-dir", str(logs)])

    assert codigo == 0
    assert (started[0][0].output_dir, started[0][0].logs_dir) == (output, logs)
    assert output.is_dir()
    assert logs.is_dir()


@pytest.mark.tc("US-002/TC-047")
def test_main_crea_las_carpetas_que_no_existen(
    tmp_path: Path, started: list[tuple[AppSettings, Allowlist]]
) -> None:
    assert not (tmp_path / "salida").exists()

    codigo = main([])

    assert codigo == 0
    assert (tmp_path / "salida").is_dir()
    assert (tmp_path / "bitacora").is_dir()
    assert len(started) == 1


@pytest.mark.tc("US-002/TC-048")
@pytest.mark.parametrize(
    ("argument", "variable"),
    [
        ("--output-dir", "SRI_DESCARGAS_OUTPUT_DIR"),
        ("--logs-dir", "SRI_DESCARGAS_LOGS_DIR"),
        ("--profiles-dir", "SRI_DESCARGAS_PROFILES_DIR"),
    ],
)
def test_main_con_carpeta_no_escribible_devuelve_1_sin_arrancar_el_servidor(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    started: list[tuple[AppSettings, Allowlist]],
    argument: str,
    variable: str,
) -> None:
    blocker = tmp_path / "archivo.txt"
    blocker.write_text("no es una carpeta", encoding="utf-8")
    target = blocker / "sub"

    codigo = main([argument, str(target)])

    error = capsys.readouterr().err
    assert codigo == 1
    assert str(target) in error
    assert variable in error
    assert argument in error
    assert started == []
