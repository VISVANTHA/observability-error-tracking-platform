"""Project manager."""

from __future__ import annotations

from typing import Any, Dict, List

from .platform_app import get_platform


class ProjectManager:
    def list(self) -> List[Dict[str, Any]]:
        return get_platform().projects_enriched()
