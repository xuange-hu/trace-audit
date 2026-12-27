"""Trace model: JSONL trace events from Langfuse/OpenTelemetry exporters."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


class TraceError(ValueError):
    """Raised when a trace file cannot be parsed."""


PERMISSION_RANK = {"read": 1, "write": 2, "admin": 3, "root": 4}


@dataclass
class Event:
    type: str
    name: str = ""
    tool: str = ""
    permission: str = ""
    tokens: int = 0
    message: str = ""
    timestamp: str = ""


@dataclass
class Trace:
    path: str
    events: list = field(default_factory=list)


def _event_from(raw: dict) -> Event:
    return Event(
        type=str(raw.get("type", "")),
        name=str(raw.get("name", "")),
        tool=str(raw.get("tool", raw.get("tool_name", ""))),
        permission=str(raw.get("permission", raw.get("role", ""))),
        tokens=int(raw.get("tokens", raw.get("token_count", 0)) or 0),
        message=str(raw.get("message", "")),
        timestamp=str(raw.get("timestamp", "")),
    )


def load(path: str | Path) -> Trace:
    p = Path(path)
    if not p.exists():
        raise TraceError(f"no such file: {p}")
    events = []
    try:
        for line in p.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                raw = json.loads(line)
            except json.JSONDecodeError as exc:
                raise TraceError(f"malformed JSONL at line: {exc}") from exc
            if isinstance(raw, dict):
                events.append(_event_from(raw))
    except OSError as exc:
        raise TraceError(f"unreadable: {exc}") from exc
    if not events:
        raise TraceError("trace contains no events")
    return Trace(path=str(p), events=events)
