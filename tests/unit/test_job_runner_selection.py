"""Pruebas unitarias de la elección del ejecutor (real o simulado) al crear la aplicación."""

from pathlib import Path

import pytest

from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.domain.enums.runner_kind_enum import RunnerKind
from sri_descargas.infrastructure.config.app_settings import AppSettings
from sri_descargas.infrastructure.memory.in_memory_key_state_repository import (
    InMemoryKeyStateRepository,
)
from sri_descargas.infrastructure.real_job_runner import RealJobRunner
from sri_descargas.infrastructure.simulation.simulated_job_runner import SimulatedJobRunner
from sri_descargas.infrastructure.sri_portal.playwright_screenshot_capturer import (
    PlaywrightScreenshotCapturer,
)
from sri_descargas.interfaces.api.app import choose_job_runner, create_app
from tests.unit.job_fakes import FixedClock, ScriptedRunner

_ALLOWLIST = Allowlist(allowed_domains=("cel.sri.gob.ec", "srienlinea.sri.gob.ec"))


def _settings(tmp_path: Path, runner: RunnerKind) -> AppSettings:
    return AppSettings(
        host="127.0.0.1",
        port=8800,
        allowlist_file=tmp_path / "lista.toml",
        output_dir=tmp_path / "salida",
        logs_dir=tmp_path / "logs",
        profiles_dir=tmp_path / "perfiles",
        runner=runner,
        listing_max_bytes=5_242_880,
    )


def _choose(tmp_path: Path, runner: RunnerKind, allowlist: Allowlist | None = _ALLOWLIST) -> object:
    return choose_job_runner(
        _settings(tmp_path, runner),
        allowlist,
        FixedClock(),
        InMemoryKeyStateRepository(),
        PlaywrightScreenshotCapturer(),
    )


def test_the_simulated_runner_is_chosen_when_the_configuration_says_so(tmp_path: Path) -> None:
    assert isinstance(_choose(tmp_path, RunnerKind.SIMULATED), SimulatedJobRunner)


def test_the_real_runner_is_chosen_when_the_configuration_says_so(tmp_path: Path) -> None:
    assert isinstance(_choose(tmp_path, RunnerKind.REAL), RealJobRunner)


def test_the_real_runner_needs_the_domain_allowlist(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="lista blanca"):
        _choose(tmp_path, RunnerKind.REAL, allowlist=None)


def test_without_settings_the_simulated_runner_is_used() -> None:
    chosen = choose_job_runner(
        None, None, FixedClock(), InMemoryKeyStateRepository(), PlaywrightScreenshotCapturer()
    )

    assert isinstance(chosen, SimulatedJobRunner)


def test_an_injected_runner_wins_over_the_configuration(tmp_path: Path) -> None:
    app = create_app(
        job_runner=ScriptedRunner(),
        settings=_settings(tmp_path, RunnerKind.REAL),
        allowlist=_ALLOWLIST,
        clock=FixedClock(),
    )

    assert app.state.job_scheduler is not None


def test_creating_the_app_in_real_mode_builds_the_runner_without_opening_a_browser(
    tmp_path: Path,
) -> None:
    app = create_app(
        settings=_settings(tmp_path, RunnerKind.REAL), allowlist=_ALLOWLIST, clock=FixedClock()
    )

    assert app.state.job_scheduler is not None
    assert not (tmp_path / "perfiles").exists()
