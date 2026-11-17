"""Rutas ``POST /v1/downloads`` y ``GET /v1/downloads/{job_id}``: crear y consultar trabajos.

Las rutas solo traducen: la lógica vive en los casos de uso y los errores del dominio se convierten
al formato único de error de la API. Exigen token Bearer.
"""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request, Response

from sri_descargas.application.job_errors import JobInProgressError, JobNotFoundError
from sri_descargas.application.use_cases.create_download_job import CreateDownloadJob
from sri_descargas.application.use_cases.get_download_job import GetDownloadJob
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.job_errors import InvalidDownloadRequestError
from sri_descargas.interfaces.api.auth import require_token
from sri_descargas.interfaces.api.errors import ApiError
from sri_descargas.interfaces.api.schemas.downloads import (
    CreateDownloadRequest,
    CreateDownloadResponse,
    DownloadJobResponse,
    active_job_details,
    to_job_response,
)

router = APIRouter(
    prefix="/v1/downloads",
    tags=["Trabajos de descarga"],
    dependencies=[Depends(require_token)],
)

_AUTH_RESPONSES: dict[int | str, dict[str, Any]] = {
    401: {
        "description": "Falta el token o fue rechazado (``TOKEN_MISSING``, ``TOKEN_INVALID``...)."
    },
    403: {"description": "El token no tiene permiso (``INSUFFICIENT_PERMISSIONS``)."},
    500: {"description": "Error inesperado (``INTERNAL_ERROR``)."},
}


def _create_use_case(request: Request) -> CreateDownloadJob:
    """Obtiene el caso de uso crear trabajo de la aplicación."""
    use_case: CreateDownloadJob = request.app.state.create_download_job
    return use_case


def _get_use_case(request: Request) -> GetDownloadJob:
    """Obtiene el caso de uso consultar trabajo de la aplicación."""
    use_case: GetDownloadJob = request.app.state.get_download_job
    return use_case


@router.post(
    "",
    status_code=202,
    response_model=CreateDownloadResponse,
    summary="Crear un trabajo de descarga",
    description=(
        "Valida los datos del cliente sin abrir el navegador, fija el rango efectivo (recorta "
        "``date_to`` a hoy si cae en el mes actual) y crea un trabajo en ``QUEUED`` que se ejecuta "
        "en segundo plano. Solo puede haber un trabajo activo: si ya hay uno responde ``409`` con "
        "su avance. La carpeta de destino y la de logs no se envían: se configuran al arrancar."
    ),
    responses={
        **_AUTH_RESPONSES,
        409: {"description": "Ya hay un trabajo activo (``JOB_IN_PROGRESS``) con su avance."},
        422: {"description": "Datos inválidos o campo desconocido (``INVALID_PARAMETERS``)."},
    },
)
def create_download(
    body: CreateDownloadRequest,
    response: Response,
    use_case: Annotated[CreateDownloadJob, Depends(_create_use_case)],
) -> CreateDownloadResponse:
    """Crea el trabajo y responde ``202`` con su identificador y rango efectivo."""
    try:
        job = use_case.execute(
            identification=body.identification,
            password=body.sri_password,
            date_from=body.date_from,
            date_to=body.date_to,
            voucher_types=body.voucher_types,
            download_mode=body.download_mode,
        )
    except InvalidDownloadRequestError as error:
        raise ApiError(ErrorCode.INVALID_PARAMETERS, " ".join(error.reasons)) from error
    except JobInProgressError as error:
        details = active_job_details(error.active)
        active = details["active_job"]
        message = (
            f"Ya hay una descarga en curso ({active['identification']}, {active['percentage']} %). "
            "Espere a que termine o cancélela antes de iniciar otra."
        )
        raise ApiError(ErrorCode.JOB_IN_PROGRESS, message, details) from error
    response.headers["Location"] = f"/v1/downloads/{job.job_id}"
    return CreateDownloadResponse(
        job_id=job.job_id,
        status=job.status,
        effective_date_from=job.effective_date_from,
        effective_date_to=job.effective_date_to,
    )


@router.get(
    "/{job_id}",
    response_model=DownloadJobResponse,
    summary="Consultar un trabajo de descarga",
    description=(
        "Devuelve el estado, el paso en curso, el mes y el día en proceso, el progreso, la hora de "
        "inicio, el tiempo transcurrido y el estimado restante, el rango efectivo y, al terminar, "
        "el resumen y el error. Consultarlo periódicamente hasta que el trabajo termine."
    ),
    responses={
        **_AUTH_RESPONSES,
        404: {"description": "No existe un trabajo con ese identificador (``JOB_NOT_FOUND``)."},
    },
)
def get_download(
    job_id: str,
    use_case: Annotated[GetDownloadJob, Depends(_get_use_case)],
) -> DownloadJobResponse:
    """Devuelve el trabajo con su progreso calculado al momento de consultarlo."""
    try:
        snapshot = use_case.execute(job_id)
    except JobNotFoundError as error:
        raise ApiError(ErrorCode.JOB_NOT_FOUND) from error
    return to_job_response(snapshot)
