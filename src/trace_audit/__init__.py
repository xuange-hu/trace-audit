"""trace-audit — AI agent execution trace auditor."""
__version__ = "0.1.0"

from trace_audit.model import Event, Trace, TraceError, load
from trace_audit.rules import RULES, check_trace
from trace_audit.engine import Report, exit_code, scan_file, scan_paths, summary_line

__all__ = [
    "Event", "Trace", "TraceError", "load",
    "RULES", "check_trace",
    "Report", "exit_code", "scan_file", "scan_paths", "summary_line",
]
