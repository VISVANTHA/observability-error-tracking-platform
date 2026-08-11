from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from frontend.api_client import ApiClient  # noqa: E402


def test_api_client_init():
    client = ApiClient("http://127.0.0.1:8080")
    assert client.base_url.endswith("8080")


def test_connected_false_when_down():
    client = ApiClient("http://127.0.0.1:59999")
    assert client.connected() is False
