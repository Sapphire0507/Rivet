"""Bounded retries for rejected inference requests only."""

import asyncio
import math
import time
from collections.abc import Callable
from email.utils import parsedate_to_datetime

from .config import Endpoint
from .gateway import Data, Provider, RateLimited, Reply, ServiceUnavailable


def retry_after(value: str) -> int | None:
    try:
        delay = float(value)
    except ValueError:
        try:
            delay = parsedate_to_datetime(value).timestamp() - time.time()
        except (ValueError, TypeError, OverflowError, OSError):
            return None
    if not math.isfinite(delay) or delay < 0:
        return None
    return max(1, math.ceil(delay))


async def chat_with_retry(
    provider: Provider,
    endpoint: Endpoint,
    messages: list[Data],
    tools: list[Data],
    notify: Callable[[Data], None],
    emit: Callable[[str], None] | None = None,
) -> Reply:
    remaining = endpoint.rate_wait_seconds
    for attempt in range(endpoint.rate_retries + 1):
        try:
            return await provider.chat(messages, tools, emit)
        except (RateLimited, ServiceUnavailable) as exc:
            delay = retry_after(exc.header) or 2 ** (attempt + 1)
            if attempt == endpoint.rate_retries or delay > remaining:
                raise
            remaining -= delay
            info = {"retry": attempt + 1, "limit": endpoint.rate_retries, "wait": delay}
            if isinstance(exc, ServiceUnavailable):
                info["http_status"] = exc.status
            deadline = time.monotonic() + delay
            try:
                for second in range(delay, 0, -1):
                    notify({**info, "remaining": second})
                    await asyncio.sleep(
                        max(0, deadline - time.monotonic() - second + 1)
                    )
            finally:
                notify({**info, "remaining": 0})
    raise RuntimeError("retry loop exhausted")
