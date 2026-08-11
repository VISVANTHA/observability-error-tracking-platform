from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT.parent))
sys.path.insert(0, str(ROOT.parent / "scripts"))

from backend.log_manager import LogManager  # noqa: E402
from backend.platform_app import Platform  # noqa: E402
import backend.platform_app as platform_app  # noqa: E402


def test_log_create(tmp_path):
    platform_app._PLATFORM = Platform(data_dir=tmp_path / "data")
    mgr = LogManager()
    log = mgr.create({"level": "INFO", "message": "hello", "service": "api"})
    assert log["level"] == "INFO"
    assert len(mgr.list()) == 1
