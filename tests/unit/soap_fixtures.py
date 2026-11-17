"""Apoyo de pruebas: carga las respuestas SOAP ficticias de ``tests/integration/fixtures/soap``."""

import json
from pathlib import Path

_FOLDER = Path(__file__).resolve().parents[1] / "integration" / "fixtures" / "soap"

KEYS: dict[str, str] = json.loads((_FOLDER / "claves.json").read_text(encoding="utf-8"))


def load_soap(name: str) -> str:
    """Devuelve el texto de una respuesta SOAP grabada (ficticia) del web service."""
    return (_FOLDER / name).read_text(encoding="utf-8")
