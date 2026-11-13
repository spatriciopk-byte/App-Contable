"""Configuración compartida de pytest para todas las suites (unitarias e integración)."""

from pathlib import Path

import pytest

# Carpeta con respuestas grabadas del SRI (XML, TXT) usadas como datos de prueba
CARPETA_FIXTURES = Path(__file__).parent / "integration" / "fixtures"


@pytest.fixture
def carpeta_fixtures() -> Path:
    """Devuelve la ruta a los archivos grabados del SRI para pruebas de integración."""
    return CARPETA_FIXTURES
