"""Runtime collector helpers."""

from __future__ import annotations

import sys
from typing import Any, Dict

from processing.normalization import utc_now_iso


def collect_runtime_info() -> Dict[str, Any]:
    return {
        "name": "runtime.python_version",
        "value": float("{}.{}".format(sys.version_info[0], sys.version_info[1])),
        "timestamp": utc_now_iso(),
        "service": "runtime",
        "project": "platform",
        "tags": {"collector": "runtime", "version": "{}.{}.{}".format(*sys.version_info[:3])},
    }
