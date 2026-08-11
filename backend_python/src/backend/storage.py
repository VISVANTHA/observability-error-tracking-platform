"""Bridge to root storage layer."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from storage.database import Database  # noqa: E402
from storage.error_store import ErrorStore  # noqa: E402
from storage.event_store import EventStore  # noqa: E402
from storage.log_store import LogStore  # noqa: E402
from storage.metric_store import MetricStore  # noqa: E402
from storage.trace_store import TraceStore  # noqa: E402

__all__ = [
    "Database",
    "ErrorStore",
    "EventStore",
    "LogStore",
    "MetricStore",
    "TraceStore",
    "REPO_ROOT",
]
