"""Error fingerprinting for grouping repeated errors."""

from __future__ import annotations

import hashlib
import re
from typing import Any, Dict


def _top_frames(stack_trace: str, limit: int = 3) -> str:
    if not stack_trace:
        return ""
    lines = [ln.strip() for ln in stack_trace.splitlines() if ln.strip()]
    frames = [ln for ln in lines if ln.startswith("File ") or " in " in ln or ln.startswith("at ")]
    if not frames:
        frames = lines[-limit:]
    return "|".join(frames[:limit])


def fingerprint_error(error: Dict[str, Any]) -> str:
    error_type = str(error.get("error_type") or "Error")
    message = re.sub(r"\d+", "N", str(error.get("message") or ""))
    frames = _top_frames(str(error.get("stack_trace") or ""))
    project = str(error.get("project") or "default")
    raw = "{}|{}|{}|{}".format(error_type, message, frames, project)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]
