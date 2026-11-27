"""Pruebas unitarias de la configuración: ambientes, precedencia, validación y variables."""

from pathlib import Path

import pytest

from sri_descargas.domain.enums.runner_kind_enum import RunnerKind
from sri_descargas.infrastructure.config import app_settings
from sri_descargas.infrastructure.config.app_settings import (
    ALLOWLIST_ENV_VARIABLE,
    ENVIRONMENT_VARIABLE,
    HOST_ENV_VARIABLE,
    LISTING_MAX_BYTES_ENV_VARIABLE,
    LOGS_DIR_ENV_VARIABLE,
    OUTPUT_DIR_ENV_VARIABLE,
    PORT_ENV_VARIABLE,
    PROFILES_DIR_ENV_VARIABLE,
    RUNNER_ENV_VARIABLE,
    AppSettings,
    SettingsError,
    load_app_settings,
    resolve_environment,
)

ALLOWLIST_PATH = "config/allowlist.dev.toml"


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Aísla cada prueba: ambiente ``dev`` en el entorno y carpeta sin archivos de ambiente."""
    monkeypatch.setenv(ENVIRONMENT_VARIABLE, "dev")
    for variable in (
        HOST_ENV_VARIABLE,
        PORT_ENV_VARIABLE,
        ALLOWLIST_ENV_VARIABLE,
        OUTPUT_DIR_ENV_VARIABLE,
        LOGS_DIR_ENV_VARIABLE,
        PROFILES_DIR_ENV_VARIABLE,
        RUNNER_ENV_VARIABLE,
        LISTING_MAX_BYTES_ENV_VARIABLE,
    ):
        monkeypatch.delenv(variable, raising=False)
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _write(folder: Path, name: str, content: str) -> None:
    (folder / name).write_text(content, encoding="utf-8")


def _environment_content(
    host: str = "localhost",
    port: str = "8800",
    allowlist: str = ALLOWLIST_PATH,
    output_dir: str = "salida",
    logs_dir: str = "bitacora",
    profiles_dir: str = "perfiles",
    runner: str = "simulado",
    listing_max_bytes: str = "5242880",
) -> str:
    lines = [
        f"{HOST_ENV_VARIABLE}={host}",
        f"{PORT_ENV_VARIABLE}={port}",
        f"{ALLOWLIST_ENV_VARIABLE}={allowlist}",
        f"{OUTPUT_DIR_ENV_VARIABLE}={output_dir}",
        f"{LOGS_DIR_ENV_VARIABLE}={logs_dir}",
        f"{PROFILES_DIR_ENV_VARIABLE}={profiles_dir}",
        f"{RUNNER_ENV_VARIABLE}={runner}",
        f"{LISTING_MAX_BYTES_ENV_VARIABLE}={listing_max_bytes}",
    ]
    return "\n".join(lines) + "\n"


def test_el_ambiente_se_toma_del_archivo_ambiente_si_no_esta_en_el_entorno(
    monkeypatch: pytest.MonkeyPatch, isolated_environment: Path
) -> None:
    monkeypatch.delenv(ENVIRONMENT_VARIABLE)
    _write(isolated_environment, ".env.dev", _environment_content(port="8800"))
    _write(isolated_environment, ".env.qa", _environment_content(port="8801"))
    _write(isolated_environment, "ambiente.env", f"{ENVIRONMENT_VARIABLE}=qa\n")

    assert load_app_settings().port == 8801


def test_el_entorno_del_proceso_prevalece_sobre_el_ambiente_del_archivo(
    monkeypatch: pytest.MonkeyPatch, isolated_environment: Path
) -> None:
    monkeypatch.setenv(ENVIRONMENT_VARIABLE, "dev")
    _write(isolated_environment, ".env.dev", _environment_content(port="8800"))
    _write(isolated_environment, ".env.qa", _environment_content(port="8801"))
    _write(isolated_environment, "ambiente.env", f"{ENVIRONMENT_VARIABLE}=qa\n")

    assert load_app_settings().port == 8800


@pytest.mark.parametrize("dotenv", [None, f"{ENVIRONMENT_VARIABLE}=\n", "OTRA=1\n"])
def test_ambiente_sin_definir_nombra_la_variable_donde_definirla_y_los_valores(
    monkeypatch: pytest.MonkeyPatch, isolated_environment: Path, dotenv: str | None
) -> None:
    monkeypatch.delenv(ENVIRONMENT_VARIABLE)
    _write(isolated_environment, ".env.dev", _environment_content())
    if dotenv is not None:
        _write(isolated_environment, "ambiente.env", dotenv)

    with pytest.raises(
        SettingsError,
        match=rf"Falta la variable {ENVIRONMENT_VARIABLE}.*\.env.*dev, qa, prod",
    ):
        load_app_settings()


def test_el_codigo_no_define_un_ambiente_por_defecto() -> None:
    assert not hasattr(app_settings, "DEFAULT_ENVIRONMENT")


@pytest.mark.tc("WI-003/TC-025")
@pytest.mark.parametrize(("environment", "port"), [("qa", 8801), ("prod", 8802)])
def test_la_variable_de_ambiente_elige_su_archivo(
    monkeypatch: pytest.MonkeyPatch, isolated_environment: Path, environment: str, port: int
) -> None:
    _write(isolated_environment, ".env.dev", _environment_content(port="8800"))
    _write(isolated_environment, ".env.qa", _environment_content(port="8801"))
    _write(isolated_environment, ".env.prod", _environment_content(port="8802"))
    monkeypatch.setenv(ENVIRONMENT_VARIABLE, environment.upper())

    assert load_app_settings().port == port


@pytest.mark.tc("WI-003/TC-026")
def test_ambiente_desconocido_nombra_la_variable_y_los_valores_validos(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(ENVIRONMENT_VARIABLE, "staging")

    with pytest.raises(
        SettingsError, match=f"{ENVIRONMENT_VARIABLE} debe ser uno de: dev, qa, prod"
    ):
        load_app_settings()


@pytest.mark.tc("WI-003/TC-026")
def test_archivo_de_ambiente_ausente_nombra_el_archivo(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ENVIRONMENT_VARIABLE, "qa")

    with pytest.raises(SettingsError, match=r"No se encontró el archivo de ambiente \.env\.qa"):
        load_app_settings()


@pytest.mark.tc("WI-003/TC-027")
@pytest.mark.parametrize(
    "missing",
    [
        HOST_ENV_VARIABLE,
        PORT_ENV_VARIABLE,
        ALLOWLIST_ENV_VARIABLE,
        OUTPUT_DIR_ENV_VARIABLE,
        LOGS_DIR_ENV_VARIABLE,
        PROFILES_DIR_ENV_VARIABLE,
        RUNNER_ENV_VARIABLE,
    ],
)
def test_variable_obligatoria_sin_definir_nombra_la_variable_y_el_archivo(
    isolated_environment: Path, missing: str
) -> None:
    content = "".join(
        line + "\n"
        for line in _environment_content().splitlines()
        if not line.startswith(f"{missing}=")
    )
    _write(isolated_environment, ".env.dev", content)

    with pytest.raises(SettingsError, match=f"Falta la variable {missing}.*\\.env\\.dev"):
        load_app_settings()


@pytest.mark.tc("WI-002/TC-002", "WI-003/TC-024")
def test_el_entorno_del_proceso_prevalece_sobre_el_archivo_de_ambiente(
    monkeypatch: pytest.MonkeyPatch, isolated_environment: Path
) -> None:
    _write(isolated_environment, ".env.dev", _environment_content(port="8800"))
    monkeypatch.setenv(PORT_ENV_VARIABLE, "9001")

    assert load_app_settings().port == 9001


@pytest.mark.tc("WI-002/TC-004")
def test_el_dotenv_local_prevalece_sobre_el_archivo_de_ambiente(
    isolated_environment: Path,
) -> None:
    _write(isolated_environment, ".env.dev", _environment_content(port="8800"))
    _write(isolated_environment, ".env", f"{PORT_ENV_VARIABLE}=7003\n")

    assert load_app_settings().port == 7003


@pytest.mark.tc("WI-002/TC-003")
def test_argumento_port_prevalece_sobre_entorno_y_archivos(
    monkeypatch: pytest.MonkeyPatch, isolated_environment: Path
) -> None:
    _write(isolated_environment, ".env.dev", _environment_content(port="8800"))
    _write(isolated_environment, ".env", f"{PORT_ENV_VARIABLE}=7003\n")
    monkeypatch.setenv(PORT_ENV_VARIABLE, "7002")

    assert load_app_settings("7001").port == 7001


@pytest.mark.tc("WI-002/TC-006", "TC-019")
@pytest.mark.parametrize("valor", ["abc", "", "80.5", "  "])
def test_puerto_no_numerico_en_el_archivo_nombra_la_variable(
    isolated_environment: Path, valor: str
) -> None:
    _write(isolated_environment, ".env.dev", _environment_content(port=valor))

    with pytest.raises(SettingsError, match=PORT_ENV_VARIABLE):
        load_app_settings()


@pytest.mark.tc("WI-002/TC-006", "TC-019")
@pytest.mark.parametrize("valor", ["abc", "", "80.5", "  "])
def test_puerto_no_numerico_en_el_argumento_lanza_error_en_espanol(
    isolated_environment: Path, valor: str
) -> None:
    _write(isolated_environment, ".env.dev", _environment_content())

    with pytest.raises(SettingsError, match="--port debe ser un número entero entre 1 y 65535"):
        load_app_settings(valor)


@pytest.mark.tc("WI-002/TC-007", "TC-019")
@pytest.mark.parametrize("valor", ["1", "65535", " 8080 "])
def test_puertos_en_el_limite_o_con_espacios_son_validos(
    isolated_environment: Path, valor: str
) -> None:
    _write(isolated_environment, ".env.dev", _environment_content())

    assert load_app_settings(valor).port == int(valor.strip())


@pytest.mark.tc("WI-002/TC-007")
@pytest.mark.parametrize("valor", ["0", "65536", "-1"])
def test_puertos_fuera_de_rango_se_rechazan_en_argumento_y_archivo(
    isolated_environment: Path, valor: str
) -> None:
    _write(isolated_environment, ".env.dev", _environment_content(port=valor))

    with pytest.raises(SettingsError, match=PORT_ENV_VARIABLE):
        load_app_settings()
    with pytest.raises(SettingsError, match="entre 1 y 65535"):
        load_app_settings(valor)


@pytest.mark.tc("WI-002/TC-008")
@pytest.mark.parametrize("valor", ["", "   "])
def test_host_vacio_nombra_la_variable(isolated_environment: Path, valor: str) -> None:
    _write(isolated_environment, ".env.dev", _environment_content(host=valor))

    with pytest.raises(SettingsError, match=HOST_ENV_VARIABLE):
        load_app_settings()


@pytest.mark.parametrize("host", ["127.0.0.1", "localhost", "::1", "192.168.1.20"])
def test_el_host_no_se_restringe_aqui_sino_con_la_lista_blanca(
    isolated_environment: Path, host: str
) -> None:
    # Que el host figure en [inbound] allowed_hosts lo comprueba el arranque (WI-003, AC-011)
    _write(isolated_environment, ".env.dev", _environment_content(host=host))

    assert load_app_settings().host == host


@pytest.mark.tc("WI-002/TC-001")
def test_se_pueden_indicar_otros_archivos_de_ambiente(isolated_environment: Path) -> None:
    custom = isolated_environment / "otro.env"
    custom.write_text(_environment_content(port="8811"), encoding="utf-8")

    assert load_app_settings(env_files=[custom]).port == 8811


def test_la_variable_de_ambiente_ignora_mayusculas_y_espacios(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(ENVIRONMENT_VARIABLE, " PROD ")

    assert resolve_environment() == "prod"


def test_la_configuracion_es_inmutable() -> None:
    settings = AppSettings(
        host="localhost",
        port=1,
        allowlist_file=Path(ALLOWLIST_PATH),
        output_dir=Path("salida"),
        logs_dir=Path("bitacora"),
        profiles_dir=Path("perfiles"),
        runner=RunnerKind.SIMULATED,
        listing_max_bytes=5_242_880,
    )

    with pytest.raises(ValueError, match="frozen"):
        settings.port = 2  # type: ignore[misc]


@pytest.mark.tc("US-002/TC-046")
def test_las_carpetas_se_leen_de_env_del_ambiente(isolated_environment: Path) -> None:
    _write(
        isolated_environment,
        ".env.dev",
        _environment_content(output_dir="C:/Salida", logs_dir="C:/Bitacora"),
    )

    settings = load_app_settings()

    assert (settings.output_dir, settings.logs_dir) == (Path("C:/Salida"), Path("C:/Bitacora"))


@pytest.mark.tc("US-002/TC-046")
def test_precedencia_argumento_sobre_entorno_y_este_sobre_el_archivo(
    monkeypatch: pytest.MonkeyPatch, isolated_environment: Path
) -> None:
    _write(isolated_environment, ".env.dev", _environment_content(output_dir="archivo"))
    monkeypatch.setenv(OUTPUT_DIR_ENV_VARIABLE, "entorno")
    monkeypatch.setenv(LOGS_DIR_ENV_VARIABLE, "entorno-logs")

    from_environment = load_app_settings()
    from_argument = load_app_settings(cli_output_dir="argumento", cli_logs_dir="argumento-logs")

    assert (from_environment.output_dir, from_environment.logs_dir) == (
        Path("entorno"),
        Path("entorno-logs"),
    )
    assert (from_argument.output_dir, from_argument.logs_dir) == (
        Path("argumento"),
        Path("argumento-logs"),
    )


def test_las_carpetas_expanden_la_tilde_y_las_variables_de_entorno(
    monkeypatch: pytest.MonkeyPatch, isolated_environment: Path
) -> None:
    monkeypatch.setenv("LOCALAPPDATA", "C:/Datos")
    monkeypatch.setenv("HOME", "C:/Usuario")
    monkeypatch.setenv("USERPROFILE", "C:/Usuario")
    _write(
        isolated_environment,
        ".env.dev",
        _environment_content(output_dir="~/Documents/AppContable", logs_dir="%LOCALAPPDATA%/logs"),
    )

    settings = load_app_settings()

    assert settings.output_dir == Path("C:/Usuario/Documents/AppContable")
    assert settings.logs_dir == Path("C:/Datos/logs")


@pytest.mark.tc("US-002/TC-046")
@pytest.mark.parametrize("value", ["", "   "])
def test_una_carpeta_vacia_nombra_la_variable(isolated_environment: Path, value: str) -> None:
    _write(isolated_environment, ".env.dev", _environment_content(output_dir=value))

    with pytest.raises(SettingsError, match=OUTPUT_DIR_ENV_VARIABLE):
        load_app_settings()


@pytest.mark.parametrize("argument", ["", "  "])
def test_una_carpeta_vacia_en_el_argumento_se_rechaza(
    isolated_environment: Path, argument: str
) -> None:
    _write(isolated_environment, ".env.dev", _environment_content())

    with pytest.raises(SettingsError, match="--output-dir"):
        load_app_settings(cli_output_dir=argument)
    with pytest.raises(SettingsError, match="--logs-dir"):
        load_app_settings(cli_logs_dir=argument)


@pytest.mark.parametrize(
    ("value", "expected"), [("real", RunnerKind.REAL), (" Simulado ", RunnerKind.SIMULATED)]
)
def test_el_ejecutor_se_elige_con_real_o_simulado(
    isolated_environment: Path, value: str, expected: RunnerKind
) -> None:
    _write(isolated_environment, ".env.dev", _environment_content(runner=value))

    assert load_app_settings().runner is expected


def test_un_ejecutor_desconocido_se_rechaza_nombrando_la_variable(
    isolated_environment: Path,
) -> None:
    _write(isolated_environment, ".env.dev", _environment_content(runner="rapido"))

    with pytest.raises(SettingsError, match=RUNNER_ENV_VARIABLE):
        load_app_settings()


def test_la_carpeta_de_perfiles_se_lee_del_ambiente_y_del_argumento(
    isolated_environment: Path,
) -> None:
    _write(isolated_environment, ".env.dev", _environment_content(profiles_dir="C:/Perfiles"))

    from_file = load_app_settings()
    from_argument = load_app_settings(cli_profiles_dir="C:/Otros")

    assert from_file.profiles_dir == Path("C:/Perfiles")
    assert from_argument.profiles_dir == Path("C:/Otros")


def test_una_carpeta_de_perfiles_vacia_se_rechaza(isolated_environment: Path) -> None:
    _write(isolated_environment, ".env.dev", _environment_content())

    with pytest.raises(SettingsError, match="--profiles-dir"):
        load_app_settings(cli_profiles_dir=" ")
