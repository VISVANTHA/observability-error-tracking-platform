"""Metric document store."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .database import Database


class MetricStore:
    def __init__(self, db: Database):
        self.db = db

    def list(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        items = self.db.get_collection("metrics")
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

    def save(self, metric: Dict[str, Any]) -> Dict[str, Any]:
        return self.db.append("metrics", metric)

    def summarize(self) -> List[Dict[str, Any]]:
        by_name: Dict[str, List[float]] = {}
        for item in self.list():
            name = item.get("name", "unknown")
            by_name.setdefault(name, []).append(float(item.get("value", 0)))
        summary = []
        for name, values in by_name.items():
            summary.append(
                {
                    "name": name,
                    "current": values[-1],
                    "average": sum(values) / len(values),
                    "minimum": min(values),
                    "maximum": max(values),
                    "count": len(values),
                }
            )
        return summary
