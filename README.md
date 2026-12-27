# trace-audit

Audit **AI agent execution traces** (JSONL from Langfuse, OpenTelemetry, or any
trace exporter) for the runtime issues that design-time audits miss: tool-call
loops that never terminate, context that grows without bound, permission
escalation at runtime, and agents that fail silently.

`agent-graph` audits the workflow definition. `trace-audit` audits what
actually happened.

## Install

```bash
pip install trace-audit
```

## Quick start (中文)

```bash
# 审计一条 Agent 执行轨迹（JSONL）
trace-audit scan traces/run_42.jsonl

# 批量扫描轨迹目录
trace-audit scan traces/ --fail-on high

# 列出规则
trace-audit rules
```

退出码：0 干净 · 1 有发现 · 2 解析错误。

## Usage (English)

```bash
# audit one trace file
trace-audit scan traces/run_42.jsonl

# batch scan a directory
trace-audit scan traces/ --fail-on high

# list the rule set
trace-audit rules
```

Exit codes: 0 clean · 1 findings · 2 parse error.

## Trace format

Any JSONL where each line is a trace event with at least `type` and `timestamp`:

```jsonl
{"type": "span", "name": "tool_call", "tool": "read_file", "timestamp": "2026-12-28T10:00:00Z"}
{"type": "span", "name": "tool_call", "tool": "read_file", "timestamp": "2026-12-28T10:00:01Z"}
{"type": "span", "name": "tool_call", "tool": "read_file", "timestamp": "2026-12-28T10:00:02Z"}
{"type": "error", "message": "file not found", "timestamp": "2026-12-28T10:00:03Z"}
```

## Rules

| ID | Severity | What it catches |
|----|----------|-----------------|
| TA001 | critical | Same tool called >5 times with no progress (tool-call loop) |
| TA002 | high | Context/tokens grow monotonically across the trace (unbounded growth) |
| TA003 | high | Permission level increases mid-trace (runtime escalation) |
| TA004 | medium | Errors are logged but no fallback/retry span follows |
| TA005 | medium | Trace exceeds a configurable step count without a terminal span |

## Example

```text
$ trace-audit scan traces/run_42.jsonl
TA001  critical  tool 'read_file' called 8 times with no progress (loop detected)
        fix: add a visited-set or max-retries guard to the agent
TA004  medium   error logged but no retry/fallback span follows
        fix: add a retry or fallback span after the error
2 findings (1 medium, 1 critical)  max high
```

## Test

```bash
python -m pytest -q
```

## Known limits

- Parses generic JSONL trace events; vendor-specific schemas (Langfuse
  nested spans) are flattened to `type`/`name`/`tool`/`permission`/`tokens`.
- Loop detection is same-tool repetition; cross-tool cycles need graph
  analysis (see `agent-graph` for that).
