"""
Release update checker for Distill-Align.

Distill-Align is distributed through GitHub Releases (not PyPI), so the latest
release tag is the version to compare against. Respects
``DISTILL_NO_UPDATE_CHECK`` and ``CI`` environment variables to opt out.
Silently handles all network errors — never blocks or crashes the application.
"""

import os
import re

import httpx
from loguru import logger

from .. import __version__

RELEASES_URL = "https://api.github.com/repos/omarjson/Distill-Align/releases/latest"
RELEASES_PAGE = "https://github.com/omarjson/Distill-Align/releases/latest"
REQUEST_TIMEOUT = 3.0  # seconds


def _parse_version(v: str) -> tuple[int, ...]:
    """Parse a release tag into a comparison-safe tuple.

    ``"v1.0.0"`` → ``(1, 0, 0)``; a pre-release suffix is ignored, so
    ``1.0.0rc1`` compares equal to ``1.0.0`` instead of looking newer.
    """
    numbers = re.findall(r"\d+", v.strip().lstrip("vV"))
    return tuple(int(number) for number in numbers[:3])


def check_latest_version() -> str | None:
    """Check the latest GitHub Release for a newer version of Distill-Align.

    Returns:
        The latest version string if newer than the installed version,
        otherwise ``None``.

    The check is skipped entirely when the ``DISTILL_NO_UPDATE_CHECK`` or
    ``CI`` environment variable is set (to any value). All network and parsing
    errors are silently swallowed — a failure is treated as "no update
    available".
    """
    if os.environ.get("DISTILL_NO_UPDATE_CHECK") or os.environ.get("CI"):
        return None

    try:
        response = httpx.get(
            RELEASES_URL,
            timeout=REQUEST_TIMEOUT,
            follow_redirects=True,
            headers={"Accept": "application/vnd.github+json"},
        )
        response.raise_for_status()
        data = response.json()
    except Exception:
        logger.debug("Update check failed (network or parse error)")
        return None

    try:
        latest = str(data["tag_name"]).strip().lstrip("vV")
    except (KeyError, TypeError):
        logger.debug("Update check failed: unexpected release response format")
        return None

    installed = _parse_version(__version__)
    available = _parse_version(latest)

    if available > installed:
        logger.info("Update available: v{} → v{}", __version__, latest)
        return latest

    return None
