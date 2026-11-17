"""Validación de cédula y RUC ecuatorianos con su dígito verificador (módulos 10 y 11 del SRI).

Las reglas se registran por el tercer dígito de la identificación (tipo de contribuyente) en una
tabla, no en una cadena de ``if``: un tipo nuevo se agrega con una entrada.
"""

from collections.abc import Callable

_CEDULA_LENGTH = 10
_RUC_LENGTH = 13
_RUC_SUFFIX = "001"
_CEDULA_COEFFICIENTS = (2, 1, 2, 1, 2, 1, 2, 1, 2)
_PRIVATE_COEFFICIENTS = (4, 3, 2, 7, 6, 5, 4, 3, 2)
_PUBLIC_COEFFICIENTS = (3, 2, 7, 6, 5, 4, 3, 2)
_VISIBLE_START = 2
_VISIBLE_END = 3


def _matches_modulus_10(digits: str) -> bool:
    """Comprueba el dígito verificador módulo 10 de una cédula de 10 dígitos."""
    total = 0
    for digit, coefficient in zip(digits, _CEDULA_COEFFICIENTS, strict=False):
        product = int(digit) * coefficient
        total += product - 9 if product > 9 else product
    return (10 - total % 10) % 10 == int(digits[_CEDULA_LENGTH - 1])


def _matches_modulus_11(digits: str, coefficients: tuple[int, ...]) -> bool:
    """Comprueba el dígito verificador módulo 11 que sigue a los dígitos ponderados."""
    total = sum(int(d) * c for d, c in zip(digits, coefficients, strict=False))
    remainder = total % 11
    check_digit = 0 if remainder == 0 else 11 - remainder
    return check_digit != 10 and check_digit == int(digits[len(coefficients)])


def _is_natural_person(value: str) -> bool:
    """Cédula o RUC de persona natural: la cédula son los primeros 10 dígitos."""
    return _matches_modulus_10(value[:_CEDULA_LENGTH])


def _is_private_company(value: str) -> bool:
    """RUC de sociedad privada: solo de 13 dígitos, módulo 11 sobre los primeros 9."""
    return len(value) == _RUC_LENGTH and _matches_modulus_11(value, _PRIVATE_COEFFICIENTS)


def _is_public_company(value: str) -> bool:
    """RUC de sociedad pública: solo de 13 dígitos, módulo 11 sobre los primeros 8."""
    return len(value) == _RUC_LENGTH and _matches_modulus_11(value, _PUBLIC_COEFFICIENTS)


# Tercer dígito de la identificación → regla de su tipo de contribuyente
_RULES_BY_THIRD_DIGIT: dict[str, Callable[[str], bool]] = {
    **dict.fromkeys("012345", _is_natural_person),
    "6": _is_public_company,
    "9": _is_private_company,
}


def is_valid_identification(value: str) -> bool:
    """Indica si el texto es una cédula (10 dígitos) o un RUC (13, terminado en ``001``) válidos.

    Args:
        value: Identificación tal como llegó; solo se aceptan los dígitos ``0`` a ``9``.

    Returns:
        ``True`` si la longitud, la terminación y el dígito verificador son correctos para su tipo
        de contribuyente (persona natural, sociedad privada o sociedad pública).
    """
    if not (value.isascii() and value.isdigit()):
        return False
    if len(value) not in (_CEDULA_LENGTH, _RUC_LENGTH):
        return False
    if len(value) == _RUC_LENGTH and not value.endswith(_RUC_SUFFIX):
        return False
    rule = _RULES_BY_THIRD_DIGIT.get(value[2])
    return rule is not None and rule(value)


def mask_identification(value: str) -> str:
    """Oculta una identificación conservando los 2 primeros y los 3 últimos dígitos.

    El resto se reemplaza por ``x`` (``17xxxxxxxx001``); es la forma en que la identificación
    aparece en respuestas de error y en la bitácora. Una identificación de 5 dígitos o menos no
    tiene nada que ocultar.

    Args:
        value: Identificación completa.

    Returns:
        La identificación con los dígitos centrales ocultos.
    """
    if len(value) <= _VISIBLE_START + _VISIBLE_END:
        return value
    hidden = "x" * (len(value) - _VISIBLE_START - _VISIBLE_END)
    return f"{value[:_VISIBLE_START]}{hidden}{value[-_VISIBLE_END:]}"
