"""Event processing pipeline."""

from __future__ import annotations

import uuid
from typing import Any, Dict

from .normalization import normalize_event


def process_event(payload: Dict[str, Any]) -> Dict[str, Any]:
    normalized = normalize_event(payload)
    normalized["id"] = payload.get("id") or "evt-{}".format(uuid.uuid4().hex[:10])
    return normalized
