from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT.parent))
sys.path.insert(0, str(ROOT.parent / "scripts"))

from backend.alert_manager import AlertManager  # noqa: E402
from backend.error_manager import ErrorManager  # noqa: E402
from backend.platform_app import Platform  # noqa: E402
import backend.platform_app as platform_app  # noqa: E402


def test_critical_error_triggers_alert(tmp_path):
    platform_app._PLATFORM = Platform(data_dir=tmp_path / "data")
    ErrorManager().create(
        {
            "error_type": "ValueError",
            "message": "Sample observability validation failure",
            "severity": "CRITICAL",
            "project": "checkout-service",
        }
    )
    alerts = AlertManager().list()
    assert len(alerts) >= 1
    ack = AlertManager().acknowledge(alerts[0]["id"])
    assert ack["status"] == "ACKNOWLEDGED"
