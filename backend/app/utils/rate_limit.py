"""Small in-process rate limiter for the single-instance local/demo API."""

import hashlib
import time
from collections import deque
from threading import Lock

from fastapi import Request

from app.utils.exceptions import RateLimitExceeded


_buckets: dict[str, deque[float]] = {}
_lock = Lock()
_MAX_BUCKETS = 2_048


def _safe_key(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:24]


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def enforce_rate_limit(request: Request, scope: str, *, limit: int, window_seconds: int, subject: str = "") -> None:
    """Raise a stable 429 without retaining raw emails or client addresses."""
    key = f"{scope}:{_safe_key(f'{_client_ip(request)}:{subject}')}"
    now = time.monotonic()
    with _lock:
        # This limiter is intentionally only a local safety net; durable quota
        # enforcement belongs to the database.  Bound its memory so arbitrary
        # caller-provided subjects cannot create an unbounded process cache.
        if key not in _buckets and len(_buckets) >= _MAX_BUCKETS:
            stale_keys = [
                bucket_key for bucket_key, values in _buckets.items()
                if not values or now - values[-1] >= window_seconds
            ]
            for stale_key in stale_keys:
                _buckets.pop(stale_key, None)
            if len(_buckets) >= _MAX_BUCKETS:
                oldest_key = min(_buckets, key=lambda bucket_key: _buckets[bucket_key][0])
                _buckets.pop(oldest_key, None)
        bucket = _buckets.setdefault(key, deque())
        while bucket and now - bucket[0] >= window_seconds:
            bucket.popleft()
        if len(bucket) >= limit:
            retry_after = max(1, int(window_seconds - (now - bucket[0])))
            raise RateLimitExceeded(retry_after)
        bucket.append(now)
