from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT.parent))
sys.path.insert(0, str(ROOT.parent / "scripts"))

from backend.error_manager import ErrorManager  # noqa: E402
from backend.platform_app import Platform  # noqa: E402
import backend.platform_app as platform_app  # noqa: E402


def test_fingerprint_groups_duplicates(tmp_path):
    platform_app._PLATFORM = Platform(data_dir=tmp_path / "data")
    mgr = ErrorManager()
    payload = {
        "error_type": "ValueError",
        "message": "Sample observability validation failure",
        "stack_trace": "File app.py line 1",
        "project": "checkout-service",
        "severity": "CRITICAL",
    }
    first = mgr.create(payload)
    second = mgr.create(payload)
    assert first["fingerprint"] == second["fingerprint"]
    assert second["occurrences"] == 2
    assert len(mgr.list()) == 1
