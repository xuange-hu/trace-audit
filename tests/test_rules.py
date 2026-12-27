from trace_audit.model import Trace, Event
from trace_audit.rules import RULES, check_trace


def _trace(events):
    return Trace(path="t.jsonl", events=events)


LOOP_TRACE = [Event(type="tool_call", tool="read_file") for _ in range(8)]

GROWTH_TRACE = [
    Event(type="llm_call", tokens=100),
    Event(type="llm_call", tokens=200),
    Event(type="llm_call", tokens=400),
    Event(type="llm_call", tokens=800),
]

ESCALATION_TRACE = [
    Event(type="span", permission="read"),
    Event(type="span", permission="write"),
    Event(type="span", permission="admin"),
]

ERROR_TRACE = [
    Event(type="error", message="timeout"),
]

LONG_TRACE = [Event(type="span") for _ in range(120)]


def test_ta001_loop():
    assert any(i.rule == "TA001" for i in check_trace(_trace(LOOP_TRACE)))


def test_ta002_growth():
    assert any(i.rule == "TA002" for i in check_trace(_trace(GROWTH_TRACE)))


def test_ta003_escalation():
    assert any(i.rule == "TA003" for i in check_trace(_trace(ESCALATION_TRACE)))


def test_ta004_error_no_fallback():
    assert any(i.rule == "TA004" for i in check_trace(_trace(ERROR_TRACE)))


def test_ta005_long_no_terminal():
    assert any(i.rule == "TA005" for i in check_trace(_trace(LONG_TRACE)))


def test_clean_trace_is_silent():
    tr = _trace([
        Event(type="span", permission="read"),
        Event(type="tool_call", tool="read_file"),
        Event(type="terminal"),
    ])
    assert check_trace(tr) == []


def test_rules_table_complete():
    ids = {r[0] for r in RULES}
    assert {"TA001", "TA002", "TA003", "TA004", "TA005"} == ids
