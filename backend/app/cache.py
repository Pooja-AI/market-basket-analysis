"""
Thin Redis wrapper used to cache mining results keyed by
(dataset_id, algorithm, min_support, min_confidence, min_lift).

Designed to fail open: if Redis is unreachable, get/set become no-ops so the
API keeps working (just without caching) rather than crashing requests.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
from typing import Any, Optional

logger = logging.getLogger("mba.cache")

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "900"))

_client = None
_disabled = False

try:
    import redis  # type: ignore

    _client = redis.Redis.from_url(REDIS_URL, decode_responses=True, socket_connect_timeout=1)
    _client.ping()
except Exception as exc:  # noqa: BLE001
    logger.warning("Redis unavailable, caching disabled: %s", exc)
    _client = None
    _disabled = True


def make_key(*parts: Any) -> str:
    raw = json.dumps(parts, sort_keys=True, default=str)
    return "mba:" + hashlib.sha256(raw.encode()).hexdigest()


def get(key: str) -> Optional[dict]:
    if _disabled or _client is None:
        return None
    try:
        value = _client.get(key)
        return json.loads(value) if value else None
    except Exception as exc:  # noqa: BLE001
        logger.warning("Cache get failed: %s", exc)
        return None


def set(key: str, value: dict, ttl: int = CACHE_TTL_SECONDS) -> None:
    if _disabled or _client is None:
        return
    try:
        _client.setex(key, ttl, json.dumps(value, default=str))
    except Exception as exc:  # noqa: BLE001
        logger.warning("Cache set failed: %s", exc)
