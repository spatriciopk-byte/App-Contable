"""Pruebas unitarias del cálculo de progreso: porcentaje, tiempos y estimación (MD-003)."""

from dataclasses import replace
from datetime import date, timedelta

import pytest

from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.job_models import Progress
from sri_descargas.domain.progress_estimator import MIN_PROCESSED_FOR_ESTIMATE, compute_progress
from tests.unit.job_fakes import PASSWORD, START, summary


def make_job() -> DownloadJob:
    return DownloadJob(
        job_id="3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34",
        kind=JobKind.DOWNLOAD,
        identification="1710034065",
        password=PASSWORD,
        date_from=date(2026, 3, 1),
        date_to=date(2026, 3, 31),
        effective_date_from=date(2026, 3, 1),
        effective_date_to=date(2026, 3, 31),
        voucher_types=("01",),
        download_mode=DownloadMode.PENDING,
        created_at=START,
    )


def downloading(total: int | None, remaining: int | None, downloaded: int = 0) -> Progress:
    base = Progress.initial().with_step(ProgressStep.DOWNLOADING_XML, "Descargando XML")
    return replace(base, total=total, remaining=remaining, downloaded=downloaded)


def running_job(progress: Progress) -> DownloadJob:
    job = make_job()
    job.start(START)
    job.update_progress(progress)
    if progress.step is ProgressStep.DOWNLOADING_XML:
        job.mark_downloading_started(START)
    return job


@pytest.mark.tc("US-002/TC-026")
def test_un_trabajo_en_cola_no_tiene_tiempo_transcurrido_ni_estimacion() -> None:
    progress = compute_progress(make_job(), START + timedelta(seconds=30))

    assert progress.elapsed_seconds is None
    assert progress.estimated_remaining_seconds is None
    assert (progress.percentage, progress.total, progress.remaining) == (0, None, None)


@pytest.mark.tc("US-002/TC-026")
def test_el_tiempo_transcurrido_cuenta_desde_el_inicio() -> None:
    job = running_job(Progress.initial())

    assert compute_progress(job, START + timedelta(seconds=214)).elapsed_seconds == 214


def test_el_tiempo_transcurrido_incluye_el_captcha_y_queda_fijo_al_terminar() -> None:
    job = running_job(Progress.initial())
    job.request_captcha()
    job.resume_after_captcha()
    job.complete(summary(), START + timedelta(seconds=100))

    assert compute_progress(job, START + timedelta(seconds=999)).elapsed_seconds == 100


@pytest.mark.tc("US-002/TC-026")
@pytest.mark.parametrize(
    ("total", "remaining", "expected"),
    [(412, 322, 21), (100, 100, 0), (100, 1, 99), (3, 2, 33), (None, None, 0), (0, 0, 100)],
)
def test_el_porcentaje_es_el_piso_de_las_claves_procesadas(
    total: int | None, remaining: int | None, expected: int
) -> None:
    job = running_job(downloading(total, remaining))

    assert compute_progress(job, START).percentage == expected


@pytest.mark.tc("US-002/TC-027")
def test_sin_total_conocido_no_hay_estimacion() -> None:
    job = running_job(downloading(None, None))

    assert compute_progress(job, START + timedelta(seconds=60)).estimated_remaining_seconds is None


@pytest.mark.tc("US-002/TC-027")
@pytest.mark.parametrize("processed", [0, 1, 4])
def test_con_menos_de_cinco_claves_procesadas_no_hay_estimacion(processed: int) -> None:
    assert MIN_PROCESSED_FOR_ESTIMATE == 5
    job = running_job(downloading(100, 100 - processed))

    assert compute_progress(job, START + timedelta(seconds=60)).estimated_remaining_seconds is None


@pytest.mark.tc("US-002/TC-028")
def test_a_partir_de_cinco_claves_la_estimacion_usa_el_ritmo_del_trabajo() -> None:
    job = running_job(downloading(100, 60, downloaded=40))

    # 40 claves en 40 s son 1 clave/s: faltan 60 → 60 s
    assert compute_progress(job, START + timedelta(seconds=40)).estimated_remaining_seconds == 60


def test_la_estimacion_se_redondea_hacia_arriba() -> None:
    job = running_job(downloading(100, 95, downloaded=5))

    # 5 claves en 3 s: ritmo 5/3; faltan 95 → 57 s
    assert compute_progress(job, START + timedelta(seconds=3)).estimated_remaining_seconds == 57


def test_sin_tiempo_transcurrido_en_la_descarga_no_hay_estimacion() -> None:
    job = running_job(downloading(100, 90, downloaded=10))

    assert compute_progress(job, START).estimated_remaining_seconds is None


@pytest.mark.parametrize(
    "step",
    [ProgressStep.LOGGING_IN, ProgressStep.FETCHING_LISTINGS, ProgressStep.GENERATING_OUTPUTS],
)
def test_fuera_de_la_descarga_de_xml_no_hay_estimacion(step: ProgressStep) -> None:
    progress = replace(downloading(100, 50, downloaded=50), step=step)
    job = running_job(progress)

    assert compute_progress(job, START + timedelta(seconds=60)).estimated_remaining_seconds is None


def test_un_trabajo_completado_queda_al_cien_por_ciento_y_sin_faltantes_por_procesar() -> None:
    job = running_job(downloading(10, 3, downloaded=7))
    job.update_progress(replace(job.progress, step=ProgressStep.FINISHED))
    job.complete(summary(missing=3), START + timedelta(seconds=50))

    progress = compute_progress(job, START + timedelta(seconds=999))

    assert (progress.percentage, progress.remaining, progress.estimated_remaining_seconds) == (
        100,
        0,
        0,
    )
    assert job.status is JobStatus.COMPLETED


def test_un_trabajo_fallido_conserva_los_contadores_alcanzados() -> None:
    job = running_job(downloading(100, 70, downloaded=30))
    job.update_progress(replace(job.progress, step=ProgressStep.FINISHED))
    job.cancel(None, START + timedelta(seconds=10))

    progress = compute_progress(job, START + timedelta(seconds=999))

    assert (progress.percentage, progress.remaining, progress.downloaded) == (30, 70, 30)
    assert progress.estimated_remaining_seconds == 0
