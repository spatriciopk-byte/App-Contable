"""Apoyo de pruebas: construye claves de acceso de 49 dígitos con dígito verificador válido."""

from datetime import date

_WEIGHTS = (2, 3, 4, 5, 6, 7)
_FICTITIOUS_ISSUER = "9999999999001"


def check_digit(first_48: str) -> str:
    """Calcula el dígito verificador módulo 11 de los primeros 48 dígitos."""
    total = sum(int(d) * _WEIGHTS[i % 6] for i, d in enumerate(reversed(first_48)))
    digit = 11 - total % 11
    return str({11: 0, 10: 1}.get(digit, digit))


def make_access_key(
    issued: date, voucher_type: str = "01", sequence: int = 1, issuer: str = _FICTITIOUS_ISSUER
) -> str:
    """Arma una clave válida y ficticia: fecha, tipo, emisor, serie, secuencial y verificador."""
    first_48 = f"{issued:%d%m%Y}{voucher_type}{issuer}1001001{sequence:09d}123456781"
    return first_48 + check_digit(first_48)
