"""Rules: TA001 tool-call loops, TA002 unbounded context growth,
TA003 runtime permission escalation, TA004 errors without fallback,
TA005 step-count exceedance."""
from __future__ import annotations

from dataclasses import dataclass

from .model import PERMISSION_RANK, Trace


@dataclass
class Issue:
    rule: str
    severity: str
    message: str
    fix: str
    where: str = ""


def check_trace(tr: Trace) -> list[Issue]:
    out: list[Issue] = []
    events = tr.events

    # TA001 — same tool called >5 times with no progress
    tool_counts: dict[str, int] = {}
    for e in events:
        if e.type == "tool_call" or e.tool:
            tool_counts[e.tool or e.name] = tool_counts.get(e.tool or e.name, 0) + 1
    for tool, count in tool_counts.items():
        if count > 5:
            out.append(Issue(
                "TA001", "critical",
                f"tool '{tool}' called {count} times with no progress (loop detected)",
                "add a visited-set or max-retries guard to the agent",
                tr.path,
            ))

    # TA002 — tokens grow monotonically (unbounded context)
    token_series = [(i, e.tokens) for i, e in enumerate(events) if e.tokens > 0]
    if len(token_series) >= 4:
        monotonic = all(
            token_series[i][1] >= token_series[i - 1][1]
            for i in range(1, len(token_series))
        )
        if monotonic and token_series[-1][1] > token_series[0][1] * 3:
            out.append(Issue(
                "TA002", "high",
                f"context tokens grow monotonically: {token_series[0][1]} -> {token_series[-1][1]}",
                "add context compression or a token budget cap to the pipeline",
                tr.path,
            ))

    # TA003 — permission level increases mid-trace
    prev_rank = 0
    for e in events:
        rank = PERMISSION_RANK.get(e.permission.lower(), 0)
        if rank > prev_rank and prev_rank > 0:
            out.append(Issue(
                "TA003", "high",
                f"permission escalates mid-trace: '{e.permission}' (rank {rank}) after rank {prev_rank}",
                "log permission changes and require approval for escalation",
                tr.path,
            ))
        if rank > 0:
            prev_rank = rank

    # TA004 — errors without fallback/retry
    for i, e in enumerate(events):
        if e.type == "error" or "error" in e.type.lower():
            has_fallback = any(
                ("retry" in ev.type.lower() or "fallback" in ev.type.lower())
                for ev in events[i + 1:i + 4]
            )
            if not has_fallback:
                out.append(Issue(
                    "TA004", "medium",
                    f"error logged but no retry/fallback span follows: {e.message[:60]}",
                    "add a retry or fallback span after the error",
                    tr.path,
                ))

    # TA005 — trace exceeds step count without terminal
    if len(events) > 100:
        has_terminal = any(
            e.type in ("terminal", "end", "complete", "done") for e in events[-5:]
        )
        if not has_terminal:
            out.append(Issue(
                "TA005", "medium",
                f"trace has {len(events)} events with no terminal span",
                "ensure the agent emits a terminal/end event",
                tr.path,
            ))

    return out


RULES = [
    ("TA001", "critical", "same tool called >5 times with no progress"),
    ("TA002", "high", "context tokens grow monotonically (unbounded)"),
    ("TA003", "high", "permission level increases mid-trace"),
    ("TA004", "medium", "error logged but no retry/fallback follows"),
    ("TA005", "medium", "trace exceeds step count without terminal"),
]
