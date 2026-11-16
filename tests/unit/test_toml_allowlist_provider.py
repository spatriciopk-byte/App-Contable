"""Pruebas unitarias del adaptador TOML: lectura, valores por defecto del archivo y errores."""

import subprocess
from pathlib import Path

import pytest

from sri_descargas.domain.allowlist import AllowlistError
from sri_descargas.infrastructure.config.toml_allowlist_provider import TomlAllowlistProvider

ROOT = Path(__file__).resolve().parents[2]
ENVIRONMENTS = ("dev", "qa", "prod")
ENVIRONMENT_ORIGINS = [("dev", ("http://127.0.0.1:3000",)), ("qa", ()), ("prod", ())]
VALID = """
[cors]
allowed_origins = ["http://localhost:3000"]
[inbound]
allowed_hosts = ["localhost"]
[outbound]
allowed_domains = ["cel.sri.gob.ec"]
"""


@pytest.mark.tc("WI-003/TC-010")
def test_lee_las_tres_listas_de_un_archivo_valido(tmp_path: Path) -> None:
    allowlist = TomlAllowlistProvider(_write(tmp_path, VALID)).load()

    assert allowlist.allowed_origins == ("http://localhost:3000",)
    assert allowlist.allowed_hosts == ("localhost",)
    assert allowlist.allowed_domains == ("cel.sri.gob.ec",)


def _versioned(environment: str) -> Path:
    return ROOT / "config" / f"allowlist.{environment}.toml"


def _write(tmp_path: Path, content: str) -> Path:
    path = tmp_path / "allowlist.toml"
    path.write_text(content, encoding="utf-8")
    return path


@pytest.mark.tc("WI-003/TC-010")
def test_editar_el_archivo_y_volver_a_leerlo_aplica_el_cambio(tmp_path: Path) -> None:
    path = _write(tmp_path, VALID.replace('["http://localhost:3000"]', "[]"))
    assert TomlAllowlistProvider(path).load().allowed_origins == ()

    path.write_text(VALID, encoding="utf-8")

    assert TomlAllowlistProvider(path).load().allowed_origins == ("http://localhost:3000",)


@pytest.mark.tc("WI-003/TC-016", "WI-003/TC-030")
@pytest.mark.parametrize(("environment", "origins"), ENVIRONMENT_ORIGINS)
def test_los_archivos_versionados_traen_los_valores_por_defecto_seguros(
    environment: str, origins: tuple[str, ...]
) -> None:
    allowlist = TomlAllowlistProvider(_versioned(environment)).load()

    assert allowlist.allowed_origins == origins
    assert allowlist.allowed_hosts == ("127.0.0.1", "localhost")
    assert allowlist.allowed_domains == ("cel.sri.gob.ec", "srienlinea.sri.gob.ec")


@pytest.mark.tc("WI-003/TC-016")
@pytest.mark.parametrize("environment", ENVIRONMENTS)
def test_los_archivos_versionados_no_estan_ignorados_por_git(environment: str) -> None:
    result = subprocess.run(
        ["git", "check-ignore", "--quiet", f"config/allowlist.{environment}.toml"],
        cwd=ROOT,
        check=False,
    )

    assert result.returncode == 1


@pytest.mark.tc("WI-003/TC-017")
@pytest.mark.parametrize("environment", ENVIRONMENTS)
@pytest.mark.parametrize("section", ["[cors]", "[inbound]", "[outbound]"])
def test_cada_seccion_lleva_comentarios_que_explican_como_editarla(
    environment: str, section: str
) -> None:
    lines = _versioned(environment).read_text(encoding="utf-8").splitlines()
    start = lines.index(section)
    following = []
    for line in lines[start + 1 :]:
        if not line.startswith("#"):
            break
        following.append(line)

    assert following, f"la sección {section} no tiene comentarios"
    text = " ".join(following).lower()
    assert any(word in text for word in ("lista", "valores", "dominios"))


@pytest.mark.tc("WI-003/TC-017")
@pytest.mark.parametrize("environment", ENVIRONMENTS)
def test_el_comentario_de_cors_indica_que_hay_que_agregar_el_origen_de_otro_dominio(
    environment: str,
) -> None:
    text = _versioned(environment).read_text(encoding="utf-8")
    cors_comment = text.split("[cors]")[1].split("allowed_origins")[0]

    assert "CAMBIA DE DOMINIO" in cors_comment
    assert "OTRO sitio" in cors_comment
    assert "agregue aquí su origen" in cors_comment


@pytest.mark.tc("WI-003/TC-017")
@pytest.mark.parametrize("environment", ENVIRONMENTS)
def test_el_encabezado_explica_el_reinicio_y_las_restricciones(environment: str) -> None:
    header = _versioned(environment).read_text(encoding="utf-8").split("[cors]")[0]

    assert "reinicie" in header
    assert '"*"' in header


@pytest.mark.tc("WI-003/TC-031", "WI-003/TC-012")
def test_archivo_ausente_lanza_error_en_espanol(tmp_path: Path) -> None:
    with pytest.raises(AllowlistError, match="No se encontró el archivo de lista blanca"):
        TomlAllowlistProvider(tmp_path / "no-existe.toml").load()


@pytest.mark.tc("WI-003/TC-012")
def test_toml_con_sintaxis_invalida_lanza_error_en_espanol(tmp_path: Path) -> None:
    with pytest.raises(AllowlistError, match="no es un TOML válido"):
        TomlAllowlistProvider(_write(tmp_path, "[cors")).load()


@pytest.mark.tc("WI-003/TC-012")
def test_archivo_que_no_es_utf8_lanza_error_en_espanol(tmp_path: Path) -> None:
    path = tmp_path / "allowlist.toml"
    path.write_bytes(b"\xff\xfe\x00")

    with pytest.raises(AllowlistError, match="No se pudo leer el archivo de lista blanca"):
        TomlAllowlistProvider(path).load()


@pytest.mark.tc("WI-003/TC-015")
def test_seccion_ausente_nombra_la_seccion(tmp_path: Path) -> None:
    content = VALID.split("[outbound]")[0]

    with pytest.raises(AllowlistError, match=r"Falta la sección \[outbound\]"):
        TomlAllowlistProvider(_write(tmp_path, content)).load()


@pytest.mark.tc("WI-003/TC-015")
def test_clave_ausente_nombra_la_seccion_y_la_clave(tmp_path: Path) -> None:
    content = VALID.replace('allowed_origins = ["http://localhost:3000"]', "")

    with pytest.raises(AllowlistError, match=r"\[cors\] allowed_origins: falta la clave"):
        TomlAllowlistProvider(_write(tmp_path, content)).load()


@pytest.mark.tc("WI-003/TC-031")
def test_tipo_incorrecto_nombra_la_seccion_y_la_clave(tmp_path: Path) -> None:
    content = VALID.replace('allowed_hosts = ["localhost"]', 'allowed_hosts = "localhost"')

    with pytest.raises(AllowlistError, match=r"\[inbound\] allowed_hosts: debe ser una lista"):
        TomlAllowlistProvider(_write(tmp_path, content)).load()


@pytest.mark.tc("WI-003/TC-013", "WI-003/TC-014")
def test_entradas_vacias_o_comodin_del_archivo_se_rechazan(tmp_path: Path) -> None:
    with pytest.raises(AllowlistError, match=r"\[outbound\] allowed_domains: no se admiten"):
        TomlAllowlistProvider(
            _write(tmp_path, VALID.replace('["cel.sri.gob.ec"]', '["   "]'))
        ).load()
    with pytest.raises(AllowlistError, match=r"\[cors\] allowed_origins: no se admite el comodín"):
        TomlAllowlistProvider(
            _write(tmp_path, VALID.replace('["http://localhost:3000"]', '["*"]'))
        ).load()
