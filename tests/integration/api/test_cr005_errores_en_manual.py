"""Verifica api/CR-005: todo código del catálogo de errores figura en el manual de uso."""

import pytest

from sri_descargas.domain.enums.error_code_enum import ErrorCode

from .api_inspection import MANUAL_PATH, error_codes_missing_in_manual

pytestmark = pytest.mark.integration


@pytest.mark.tc("TC-024")
@pytest.mark.tc("US-015/TC-020")
def test_todo_codigo_de_error_figura_en_el_manual() -> None:
    manual = MANUAL_PATH.read_text(encoding="utf-8")

    assert error_codes_missing_in_manual(manual) == []


def test_el_chequeo_detecta_un_codigo_que_falta_en_el_manual() -> None:
    # Control negativo: un manual al que se le quita un código debe delatarlo
    manual = MANUAL_PATH.read_text(encoding="utf-8").replace(
        f"`{ErrorCode.JOB_NOT_RETRYABLE.value}`", "`CODIGO_RETIRADO`"
    )

    assert error_codes_missing_in_manual(manual) == ["JOB_NOT_RETRYABLE"]
