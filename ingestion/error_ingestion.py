"""Error ingestion adapter."""

from __future__ import annotations

from typing import Any, Dict

from processing.error_processor import process_error


def ingest_error(payload: Dict[str, Any]) -> Dict[str, Any]:
    return process_error(payload)
