"""Reintentos con espera creciente y límite de consultas simultáneas para el web service del SRI.

Solo se reintentan los fallos transitorios (tiempo agotado, redirección, 5xx, 429): hasta 6
reintentos con esperas de 1, 2, 4, 8, 16 y 32 s; los fallos definitivos no se reintentan. Agotados
los reintentos la clave queda ``FALTANTE``. Las consultas simultáneas se limitan por respeto al SRI.
"""

import threading
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from sri_descargas.application.ports.authorization_service import AuthorizationService
from sri_descargas.domain.authorization_errors import (
    RetriesExhaustedError,
    TransientAuthorizationError,
)
from sri_descargas.domain.authorization_response import AuthorizationResponse, CountedAuthorization

DEFAULT_MAX_RETRIES = 6
DEFAULT_BASE_DELAY_SECONDS = 1.0
DEFAULT_MAX_DELAY_SECONDS = 32.0
DEFAULT_CONCURRENCY = 5


@dataclass(frozen=True)
class RetryResult[T]:
    """Valor de una operación y los intentos que hicieron falta."""

    value: T
    attempts: int


class RetryPolicy:
    """Reintenta una operación ante ``TransientAuthorizationError`` con espera creciente."""

    def __init__(
        self,
        max_retries: int = DEFAULT_MAX_RETRIES,
        base_delay: float = DEFAULT_BASE_DELAY_SECONDS,
        max_delay: float = DEFAULT_MAX_DELAY_SECONDS,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        """Define los reintentos, las esperas y la pausa (inyectable para probar sin esperar).

        Args:
            max_retries: Reintentos tras el primer intento; por defecto 6 (7 intentos en total).
            base_delay: Espera antes del primer reintento, en segundos; se duplica en cada uno.
            max_delay: Espera máxima entre intentos, en segundos.
            sleep: Pausa entre intentos.

        Raises:
            ValueError: Si los reintentos o las esperas no son válidos.
        """
        if max_retries < 0:
            raise ValueError("Los reintentos no pueden ser negativos.")
        if base_delay <= 0 or max_delay < base_delay:
            raise ValueError("La espera inicial debe ser positiva y no mayor que la espera máxima.")
        self._max_retries = max_retries
        self._base_delay = base_delay
        self._max_delay = max_delay
        self._sleep = sleep

    def run[T](self, operation: Callable[[], T]) -> RetryResult[T]:
        """Ejecuta la operación y la reintenta si falla de forma transitoria.

        Raises:
            RetriesExhaustedError: Si todos los intentos fallaron de forma transitoria.
        """
        attempts = 0
        while True:
            attempts += 1
            try:
                return RetryResult(operation(), attempts)
            except TransientAuthorizationError as error:
                if attempts > self._max_retries:
                    raise RetriesExhaustedError(attempts, error.reason) from error
                self._sleep(min(self._base_delay * 2 ** (attempts - 1), self._max_delay))


class ConcurrencyLimiter:
    """Limita cuántas consultas al SRI pueden estar en curso a la vez."""

    def __init__(self, limit: int = DEFAULT_CONCURRENCY) -> None:
        """Crea el límite de consultas simultáneas.

        Raises:
            ValueError: Si el límite no es positivo.
        """
        if limit < 1:
            raise ValueError("El límite de consultas simultáneas debe ser al menos 1.")
        self._semaphore = threading.BoundedSemaphore(limit)
        self._lock = threading.Lock()
        self._active = 0

    @property
    def active(self) -> int:
        """Consultas en curso en este momento."""
        with self._lock:
            return self._active

    @contextmanager
    def slot(self) -> Iterator[None]:
        """Reserva un cupo mientras dure el contexto y lo libera siempre, incluso si falla."""
        with self._semaphore:
            with self._lock:
                self._active += 1
            try:
                yield
            finally:
                with self._lock:
                    self._active -= 1


class RetryingAuthorizationService:
    """Decora un ``AuthorizationService`` con reintentos y límite de consultas simultáneas."""

    def __init__(
        self,
        inner: AuthorizationService,
        policy: RetryPolicy,
        limiter: ConcurrencyLimiter | None = None,
    ) -> None:
        """Recibe el servicio, la política de reintentos y, si se quiere, el límite."""
        self._inner = inner
        self._policy = policy
        self._limiter = limiter or ConcurrencyLimiter()

    def authorize(self, access_key: str) -> AuthorizationResponse:
        """Consulta la autorización reintentando los fallos transitorios."""
        return self.authorize_counted(access_key).response

    def authorize_counted(self, access_key: str) -> CountedAuthorization:
        """Consulta la autorización e informa cuántos intentos hicieron falta."""

        def attempt() -> AuthorizationResponse:
            with self._limiter.slot():
                return self._inner.authorize(access_key)

        result = self._policy.run(attempt)
        return CountedAuthorization(result.value, result.attempts)
