"""Clave de acceso del SRI: validación de 49 dígitos con módulo 11 y fecha de emisión.

Los dígitos 1 a 8 son la fecha de emisión (``ddmmaaaa``) y el último es el dígito verificador,
calculado con pesos de 2 a 7 de derecha a izquierda sobre los 48 primeros dígitos. La fecha de
emisión decide en qué mes se cuenta y se archiva cada clave (BR-04).
"""

from datetime import date

ACCESS_KEY_LENGTH = 49
_WEIGHTS = (2, 3, 4, 5, 6, 7)
_MODULUS = 11
_ISSUE_DATE_DIGITS = 8


def _is_ascii_digits(value: str) -> bool:
    """Indica si el texto son solo los dígitos ``0`` a ``9`` (sin otros dígitos Unicode)."""
    return value.isascii() and value.isdigit()


def _check_digit(first_48: str) -> int:
    """Calcula el dígito verificador módulo 11 de los 48 primeros dígitos."""
    total = sum(
        int(digit) * _WEIGHTS[i % len(_WEIGHTS)] for i, digit in enumerate(reversed(first_48))
    )
    digit = _MODULUS - total % _MODULUS
    return {_MODULUS: 0, _MODULUS - 1: 1}.get(digit, digit)


def is_valid_access_key(value: str) -> bool:
    """Indica si el texto es una clave de acceso: 49 dígitos y dígito verificador correcto."""
    if len(value) != ACCESS_KEY_LENGTH or not _is_ascii_digits(value):
        return False
    return _check_digit(value[:-1]) == int(value[-1])


def issue_date(access_key: str) -> date:
    """Devuelve la fecha de emisión que indican los dígitos 1 a 8 de la clave.

    Args:
        access_key: Clave de acceso de 49 dígitos.

    Returns:
        La fecha de emisión.

    Raises:
        ValueError: Si no es una clave de 49 dígitos o su fecha no existe en el calendario.
    """
    if len(access_key) != ACCESS_KEY_LENGTH or not _is_ascii_digits(access_key):
        raise ValueError("La clave de acceso debe tener 49 dígitos.")
    digits = access_key[:_ISSUE_DATE_DIGITS]
    try:
        return date(int(digits[4:]), int(digits[2:4]), int(digits[:2]))
    except ValueError as error:
        raise ValueError("La clave de acceso indica una fecha de emisión inexistente.") from error


def issue_month(access_key: str) -> str:
    """Devuelve el mes de emisión de la clave con el formato ``AAAA-MM``.

    Raises:
        ValueError: Si la clave no tiene 49 dígitos o su fecha no existe.
    """
    return f"{issue_date(access_key):%Y-%m}"


def voucher_type_code(access_key: str) -> str:
    """Devuelve el código del tipo de comprobante que indican los dígitos 9 y 10 de la clave.

    Raises:
        ValueError: Si no es una clave de 49 dígitos.
    """
    if len(access_key) != ACCESS_KEY_LENGTH or not _is_ascii_digits(access_key):
        raise ValueError("La clave de acceso debe tener 49 dígitos.")
    return access_key[_ISSUE_DATE_DIGITS : _ISSUE_DATE_DIGITS + 2]
