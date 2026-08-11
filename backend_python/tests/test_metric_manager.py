from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT.parent))
sys.path.insert(0, str(ROOT.parent / "scripts"))

from backend.metric_manager import MetricManager  # noqa: E402
from backend.platform_app import Platform  # noqa: E402
import backend.platform_app as platform_app  # noqa: E402


def test_metric_summary(tmp_path):
    platform_app._PLATFORM = Platform(data_dir=tmp_path / "data")
    mgr = MetricManager()
    mgr.create({"name": "latency", "value": 10})
    mgr.create({"name": "latency", "value": 20})
    summary = {item["name"]: item for item in mgr.summarize()}
    assert summary["latency"]["average"] == 15
