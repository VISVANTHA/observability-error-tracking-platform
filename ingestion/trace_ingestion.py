"""Trace ingestion adapter."""

from __future__ import annotations

from typing import Any, Dict

from processing.trace_processor import process_trace


def ingest_trace(payload: Dict[str, Any]) -> Dict[str, Any]:
    return process_trace(payload)
