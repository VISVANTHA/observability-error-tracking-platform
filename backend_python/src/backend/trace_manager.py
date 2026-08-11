"""Trace manager."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .platform_app import get_platform


class TraceManager:
    def list(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        return get_platform().traces.list(filters)

    def get(self, trace_id: str) -> Dict[str, Any]:
        return get_platform().traces.get(trace_id)

    def create(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return get_platform().ingest_trace(payload)
