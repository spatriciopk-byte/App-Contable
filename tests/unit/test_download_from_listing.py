"""Pruebas unitarias del servicio compartido DownloadFromListing con dobles de SRI y almacén."""

from dataclasses import replace
from pathlib import Path
from threading import Event

import pytest

from sri_descargas.application.use_cases.download_from_listing import DownloadFromListing
from sri_descargas.application.use_cases.download_voucher_xml import DownloadVoucherXml
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.infrastructure.filesystem.output_layout import OutputLayout
from sri_descargas.infrastructure.memory.in_memory_key_state_repository import (
    InMemoryKeyStateRepository,
)
from tests.unit.real_runner_support import (
    NOT_AUTHORIZED,
    EventLog,
    MemoryStore,
    ScriptedAuthorization,
    StepReporter,
    invalid_key,
    march_key,
    retry_job,
)
from tests.unit.test_download_job import make_job

_K1, _K2, _K3 = march_key(5, 1), march_key(10, 2), march_key(20, 3)
_RUC = make_job().identification


class _Service:
    """Arma el servicio con dobles y deja a mano lo que las pruebas comprueban."""

    def __init__(
        self,
        tmp_path: Path,
        responses: dict | None = None,
        store: MemoryStore | None = None,
        key_states: InMemoryKeyStateRepository | None = None,
        cancel: Event | None = None,
    ) -> None:
        self.authorization = ScriptedAuthorization(EventLog(), responses)
        self.store = store or MemoryStore()
        self.key_states = key_states or InMemoryKeyStateRepository()
        self.reporter = StepReporter()
        self.cancel = cancel or Event()
        download = DownloadVoucherXml(self.authorization, self.store, None, max_workers=1)
        self.service = DownloadFromListing(
            download, self.key_states, OutputLayout(tmp_path).month_directory
        )

    def run(self, valid, invalid=(), job=None):  # noqa: ANN001, ANN201
        return self.service.execute(job or make_job(), valid, invalid, self.reporter, self.cancel)


def test_it_downloads_the_selected_keys_and_reconciles_the_summary(tmp_path: Path) -> None:
    service = _Service(tmp_path, responses={_K3: NOT_AUTHORIZED})

    summary = service.run([_K1, _K2, _K3], [invalid_key()])

    totals = summary.totals
    assert (totals.listed, totals.invalid, totals.valid) == (4, 1, 3)
    assert (totals.downloaded, totals.not_authorized, totals.missing) == (2, 1, 0)


def test_it_records_the_state_of_every_key_for_the_client(tmp_path: Path) -> None:
    service = _Service(tmp_path, responses={_K3: NOT_AUTHORIZED})

    service.run([_K1, _K3], [invalid_key()])

    assert service.key_states.states_for(_RUC) == {
        _K1: KeyFinalStatus.DOWNLOADED,
        _K3: KeyFinalStatus.NOT_AUTHORIZED,
        "12345": KeyFinalStatus.INVALID,
    }


def test_the_mode_of_the_job_decides_which_keys_are_queried(tmp_path: Path) -> None:
    first = _Service(tmp_path, responses={_K2: NOT_AUTHORIZED})
    first.run([_K1, _K2])
    second = _Service(tmp_path, key_states=first.key_states)

    second.run([_K1, _K2], job=replace(make_job(), download_mode=DownloadMode.FAILED_ONLY))

    assert second.authorization.calls == [_K2]


def test_a_retry_job_queries_exactly_the_keys_it_carries(tmp_path: Path) -> None:
    first = _Service(tmp_path)
    first.run([_K1])
    second = _Service(tmp_path, key_states=first.key_states)

    second.run([_K1, _K1], job=retry_job([_K1]))

    assert second.authorization.calls == [_K1]


def test_the_output_folders_list_the_months_with_downloaded_files(tmp_path: Path) -> None:
    service = _Service(tmp_path)

    summary = service.run([_K1, _K2])

    assert [o.month for o in summary.outputs] == ["2026-03"]
    assert summary.outputs[0].directory == str(tmp_path / _RUC / "2026-03")


def test_progress_and_audit_steps_are_reported_without_secrets(tmp_path: Path) -> None:
    service = _Service(tmp_path)

    service.run([_K1, _K2])

    steps = [p.step for p in service.reporter.progress]
    assert ProgressStep.DOWNLOADING_XML in steps
    assert steps[-1] is ProgressStep.GENERATING_OUTPUTS
    names = [name for _, name, _, _ in service.reporter.steps]
    assert {"descarga-xml", "conciliacion"} <= set(names)
    assert all(status is not AuditStatus.ERROR for _, _, status, _ in service.reporter.steps)


def test_a_cancelled_job_downloads_nothing_and_does_not_require_balanced_totals(
    tmp_path: Path,
) -> None:
    cancel = Event()
    cancel.set()
    service = _Service(tmp_path, cancel=cancel)

    summary = service.run([_K1, _K2])

    assert service.authorization.calls == []
    assert summary.totals.downloaded == 0


def test_a_storage_error_keeps_the_partial_summary_in_the_failure(tmp_path: Path) -> None:
    service = _Service(tmp_path, store=MemoryStore(fail_from=2))

    with pytest.raises(JobFailedError) as caught:
        service.run([_K1, _K2, _K3])

    assert caught.value.code is ErrorCode.STORAGE_ERROR
    assert caught.value.summary is not None
    assert caught.value.summary.totals.downloaded == 1


@pytest.mark.tc("US-015/TC-014")
def test_a_downloaded_key_without_its_xml_is_downloaded_again_in_pending_mode(
    tmp_path: Path,
) -> None:
    service = _Service(tmp_path)
    service.run([_K1, _K2])
    service.store.saved.remove(_K1)  # el XML ya no está en disco
    service.authorization.calls.clear()

    service.run([_K1, _K2])

    assert service.authorization.calls == [_K1]


@pytest.mark.tc("US-015/TC-013")
def test_a_downloaded_key_with_its_xml_is_not_queried_again_in_pending_mode(
    tmp_path: Path,
) -> None:
    service = _Service(tmp_path)
    service.run([_K1, _K2])
    service.authorization.calls.clear()

    service.run([_K1, _K2])

    assert service.authorization.calls == []


@pytest.mark.tc("US-015/TC-014")
def test_all_mode_downloads_the_keys_whose_xml_is_missing(tmp_path: Path) -> None:
    service = _Service(tmp_path)
    service.run([_K1, _K2])
    service.store.saved.remove(_K2)
    service.authorization.calls.clear()

    service.run([_K1, _K2], job=replace(make_job(), download_mode=DownloadMode.ALL))

    assert service.authorization.calls == [_K2]
    assert _K2 in service.store.saved
