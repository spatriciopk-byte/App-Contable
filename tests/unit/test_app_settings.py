"""Pruebas unitarias de la configuración de arranque: precedencia, validación y hosts locales."""

from pathlib import Path

import pytest

from sri_descargas.infrastructure.config.app_settings import (
    DEFAULT_HOST,
    DEFAULT_PORT,
    HOST_ENV_VARIABLE,
    PORT_ENV_VARIABLE,
    AppSettings,
    SettingsError,
    load_app_settings,
)


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Aísla cada prueba: sin variables del motor y en una carpeta sin ``.env``."""
    monkeypatch.delenv(HOST_ENV_VARIABLE, raising=False)
    monkeypatch.delenv(PORT_ENV_VARIABLE, raising=False)
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _write_dotenv(folder: Path, content: str) -> None:
    (folder / ".env").write_text(content, encoding="utf-8")


@pytest.mark.tc("WI-002/TC-001")
def test_valores_se_toman_del_dotenv_de_la_carpeta_de_ejecucion(isolated_environment: Path) -> None:
    _write_dotenv(
        isolated_environment, f"{HOST_ENV_VARIABLE}=localhost\n{PORT_ENV_VARIABLE}=8800\n"
    )

    settings = load_app_settings()

    assert (settings.host, settings.port) == ("localhost", 8800)


@pytest.mark.tc("WI-002/TC-002")
def test_valores_se_toman_del_entorno_del_proceso(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(HOST_ENV_VARIABLE, DEFAULT_HOST)
    monkeypatch.setenv(PORT_ENV_VARIABLE, "9001")

    settings = load_app_settings()

    assert (settings.host, settings.port) == (DEFAULT_HOST, 9001)


@pytest.mark.tc("WI-002/TC-003")
def test_argumento_port_prevalece_sobre_entorno_y_dotenv(
    monkeypatch: pytest.MonkeyPatch, isolated_environment: Path
) -> None:
    _write_dotenv(isolated_environment, f"{PORT_ENV_VARIABLE}=7003\n")
    monkeypatch.setenv(PORT_ENV_VARIABLE, "7002")

    assert load_app_settings("7001").port == 7001


@pytest.mark.tc("WI-002/TC-004")
def test_entorno_prevalece_sobre_dotenv(
    monkeypatch: pytest.MonkeyPatch, isolated_environment: Path
) -> None:
    _write_dotenv(isolated_environment, f"{PORT_ENV_VARIABLE}=7003\n")
    monkeypatch.setenv(PORT_ENV_VARIABLE, "7002")

    assert load_app_settings().port == 7002


@pytest.mark.tc("WI-002/TC-005", "TC-018")
def test_sin_ninguna_fuente_rigen_los_valores_por_defecto() -> None:
    settings = load_app_settings()

    assert (settings.host, settings.port) == (DEFAULT_HOST, DEFAULT_PORT)


@pytest.mark.tc("WI-002/TC-006", "TC-019")
@pytest.mark.parametrize("valor", ["abc", "", "80.5", "  "])
def test_puerto_no_numerico_en_el_entorno_nombra_la_variable(
    monkeypatch: pytest.MonkeyPatch, valor: str
) -> None:
    monkeypatch.setenv(PORT_ENV_VARIABLE, valor)

    with pytest.raises(SettingsError, match=PORT_ENV_VARIABLE):
        load_app_settings()


@pytest.mark.tc("WI-002/TC-006", "TC-019")
@pytest.mark.parametrize("valor", ["abc", "", "80.5", "  "])
def test_puerto_no_numerico_en_el_argumento_lanza_error_en_espanol(valor: str) -> None:
    with pytest.raises(SettingsError, match="--port debe ser un número entero entre 1 y 65535"):
        load_app_settings(valor)


@pytest.mark.tc("WI-002/TC-007", "TC-019")
@pytest.mark.parametrize("valor", ["1", "65535", " 8080 "])
def test_puertos_en_el_limite_o_con_espacios_son_validos(valor: str) -> None:
    assert load_app_settings(valor).port == int(valor.strip())


@pytest.mark.tc("WI-002/TC-007")
@pytest.mark.parametrize("valor", ["0", "65536", "-1"])
def test_puertos_fuera_de_rango_se_rechazan_en_argumento_y_entorno(
    monkeypatch: pytest.MonkeyPatch, valor: str
) -> None:
    with pytest.raises(SettingsError, match="entre 1 y 65535"):
        load_app_settings(valor)
    monkeypatch.setenv(PORT_ENV_VARIABLE, valor)
    with pytest.raises(SettingsError, match=PORT_ENV_VARIABLE):
        load_app_settings()


@pytest.mark.tc("WI-002/TC-008")
@pytest.mark.parametrize("valor", ["", "   "])
def test_host_vacio_en_el_dotenv_nombra_la_variable(isolated_environment: Path, valor: str) -> None:
    _write_dotenv(isolated_environment, f"{HOST_ENV_VARIABLE}={valor}\n")

    with pytest.raises(SettingsError, match=HOST_ENV_VARIABLE):
        load_app_settings()


@pytest.mark.tc("WI-002/TC-016")
@pytest.mark.parametrize("host", ["127.0.0.1", "localhost", "::1"])
def test_hosts_locales_son_validos(monkeypatch: pytest.MonkeyPatch, host: str) -> None:
    monkeypatch.setenv(HOST_ENV_VARIABLE, host)

    assert load_app_settings().host == host


@pytest.mark.tc("WI-002/TC-017")
@pytest.mark.parametrize("host", ["0.0.0.0", "192.168.1.20", "example.com"])
def test_host_no_local_se_rechaza_nombrando_la_variable(
    monkeypatch: pytest.MonkeyPatch, host: str
) -> None:
    monkeypatch.setenv(HOST_ENV_VARIABLE, host)

    with pytest.raises(SettingsError, match=HOST_ENV_VARIABLE):
        load_app_settings()


def test_la_configuracion_es_inmutable() -> None:
    settings = AppSettings()

    with pytest.raises(ValueError, match="frozen"):
        settings.port = 1  # type: ignore[misc]


@pytest.mark.tc("WI-002/TC-001")
def test_se_puede_indicar_un_archivo_dotenv_distinto(isolated_environment: Path) -> None:
    custom = isolated_environment / "otro.env"
    custom.write_text(f"{PORT_ENV_VARIABLE}=8811\n", encoding="utf-8")

    assert load_app_settings(env_file=custom).port == 8811
