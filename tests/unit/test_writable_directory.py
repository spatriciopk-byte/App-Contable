"""Pruebas unitarias de la comprobación de carpetas de destino y de logs al arrancar."""

from pathlib import Path

import pytest

from sri_descargas.infrastructure.filesystem.writable_directory import (
    StorageDirectoryError,
    ensure_writable_directory,
)

OPTION = "--output-dir o SRI_DESCARGAS_OUTPUT_DIR"


@pytest.mark.tc("US-002/TC-046")
def test_una_carpeta_existente_y_escribible_se_acepta_sin_dejar_residuos(tmp_path: Path) -> None:
    ensure_writable_directory(tmp_path, OPTION)

    assert list(tmp_path.iterdir()) == []


@pytest.mark.tc("US-002/TC-047")
def test_una_carpeta_inexistente_se_crea_con_sus_padres(tmp_path: Path) -> None:
    target = tmp_path / "salida" / "nueva"

    ensure_writable_directory(target, OPTION)

    assert target.is_dir()


@pytest.mark.tc("US-002/TC-048")
def test_una_ruta_que_no_se_puede_crear_nombra_la_carpeta_y_la_opcion(tmp_path: Path) -> None:
    blocker = tmp_path / "archivo.txt"
    blocker.write_text("no es una carpeta", encoding="utf-8")
    target = blocker / "salida"

    with pytest.raises(StorageDirectoryError) as error:
        ensure_writable_directory(target, OPTION)

    message = str(error.value)
    assert str(target) in message
    assert OPTION in message
    assert "crear o escribir" in message


@pytest.mark.tc("US-002/TC-048")
def test_una_ruta_que_es_un_archivo_no_es_una_carpeta_valida(tmp_path: Path) -> None:
    file = tmp_path / "archivo.txt"
    file.write_text("x", encoding="utf-8")

    with pytest.raises(StorageDirectoryError):
        ensure_writable_directory(file, OPTION)


@pytest.mark.tc("US-002/TC-048")
def test_una_carpeta_sin_permiso_de_escritura_se_rechaza(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def deny(*_args: object, **_kwargs: object) -> None:
        raise PermissionError("sin permiso")

    monkeypatch.setattr("tempfile.TemporaryFile", deny)

    with pytest.raises(StorageDirectoryError):
        ensure_writable_directory(tmp_path, OPTION)
