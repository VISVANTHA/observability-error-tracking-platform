"""Trace processing pipeline."""

from __future__ import annotations

import uuid
from typing import Any, Dict

from .normalization import normalize_trace


def process_trace(payload: Dict[str, Any]) -> Dict[str, Any]:
    normalized = normalize_trace(payload)
    if not normalized.get("trace_id"):
        normalized["trace_id"] = "tr-{}".format(uuid.uuid4().hex[:12])
    if not normalized.get("span_id"):
        normalized["span_id"] = "sp-{}".format(uuid.uuid4().hex[:8])
    normalized["id"] = normalized["trace_id"]
    return normalized
