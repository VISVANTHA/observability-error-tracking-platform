from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT.parent))
sys.path.insert(0, str(ROOT.parent / "scripts"))

from backend.error_manager import ErrorManager  # noqa: E402
from backend.incident_manager import IncidentManagerFacade  # noqa: E402
from backend.platform_app import Platform  # noqa: E402
import backend.platform_app as platform_app  # noqa: E402


def test_incident_created_and_resolved(tmp_path):
    platform_app._PLATFORM = Platform(data_dir=tmp_path / "data")
    ErrorManager().create(
        {
            "error_type": "ValueError",
            "message": "Sample observability validation failure",
            "severity": "CRITICAL",
            "project": "checkout-service",
        }
    )
    facade = IncidentManagerFacade()
    incidents = facade.list()
    assert len(incidents) >= 1
    resolved = facade.resolve(incidents[0]["id"])
    assert resolved["status"] == "RESOLVED"
