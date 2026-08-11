from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT.parent))
sys.path.insert(0, str(ROOT.parent / "scripts"))

from backend.trace_manager import TraceManager  # noqa: E402
from backend.platform_app import Platform  # noqa: E402
import backend.platform_app as platform_app  # noqa: E402


def test_trace_create(tmp_path):
    platform_app._PLATFORM = Platform(data_dir=tmp_path / "data")
    mgr = TraceManager()
    trace = mgr.create({"request": "GET /health", "service": "api", "duration": 12})
    assert trace["trace_id"]
    assert mgr.get(trace["trace_id"])["trace_id"] == trace["trace_id"]
