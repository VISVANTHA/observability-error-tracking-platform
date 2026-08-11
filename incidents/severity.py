"""Incident severity helpers."""

from __future__ import annotations

ORDER = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]


def normalize_severity(value: str) -> str:
    text = (value or "MEDIUM").upper()
    return text if text in ORDER else "MEDIUM"


def is_at_least(value: str, threshold: str) -> bool:
    try:
        return ORDER.index(normalize_severity(value)) >= ORDER.index(normalize_severity(threshold))
    except ValueError:
        return False
