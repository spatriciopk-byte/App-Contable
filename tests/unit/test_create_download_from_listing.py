"""Pruebas unitarias del caso de uso crear trabajo desde un listado subido del SRI."""

from datetime import date

import pytest

from sri_descargas.application.job_errors import JobInProgressError
from sri_descargas.application.use_cases.create_download_from_listing import (
    CreateDownloadFromListing,
)
from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.job_errors import (
    InvalidDownloadRequestError,
    InvalidListingFileError,
    ListingIdentificationMismatchError,
)
from sri_descargas.infrastructure.memory.in_memory_job_repository import InMemoryJobRepository
from tests.unit.access_key_support import make_access_key
from tests.unit.job_fakes import FixedClock, RecordingScheduler
from tests.unit.listing_support import COLUMNS, build_listing, build_row
from tests.unit.test_download_job import make_job

_RUC = make_job().identification
_FEBRUARY = make_access_key(date(2026, 2, 3), "01", 1)
_MARCH = make_access_key(date(2026, 3, 28), "01", 2)
_CREDIT_NOTE = make_access_key(date(2026, 3, 10), "04", 3)


def _listing(*keys: str, recipient: str = _RUC) -> bytes:
    return build_listing([build_row(key, recipient=recipient) for key in keys])


def _build() -> tuple[CreateDownloadFromListing, InMemoryJobRepository, RecordingScheduler]:
    repository, scheduler, clock = InMemoryJobRepository(), RecordingScheduler(), FixedClock()
    ids = iter(f"job-{n}" for n in range(1, 10))
    use_case = CreateDownloadFromListing(repository, scheduler, clock, lambda: next(ids))
    return use_case, repository, scheduler


@pytest.mark.tc("US-015/TC-001")
def test_it_creates_a_queued_listing_job_and_hands_it_to_the_scheduler() -> None:
    use_case, repository, scheduler = _build()

    job = use_case.execute(_listing(_MARCH, _CREDIT_NOTE, _FEBRUARY))

    assert (job.job_id, job.kind, job.status) == ("job-1", JobKind.LISTING, JobStatus.QUEUED)
    assert (job.password, job.identification) == (None, _RUC)
    assert repository.get("job-1") is job
    assert scheduler.scheduled == [job]


@pytest.mark.tc("US-015/TC-003")
def test_the_period_and_the_types_come_from_the_keys_of_the_file() -> None:
    use_case, *_ = _build()

    job = use_case.execute(_listing(_MARCH, _CREDIT_NOTE, _FEBRUARY))

    assert (job.date_from, job.effective_date_from) == (date(2026, 2, 3), date(2026, 2, 3))
    assert (job.date_to, job.effective_date_to) == (date(2026, 3, 28), date(2026, 3, 28))
    assert job.voucher_types == ("01", "04")
    assert job.download_mode is DownloadMode.PENDING


@pytest.mark.tc("US-015/TC-004")
def test_the_job_carries_each_valid_key_once_and_the_invalid_ones_apart() -> None:
    use_case, *_ = _build()

    job = use_case.execute(_listing(_MARCH, _FEBRUARY, _MARCH, "12345"))

    assert job.keys_to_query == (_MARCH, _FEBRUARY)
    assert [key.access_key for key in job.invalid_keys] == ["12345"]


def test_the_download_mode_is_taken_from_the_request() -> None:
    use_case, *_ = _build()

    assert use_case.execute(_listing(_MARCH), download_mode="ALL").download_mode is DownloadMode.ALL


def test_it_accepts_an_identification_that_matches_the_recipient() -> None:
    use_case, *_ = _build()

    assert use_case.execute(_listing(_MARCH), identification=_RUC).identification == _RUC


@pytest.mark.tc("US-015/TC-009")
def test_it_rejects_an_identification_that_does_not_match_the_recipient_and_masks_it() -> None:
    use_case, repository, scheduler = _build()

    with pytest.raises(ListingIdentificationMismatchError) as caught:
        use_case.execute(_listing(_MARCH), identification="0102030400")

    assert _RUC not in str(caught.value)
    assert _RUC[:2] in str(caught.value)
    assert scheduler.scheduled == []
    assert repository.get("job-1") is None


@pytest.mark.parametrize(
    ("identification", "mode"), [("12345", None), (None, "NONE"), (None, "all")]
)
@pytest.mark.tc("US-015/TC-015")
def test_it_rejects_invalid_form_fields_before_reading_the_file(
    identification: str | None, mode: str | None
) -> None:
    use_case, *_ = _build()

    with pytest.raises(InvalidDownloadRequestError):
        use_case.execute(b"no es un listado", identification=identification, download_mode=mode)


@pytest.mark.parametrize("content", [b"", b"   \n  "])
@pytest.mark.tc("US-015/TC-006")
def test_it_rejects_an_empty_file(content: bytes) -> None:
    use_case, *_ = _build()

    with pytest.raises(InvalidListingFileError):
        use_case.execute(content)


@pytest.mark.tc("US-015/TC-005")
def test_it_names_the_missing_columns_of_the_header() -> None:
    use_case, *_ = _build()
    columns = [column for column in COLUMNS if column != "IDENTIFICACION_RECEPTOR"]
    content = build_listing([build_row(_MARCH)], columns=columns)

    with pytest.raises(InvalidListingFileError, match="IDENTIFICACION_RECEPTOR"):
        use_case.execute(content)


@pytest.mark.tc("US-015/TC-006")
def test_it_rejects_a_file_without_any_valid_key() -> None:
    use_case, repository, _ = _build()

    with pytest.raises(InvalidListingFileError):
        use_case.execute(_listing("12345", "67890"))

    assert repository.get("job-1") is None


@pytest.mark.tc("US-015/TC-008")
def test_it_rejects_a_file_with_more_than_one_recipient_without_repeating_them() -> None:
    use_case, *_ = _build()
    content = build_listing(
        [build_row(_MARCH, recipient=_RUC), build_row(_FEBRUARY, recipient="0102030400")]
    )

    with pytest.raises(InvalidListingFileError, match="2 receptores") as caught:
        use_case.execute(content)

    assert _RUC not in str(caught.value)


def test_it_rejects_a_row_with_a_key_and_no_recipient() -> None:
    use_case, *_ = _build()
    content = build_listing([build_row(_MARCH, recipient=""), build_row(_FEBRUARY, recipient="")])

    with pytest.raises(InvalidListingFileError, match="sin identificación"):
        use_case.execute(content)


def test_it_rejects_a_recipient_that_is_not_a_valid_identification() -> None:
    use_case, *_ = _build()

    with pytest.raises(InvalidListingFileError, match="cédula ni un RUC"):
        use_case.execute(_listing(_MARCH, recipient="1234567890"))


@pytest.mark.tc("US-015/TC-011")
def test_another_active_job_blocks_the_new_one_and_nothing_is_scheduled() -> None:
    use_case, repository, scheduler = _build()
    first = use_case.execute(_listing(_MARCH))

    with pytest.raises(JobInProgressError) as caught:
        use_case.execute(_listing(_FEBRUARY))

    assert caught.value.active.job.job_id == first.job_id
    assert scheduler.scheduled == [first]
    assert repository.get("job-2") is None
