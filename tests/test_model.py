import json

import pytest

from trace_audit.model import Trace, TraceError, load


def _write(tmp_path, name, lines):
    p = tmp_path / name
    p.write_text("\n".join(json.dumps(l) for l in lines), encoding="utf-8")
    return p


def test_load_jsonl(tmp_path):
    p = _write(tmp_path, "t.jsonl", [
        {"type": "span", "name": "tool_call", "tool": "read_file"},
        {"type": "span", "name": "tool_call", "tool": "write_file"},
    ])
    tr = load(p)
    assert isinstance(tr, Trace)
    assert len(tr.events) == 2
    assert tr.events[0].tool == "read_file"


def test_missing_file(tmp_path):
    with pytest.raises(TraceError):
        load(tmp_path / "gone.jsonl")


def test_empty_trace_raises(tmp_path):
    p = tmp_path / "empty.jsonl"
    p.write_text("", encoding="utf-8")
    with pytest.raises(TraceError):
        load(p)
