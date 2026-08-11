"""Alert rule loading."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List


def _parse_simple_yaml_rules(text: str) -> List[Dict[str, Any]]:
    """Minimal YAML subset parser for alert_rules.yaml."""
    rules: List[Dict[str, Any]] = []
    current: Dict[str, Any] = {}
    condition: Dict[str, Any] = {}
    in_condition = False
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.strip().startswith("#"):
            continue
        if line.startswith("rules:"):
            continue
        if line.strip().startswith("- id:"):
            if current:
                if condition:
                    current["condition"] = condition
                rules.append(current)
            current = {"id": line.split(":", 1)[1].strip()}
            condition = {}
            in_condition = False
            continue
        if "condition:" in line and line.strip().startswith("condition"):
            in_condition = True
            continue
        key, _, value = line.strip().partition(":")
        value = value.strip()
        if value.lower() in ("true", "false"):
            parsed: Any = value.lower() == "true"
        elif value.isdigit():
            parsed = int(value)
        else:
            parsed = value
        if in_condition and key in ("type", "value"):
            condition[key] = parsed
        else:
            current[key] = parsed
            if key != "condition":
                in_condition = False
    if current:
        if condition:
            current["condition"] = condition
        rules.append(current)
    return rules


def load_rules(path: Path) -> List[Dict[str, Any]]:
    text = Path(path).read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore

        data = yaml.safe_load(text) or {}
        return list(data.get("rules") or [])
    except Exception:
        return _parse_simple_yaml_rules(text)
