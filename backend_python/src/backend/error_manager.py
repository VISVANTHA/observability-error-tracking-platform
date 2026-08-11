"""Error manager."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .platform_app import get_platform


class ErrorManager:
    def list(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        return get_platform().errors.list(filters)

    def get(self, error_id: str) -> Dict[str, Any]:
        return get_platform().errors.get(error_id)

    def create(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return get_platform().ingest_error(payload)
