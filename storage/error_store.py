"""Error document store."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .database import Database


class ErrorStore:
    def __init__(self, db: Database):
        self.db = db

    def list(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        items = self.db.get_collection("errors")
        if not filters:
            return items
        result = []
        for item in items:
            ok = True
            for key, value in filters.items():
                if value in (None, "", "*"):
                    continue
                if str(item.get(key, "")).lower() != str(value).lower():
                    ok = False
                    break
            if ok:
                result.append(item)
        return result

    def get(self, error_id: str) -> Dict[str, Any]:
        return self.db.find_by_id("errors", error_id)

    def upsert_by_fingerprint(self, error: Dict[str, Any]) -> Dict[str, Any]:
        fingerprint = error.get("fingerprint")
        items = self.db.get_collection("errors")
        for idx, existing in enumerate(items):
            if existing.get("fingerprint") == fingerprint:
                existing["occurrences"] = int(existing.get("occurrences", 1)) + 1
                existing["last_seen"] = error.get("last_seen") or error.get("timestamp")
                existing["status"] = error.get("status", existing.get("status", "open"))
                if error.get("stack_trace"):
                    existing["stack_trace"] = error["stack_trace"]
                items[idx] = existing
                self.db.set_collection("errors", items)
                return existing
        items.append(error)
        self.db.set_collection("errors", items)
        return error

    def save(self, error: Dict[str, Any]) -> Dict[str, Any]:
        return self.upsert_by_fingerprint(error)
