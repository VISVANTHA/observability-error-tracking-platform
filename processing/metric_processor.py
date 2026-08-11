"""Metric processing pipeline."""

from __future__ import annotations

import uuid
from typing import Any, Dict

from .normalization import normalize_metric


def process_metric(payload: Dict[str, Any]) -> Dict[str, Any]:
    normalized = normalize_metric(payload)
    normalized["id"] = payload.get("id") or "met-{}".format(uuid.uuid4().hex[:10])
    return normalized
