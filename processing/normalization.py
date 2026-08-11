"""Normalize telemetry payloads."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict


SEVERITY_MAP = {
    "crit": "CRITICAL",
    "critical": "CRITICAL",
    "fatal": "CRITICAL",
    "high": "HIGH",
    "error": "ERROR",
    "err": "ERROR",
    "warn": "WARNING",
    "warning": "WARNING",
    "medium": "MEDIUM",
    "low": "LOW",
    "info": "INFO",
    "debug": "DEBUG",
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def normalize_severity(value: Any, default: str = "ERROR") -> str:
    if value is None:
        return default
    key = str(value).strip().lower()
    return SEVERITY_MAP.get(key, str(value).strip().upper() or default)


def normalize_timestamp(value: Any = None) -> str:
    if not value:
        return utc_now_iso()
    text = str(value)
    if text.endswith("Z") or "+" in text[10:]:
        return text
    return text + "Z" if "T" in text else utc_now_iso()


def normalize_error(payload: Dict[str, Any]) -> Dict[str, Any]:
    ts = normalize_timestamp(payload.get("timestamp"))
    return {
        "error_type": payload.get("error_type") or payload.get("type") or "Error",
        "message": payload.get("message") or "",
        "stack_trace": payload.get("stack_trace") or payload.get("stack") or "",
        "project": payload.get("project") or "default",
        "environment": payload.get("environment") or "production",
        "severity": normalize_severity(payload.get("severity"), "ERROR"),
        "timestamp": ts,
        "first_seen": payload.get("first_seen") or ts,
        "last_seen": payload.get("last_seen") or ts,
        "status": (payload.get("status") or "open").lower(),
        "metadata": payload.get("metadata") or {},
        "request": payload.get("request") or {},
        "related_events": payload.get("related_events") or [],
        "related_traces": payload.get("related_traces") or [],
    }


def normalize_log(payload: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "timestamp": normalize_timestamp(payload.get("timestamp")),
        "level": normalize_severity(payload.get("level"), "INFO"),
        "message": payload.get("message") or "",
        "service": payload.get("service") or "unknown",
        "project": payload.get("project") or "default",
        "trace_id": payload.get("trace_id") or "",
        "request_id": payload.get("request_id") or "",
        "metadata": payload.get("metadata") or {},
    }


def normalize_metric(payload: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "name": payload.get("name") or payload.get("metric_name") or "metric",
        "value": float(payload.get("value", 0)),
        "timestamp": normalize_timestamp(payload.get("timestamp")),
        "service": payload.get("service") or "unknown",
        "project": payload.get("project") or "default",
        "tags": payload.get("tags") or {},
    }


def normalize_trace(payload: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "trace_id": payload.get("trace_id") or "",
        "span_id": payload.get("span_id") or "",
        "parent_span": payload.get("parent_span") or payload.get("parent_span_id") or "",
        "request": payload.get("request") or payload.get("name") or "request",
        "service": payload.get("service") or "unknown",
        "duration": float(payload.get("duration", 0)),
        "status": payload.get("status") or "OK",
        "start_time": normalize_timestamp(payload.get("start_time") or payload.get("timestamp")),
        "end_time": normalize_timestamp(payload.get("end_time") or payload.get("timestamp")),
        "spans": payload.get("spans") or [],
        "timestamp": normalize_timestamp(payload.get("timestamp")),
    }


def normalize_event(payload: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "event_type": payload.get("event_type") or payload.get("type") or "event",
        "source": payload.get("source") or "system",
        "timestamp": normalize_timestamp(payload.get("timestamp")),
        "project": payload.get("project") or "default",
        "service": payload.get("service") or "unknown",
        "severity": normalize_severity(payload.get("severity"), "INFO"),
        "metadata": payload.get("metadata") or {},
    }
