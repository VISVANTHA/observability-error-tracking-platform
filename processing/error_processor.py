"""Error processing pipeline."""

from __future__ import annotations

import uuid
from typing import Any, Dict

from .fingerprinting import fingerprint_error
from .normalization import normalize_error


def process_error(payload: Dict[str, Any]) -> Dict[str, Any]:
    normalized = normalize_error(payload)
    fp = fingerprint_error(normalized)
    normalized["fingerprint"] = fp
    normalized["id"] = payload.get("id") or "err-{}".format(fp[:8])
    normalized["occurrences"] = int(payload.get("occurrences", 1))
    if "uuid" not in normalized:
        normalized["uuid"] = str(uuid.uuid4())
    return normalized
