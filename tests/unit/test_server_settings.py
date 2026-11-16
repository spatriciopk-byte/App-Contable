"""Pruebas unitarias de la configuración de arranque: host fijo y puerto por argumento o entorno."""

import pytest

from sri_descargas.interfaces.api.settings import (
    DEFAULT_PORT,
    HOST,
    PORT_ENV_VARIABLE,
    ServerSettings,
    SettingsError,
    load_settings,
)


@pytest.mark.tc("TC-018")
def test_puerto_por_defecto_es_8765() -> None:
    assert load_settings(environ={}).port == 8765
    assert DEFAULT_PORT == 8765


@pytest.mark.tc("TC-001")
def test_host_siempre_es_127_0_0_1_y_no_se_puede_configurar() -> None:
    assert HOST == "127.0.0.1"
    assert ServerSettings().host == "127.0.0.1"
    assert ServerSettings(port=9000).host == "127.0.0.1"


@pytest.mark.tc("TC-019")
def test_puerto_se_toma_de_la_variable_de_entorno() -> None:
    configuracion = load_settings(environ={PORT_ENV_VARIABLE: "9001"})

    assert configuracion.port == 9001


@pytest.mark.tc("TC-019")
def test_puerto_se_toma_del_argumento() -> None:
    assert load_settings("9002", environ={}).port == 9002


@pytest.mark.tc("TC-019")
def test_argumento_prevalece_sobre_la_variable_de_entorno() -> None:
    configuracion = load_settings("9002", environ={PORT_ENV_VARIABLE: "9001"})

    assert configuracion.port == 9002


@pytest.mark.tc("TC-019")
@pytest.mark.parametrize("valor", ["0", "65536", "-1", "abc", "", "80.5", "  "])
def test_puerto_invalido_en_el_argumento_lanza_error_en_espanol(valor: str) -> None:
    with pytest.raises(SettingsError, match="--port debe ser un número entero entre 1 y 65535"):
        load_settings(valor, environ={})


@pytest.mark.tc("TC-019")
@pytest.mark.parametrize("valor", ["0", "65536", "abc", ""])
def test_puerto_invalido_en_el_entorno_nombra_la_variable(valor: str) -> None:
    with pytest.raises(SettingsError, match=PORT_ENV_VARIABLE):
        load_settings(environ={PORT_ENV_VARIABLE: valor})


@pytest.mark.tc("TC-019")
@pytest.mark.parametrize("valor", ["1", "65535", " 8080 "])
def test_puertos_en_el_limite_o_con_espacios_son_validos(valor: str) -> None:
    assert load_settings(valor, environ={}).port == int(valor.strip())
