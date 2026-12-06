"""Tests for the release update checker (no network)."""

from __future__ import annotations

import pytest

from distill_align.core import update_checker


class _FakeResponse:
    """Minimal stand-in for an httpx response carrying a GitHub release."""

    def __init__(self, payload: dict[str, object]) -> None:
        self._payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict[str, object]:
        return self._payload


@pytest.fixture(autouse=True)
def _allow_checks(monkeypatch: pytest.MonkeyPatch):
    """The check is skipped when CI is set; tests run without it."""
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("DISTILL_NO_UPDATE_CHECK", raising=False)


def test_parse_version_ignores_prefix_and_prerelease():
    assert update_checker._parse_version("v1.0.0") == (1, 0, 0)
    assert update_checker._parse_version("1.2") == (1, 2)
    assert update_checker._parse_version("1.0.0rc1") == (1, 0, 0)


def test_check_returns_none_in_ci(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("CI", "true")
    assert update_checker.check_latest_version() is None


def test_check_returns_none_when_opted_out(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("DISTILL_NO_UPDATE_CHECK", "1")
    assert update_checker.check_latest_version() is None


def test_check_reports_a_newer_release(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(update_checker.httpx, "get", lambda *a, **k: _FakeResponse({"tag_name": "v99.0.0"}))
    assert update_checker.check_latest_version() == "99.0.0"


def test_check_ignores_the_current_release(monkeypatch: pytest.MonkeyPatch):
    from distill_align import __version__

    monkeypatch.setattr(
        update_checker.httpx, "get", lambda *a, **k: _FakeResponse({"tag_name": f"v{__version__}"})
    )
    assert update_checker.check_latest_version() is None


def test_check_swallows_network_and_parse_errors(monkeypatch: pytest.MonkeyPatch):
    def boom(*args: object, **kwargs: object) -> None:
        raise RuntimeError("network down")

    monkeypatch.setattr(update_checker.httpx, "get", boom)
    assert update_checker.check_latest_version() is None

    monkeypatch.setattr(update_checker.httpx, "get", lambda *a, **k: _FakeResponse({"unexpected": True}))
    assert update_checker.check_latest_version() is None
