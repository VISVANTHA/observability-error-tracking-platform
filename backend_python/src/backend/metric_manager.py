"""Metric manager."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .platform_app import get_platform


class MetricManager:
    def list(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        return get_platform().metrics.list(filters)

    def summarize(self) -> List[Dict[str, Any]]:
        return get_platform().metrics.summarize()

    def create(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return get_platform().ingest_metric(payload)
