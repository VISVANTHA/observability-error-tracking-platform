"""Seed storage from fixtures via platform ingestion."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend_python" / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from backend.platform_app import Platform  # noqa: E402


def main() -> int:
    platform = Platform()
    platform.seed_from_fixtures()
    print("Seeded errors:", len(platform.errors.list()))
    print("Seeded logs:", len(platform.logs.list()))
    print("Seeded metrics:", len(platform.metrics.list()))
    print("Seeded traces:", len(platform.traces.list()))
    print("Seeded events:", len(platform.events.list()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
