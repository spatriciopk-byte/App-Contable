"""Caso de uso DownloadVoucherXml: descarga y guarda el XML autorizado de una clave de acceso.

Reutiliza un XML ya guardado y válido sin consultar al web service; si no, consulta con reintentos,
clasifica la respuesta (``DESCARGADO``, ``NO_AUTORIZADO`` o ``FALTANTE``) y guarda el XML en la
carpeta del mes de emisión. Es el mismo flujo para cualquier tipo de comprobante: no hay ramas por
tipo (ADR-007). Un error de disco no se oculta: detiene el trabajo con ``STORAGE_ERROR``.
"""

import threading
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from sri_descargas.application.ports.authorization_service import CountedAuthorizationService
from sri_descargas.application.ports.job_runner import CancelSignal
from sri_descargas.application.ports.key_state_repository import KeyStateRepository
from sri_descargas.application.ports.voucher_xml_store import VoucherXmlStore
from sri_descargas.domain.access_key import issue_date, voucher_type_code
from sri_descargas.domain.authorization_errors import (
    AuthorizationServiceError,
    InvalidVoucherXmlError,
    RetriesExhaustedError,
)
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.existing_xml_state_enum import ExistingXmlState
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.enums.missing_reason_enum import MissingReason
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.job_models import NotDownloadedKey
from sri_descargas.domain.voucher_classification import KeyClassification, classify_authorization

DEFAULT_MAX_WORKERS = 5
_SERVICE_ERROR_MESSAGE = "El web service del SRI respondió con un error y no se pudo continuar."


@dataclass(frozen=True)
class KeyResult:
    """Resultado de descargar una clave.

    Attributes:
        access_key: Clave de acceso procesada.
        downloaded: ``True`` si su XML autorizado quedó guardado (o ya lo estaba).
        reused: ``True`` si se reutilizó un XML existente válido, sin consultar al SRI.
        attempts: Consultas hechas al web service; 0 si se reutilizó un XML.
        not_downloaded: La clave con su estado, motivo y mensaje del SRI si no se descargó.
    """

    access_key: str
    downloaded: bool
    reused: bool
    attempts: int
    not_downloaded: NotDownloadedKey | None


def _missing(access_key: str, reason: MissingReason, attempts: int) -> NotDownloadedKey:
    """Clave ``FALTANTE`` sin mensaje del SRI (la consulta no llegó a responder o el XML falló)."""
    return NotDownloadedKey(
        access_key=access_key,
        voucher_type=voucher_type_code(access_key),
        issue_date=issue_date(access_key),
        status=KeyFinalStatus.MISSING,
        reason=reason.value,
        sri_message=None,
        attempts=attempts,
    )


class DownloadVoucherXml:
    """Obtiene el XML autorizado de cada clave y deja su resultado."""

    def __init__(
        self,
        authorization: CountedAuthorizationService,
        store: VoucherXmlStore,
        key_states: KeyStateRepository | None = None,
        max_workers: int = DEFAULT_MAX_WORKERS,
    ) -> None:
        """Recibe las piezas por puerto.

        Args:
            authorization: Consulta con reintentos y límite de simultáneas.
            store: Guarda y revisa los XML por mes de emisión.
            key_states: Dónde registrar las claves no descargadas de un trabajo; opcional.
            max_workers: Claves que ``execute_all`` procesa a la vez; el límite de consultas
                simultáneas al SRI lo aplica ``authorization``.
        """
        self._authorization = authorization
        self._store = store
        self._key_states = key_states
        self._max_workers = max_workers

    def has_valid_xml(self, identification: str, access_key: str) -> bool:
        """Indica si la clave ya tiene en disco un XML autorizado válido."""
        return self._store.existing_state(identification, access_key) is ExistingXmlState.VALID

    def execute(self, identification: str, access_key: str) -> KeyResult:
        """Descarga una clave y devuelve su resultado.

        Raises:
            JobFailedError: ``STORAGE_ERROR`` si el disco no permite escribir, o
                ``SRI_UNAVAILABLE`` si el web service falla de forma definitiva.
        """
        if self._store.existing_state(identification, access_key) is ExistingXmlState.VALID:
            return KeyResult(access_key, True, True, 0, None)
        try:
            counted = self._authorization.authorize_counted(access_key)
        except RetriesExhaustedError as error:
            missing = _missing(access_key, MissingReason.NETWORK_EXHAUSTED, error.attempts)
            return KeyResult(access_key, False, False, error.attempts, missing)
        except AuthorizationServiceError as error:
            raise JobFailedError(ErrorCode.SRI_UNAVAILABLE, _SERVICE_ERROR_MESSAGE) from error
        classification = classify_authorization(counted.response)
        if not classification.downloaded:
            return self._not_downloaded(access_key, classification, counted.attempts)
        try:
            self._store.save(identification, access_key, counted.response)
        except InvalidVoucherXmlError:
            missing = _missing(access_key, MissingReason.INVALID_XML, counted.attempts)
            return KeyResult(access_key, False, False, counted.attempts, missing)
        return KeyResult(access_key, True, False, counted.attempts, None)

    def execute_all(
        self,
        job_id: str,
        identification: str,
        access_keys: Sequence[str],
        cancel: CancelSignal | None = None,
        on_result: Callable[[KeyResult], None] | None = None,
    ) -> tuple[KeyResult, ...]:
        """Descarga varias claves a la vez y registra las que no quedaron descargadas.

        Las claves que no se llegaron a procesar por una cancelación o por un error grave no
        aparecen en el resultado. Lo no descargado se registra siempre, incluso ante un error.

        Args:
            job_id: Trabajo al que pertenecen las claves.
            identification: Identificación del cliente.
            access_keys: Claves a descargar.
            cancel: Señal de cancelación; al activarse no se toman más claves.
            on_result: Se llama con el resultado de cada clave en cuanto termina, desde el hilo que
                la procesó (debe ser seguro entre hilos); permite guardar el estado y el avance
                sin esperar al final.

        Returns:
            Un resultado por clave procesada, en el orden recibido.

        Raises:
            JobFailedError: El primer error grave (``STORAGE_ERROR`` o ``SRI_UNAVAILABLE``).
        """
        stop = threading.Event()

        def work(access_key: str) -> KeyResult | None:
            if stop.is_set() or (cancel is not None and cancel.is_set()):
                return None
            try:
                result = self.execute(identification, access_key)
                if on_result is not None:
                    on_result(result)
                return result
            except Exception:
                stop.set()
                raise

        results: list[KeyResult] = []
        failure: Exception | None = None
        with ThreadPoolExecutor(max_workers=self._max_workers) as pool:
            futures = [pool.submit(work, key) for key in access_keys]
            for future in futures:
                try:
                    result = future.result()
                except Exception as error:  # se conserva el primero y se registra lo ya hecho
                    failure = failure or error
                    continue
                if result is not None:
                    results.append(result)
        if self._key_states is not None:
            missing = tuple(r.not_downloaded for r in results if r.not_downloaded is not None)
            self._key_states.record(job_id, missing)
        if failure is not None:
            raise failure
        return tuple(results)

    @staticmethod
    def _not_downloaded(
        access_key: str, classification: KeyClassification, attempts: int
    ) -> KeyResult:
        """Resultado de una clave que el SRI no autorizó o que no se encontró."""
        missing = classification.to_not_downloaded(access_key, attempts)
        return KeyResult(access_key, False, False, attempts, missing)
