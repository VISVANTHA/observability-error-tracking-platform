"""Event ingestion adapter."""

from __future__ import annotations

from typing import Any, Dict

from processing.event_processor import process_event


def ingest_event(payload: Dict[str, Any]) -> Dict[str, Any]:
    return process_event(payload)
