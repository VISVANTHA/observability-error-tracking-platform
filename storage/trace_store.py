"""Trace document store."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .database import Database


class TraceStore:
    def __init__(self, db: Database):
        self.db = db

    def list(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        items = self.db.get_collection("traces")
        if not filters:
            return items
        result = []
        for item in items:
            if all(
                value in (None, "", "*") or str(item.get(k, "")).lower() == str(value).lower()
                for k, value in filters.items()
            ):
                result.append(item)
        return result

    def save(self, trace: Dict[str, Any]) -> Dict[str, Any]:
        return self.db.append("traces", trace)

    def get(self, trace_id: str) -> Dict[str, Any]:
        return self.db.find_by_id("traces", trace_id, id_key="trace_id")
