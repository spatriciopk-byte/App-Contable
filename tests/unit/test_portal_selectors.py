"""Pruebas unitarias del módulo único de URLs y selectores del portal (security/CR-004)."""

import re
from pathlib import Path
from urllib.parse import urlparse

import pytest

from sri_descargas.infrastructure.sri_portal import portal_selectors as portal

_SRC = Path(__file__).resolve().parents[2] / "src" / "sri_descargas"
_SELECTORS_MODULE = _SRC / "infrastructure" / "sri_portal" / "portal_selectors.py"
_LITERAL_PORTAL = re.compile(
    r"srienlinea\.sri\.gob\.ec"
    r"|\.(fill|click|locator|wait_for_selector|query_selector|select_option)\(\s*[rf]?[\"']"
    r"|get_by_(text|role|label|placeholder)\("
    r"|frmPrincipal"
)


@pytest.mark.parametrize("url", [portal.PROFILE_URL, portal.RECEIVED_VOUCHERS_URL])
def test_the_urls_point_to_the_sri_portal_over_https(url: str) -> None:
    parsed = urlparse(url)

    assert parsed.scheme == "https"
    assert parsed.hostname == "srienlinea.sri.gob.ec"


@pytest.mark.parametrize(
    "selectors",
    [portal.LOGIN_USER_SELECTORS, portal.LOGIN_PASSWORD_SELECTORS, portal.LOGIN_SUBMIT_SELECTORS],
)
def test_the_login_selectors_offer_at_least_one_candidate(selectors: tuple[str, ...]) -> None:
    assert selectors
    assert all(selector.strip() for selector in selectors)


@pytest.mark.parametrize(
    "selector",
    [
        portal.YEAR_SELECTOR,
        portal.MONTH_SELECTOR,
        portal.DAY_SELECTOR,
        portal.VOUCHER_TYPE_SELECTOR,
        portal.SEARCH_BUTTON_SELECTOR,
        portal.DOWNLOAD_LINK_SELECTOR,
        portal.MESSAGES_SELECTOR,
        portal.MESSAGE_TEXT_SELECTOR,
    ],
)
def test_the_query_selectors_are_not_empty(selector: str) -> None:
    assert selector.strip()


def test_the_query_form_selectors_are_distinct() -> None:
    selectors = [
        portal.YEAR_SELECTOR,
        portal.MONTH_SELECTOR,
        portal.DAY_SELECTOR,
        portal.VOUCHER_TYPE_SELECTOR,
        portal.SEARCH_BUTTON_SELECTOR,
        portal.DOWNLOAD_LINK_SELECTOR,
    ]

    assert len(set(selectors)) == len(selectors)


def test_no_other_source_file_has_portal_urls_or_selectors() -> None:
    offenders = [
        path.relative_to(_SRC).as_posix()
        for path in _SRC.rglob("*.py")
        if path != _SELECTORS_MODULE and _LITERAL_PORTAL.search(path.read_text(encoding="utf-8"))
    ]

    assert offenders == []
