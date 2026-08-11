"""JSON-backed database for the observability platform."""

from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from typing import Any, Dict, List


class Database:
    """Simple thread-safe JSON document store under data_dir."""

    DEFAULTS = {
        "errors": [],
        "logs": [],
        "metrics": [],
        "traces": [],
        "events": [],
        "alerts": [],
        "incidents": [],
        "projects": [],
        "meta": {"request_count": 0, "total_response_ms": 0.0},
    }

    def __init__(self, data_dir: Path):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.path = self.data_dir / "store.json"
        self._lock = threading.RLock()
        self._data = self._load()

    def _load(self) -> Dict[str, Any]:
        if not self.path.exists():
            data = {k: (v[:] if isinstance(v, list) else dict(v)) for k, v in self.DEFAULTS.items()}
            self._write(data)
            return data
        with self.path.open("r", encoding="utf-8") as fh:
            raw = json.load(fh)
        for key, default in self.DEFAULTS.items():
            if key not in raw:
                raw[key] = default[:] if isinstance(default, list) else dict(default)
        return raw

    def _write(self, data: Dict[str, Any]) -> None:
        # Unique temp name avoids concurrent writers colliding on store.tmp.
        tmp = self.path.with_name("store-{}.tmp".format(os.getpid() + int(time.time() * 1000) % 100000))
        with tmp.open("w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, default=str)
            fh.flush()
            try:
                os.fsync(fh.fileno())
            except OSError:
                pass
        last_exc = None
        for _ in range(10):
            try:
                os.replace(str(tmp), str(self.path))
                return
            except (PermissionError, FileNotFoundError) as exc:
                last_exc = exc
                time.sleep(0.05)
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass
        if last_exc:
            raise last_exc

    def get_collection(self, name: str) -> List[Dict[str, Any]]:
        with self._lock:
            return list(self._data.get(name, []))

    def set_collection(self, name: str, items: List[Dict[str, Any]]) -> None:
        with self._lock:
            self._data[name] = list(items)
            self._write(self._data)

    def append(self, name: str, item: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            self._data.setdefault(name, []).append(item)
            self._write(self._data)
            return item

    def update_item(self, name: str, item_id: str, updates: Dict[str, Any], id_key: str = "id") -> Dict[str, Any]:
        with self._lock:
            items = self._data.setdefault(name, [])
            for idx, item in enumerate(items):
                if str(item.get(id_key)) == str(item_id):
                    item.update(updates)
                    items[idx] = item
                    self._write(self._data)
                    return item
            raise KeyError("{} {} not found".format(name, item_id))

    def find_by_id(self, name: str, item_id: str, id_key: str = "id") -> Dict[str, Any]:
        with self._lock:
            for item in self._data.get(name, []):
                if str(item.get(id_key)) == str(item_id):
                    return dict(item)
        raise KeyError("{} {} not found".format(name, item_id))

    def find_by_field(self, name: str, field: str, value: Any) -> List[Dict[str, Any]]:
        with self._lock:
            return [dict(i) for i in self._data.get(name, []) if i.get(field) == value]

    def meta(self) -> Dict[str, Any]:
        with self._lock:
            return dict(self._data.get("meta", {}))

    def bump_request(self, response_ms: float = 0.0) -> None:
        with self._lock:
            meta = self._data.setdefault("meta", {"request_count": 0, "total_response_ms": 0.0})
            meta["request_count"] = int(meta.get("request_count", 0)) + 1
            meta["total_response_ms"] = float(meta.get("total_response_ms", 0.0)) + float(response_ms)
            self._write(self._data)

    def replace_all(self, payload: Dict[str, Any]) -> None:
        with self._lock:
            self._data = payload
            self._write(self._data)
