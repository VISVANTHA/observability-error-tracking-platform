"""Metric ingestion adapter."""

from __future__ import annotations

from typing import Any, Dict

from processing.metric_processor import process_metric


def ingest_metric(payload: Dict[str, Any]) -> Dict[str, Any]:
    return process_metric(payload)
