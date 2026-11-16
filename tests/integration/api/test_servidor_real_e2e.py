"""Pruebas E2E con el servidor real: se lanza como proceso hijo y se consulta por HTTP."""

import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Iterator
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_STARTUP_TIMEOUT_SECONDS = 15.0


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as candidate:
        candidate.bind(("127.0.0.1", 0))
        return int(candidate.getsockname()[1])


def _get(url: str, method: str = "GET") -> tuple[int, dict[str, object]]:
    """Hace una petición y devuelve (estado, cuerpo JSON), también para respuestas de error."""
    request = urllib.request.Request(url, method=method)
    try:
        with urllib.request.urlopen(request, timeout=3) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read().decode("utf-8"))


@pytest.fixture(scope="module")
def base_url() -> Iterator[str]:
    """Levanta `python -m sri_descargas` en un puerto libre y lo detiene al terminar."""
    port = _free_port()
    environment = {**os.environ, "PYTHONPATH": str(_PROJECT_ROOT / "src")}
    process = subprocess.Popen(
        [sys.executable, "-m", "sri_descargas", "--port", str(port)],
        cwd=_PROJECT_ROOT,
        env=environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    url = f"http://127.0.0.1:{port}"
    deadline = time.monotonic() + _STARTUP_TIMEOUT_SECONDS
    try:
        while time.monotonic() < deadline:
            if process.poll() is not None:
                output = process.stdout.read().decode("utf-8", "replace") if process.stdout else ""
                pytest.fail(
                    f"El servidor terminó al arrancar (código {process.returncode}): {output}"
                )
            try:
                _get(f"{url}/health")
                break
            except OSError:
                time.sleep(0.2)
        else:
            pytest.fail("El servidor no respondió a tiempo")
        yield url
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
        if process.stdout:
            process.stdout.close()


@pytest.mark.tc("TC-001", "TC-003")
def test_servidor_real_responde_health_en_127_0_0_1_sin_token(base_url: str) -> None:
    estado, cuerpo = _get(f"{base_url}/health")

    assert base_url.startswith("http://127.0.0.1:")
    assert estado == 200
    assert cuerpo["status"] == "ok"
    assert isinstance(cuerpo["version"], str)


@pytest.mark.tc("TC-021")
def test_servidor_real_responde_404_route_not_found_en_ruta_inexistente(base_url: str) -> None:
    estado, cuerpo = _get(f"{base_url}/no-existe")

    assert estado == 404
    assert cuerpo["error"]["code"] == "ROUTE_NOT_FOUND"  # type: ignore[index]


@pytest.mark.tc("TC-022")
def test_servidor_real_responde_405_method_not_allowed_en_post_health(base_url: str) -> None:
    estado, cuerpo = _get(f"{base_url}/health", method="POST")

    assert estado == 405
    assert cuerpo["error"]["code"] == "METHOD_NOT_ALLOWED"  # type: ignore[index]
