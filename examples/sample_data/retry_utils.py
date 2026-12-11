"""Retry helpers for outbound HTTP calls.

The functions here are deliberately small and dependency free so they can be
used by the API service, the workers, and one-off scripts.
"""

from __future__ import annotations

import asyncio
import random
from collections.abc import Awaitable, Callable
from typing import TypeVar

import httpx

T = TypeVar("T")

RETRYABLE_STATUS = frozenset({408, 425, 429, 500, 502, 503, 504})


class RetryExhausted(RuntimeError):
    """Raised when every attempt failed."""

    def __init__(self, attempts: int, last_error: BaseException) -> None:
        super().__init__(f"gave up after {attempts} attempts: {last_error}")
        self.attempts = attempts
        self.last_error = last_error


def backoff_delay(attempt: int, base: float = 0.5, cap: float = 8.0) -> float:
    """Exponential backoff with full jitter.

    ``attempt`` is 0-based: 0 -> up to 0.5s, 1 -> up to 1s, 2 -> up to 2s ...
    """
    ceiling = min(cap, base * (2**attempt))
    return random.uniform(0, ceiling)


def is_retryable(response: httpx.Response) -> bool:
    """True when the status code is worth retrying."""
    return response.status_code in RETRYABLE_STATUS


async def request_with_retry(
    client: httpx.AsyncClient,
    method: str,
    url: str,
    *,
    attempts: int = 4,
    on_retry: Callable[[int, float], None] | None = None,
    **kwargs: object,
) -> httpx.Response:
    """Send a request, retrying retryable statuses and transport errors."""
    last: BaseException | None = None
    for attempt in range(attempts):
        try:
            response = await client.request(method, url, **kwargs)  # type: ignore[arg-type]
            if not is_retryable(response):
                response.raise_for_status()
                return response
            last = httpx.HTTPStatusError(
                f"retryable status {response.status_code}",
                request=response.request,
                response=response,
            )
        except (httpx.TransportError, httpx.TimeoutException) as exc:
            last = exc

        if attempt == attempts - 1:
            break
        delay = backoff_delay(attempt)
        if on_retry is not None:
            on_retry(attempt + 1, delay)
        await asyncio.sleep(delay)

    raise RetryExhausted(attempts, last or RuntimeError("no response"))


async def gather_limited(
    factories: list[Callable[[], Awaitable[T]]],
    limit: int = 8,
) -> list[T]:
    """Run awaitables with a concurrency limit, preserving input order."""
    semaphore = asyncio.Semaphore(limit)

    async def run(factory: Callable[[], Awaitable[T]]) -> T:
        async with semaphore:
            return await factory()

    return await asyncio.gather(*(run(factory) for factory in factories))
