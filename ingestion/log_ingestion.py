"""Log ingestion adapter."""

from __future__ import annotations

from typing import Any, Dict

from processing.log_processor import process_log


def ingest_log(payload: Dict[str, Any]) -> Dict[str, Any]:
    return process_log(payload)
