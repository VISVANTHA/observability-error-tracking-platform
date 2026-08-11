from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from frontend import dashboard  # noqa: E402


def test_web_assets_exist():
    web = Path(dashboard.WEB_DIR)
    assert (web / "index.html").exists()
    assert (web / "styles.css").exists()
    assert (web / "app.js").exists()
    html = (web / "index.html").read_text(encoding="utf-8")
    assert "Observability / Error Tracking Platform" in html
    assert "Frontend Python" in html


def test_dashboard_config_loads():
    cfg = dashboard._load_config()
    assert "frontend_port" in cfg
    assert "backend_port" in cfg
