from trace_audit.cli import main


def _write(tmp_path, name, lines):
    import json

    p = tmp_path / name
    p.write_text("\n".join(json.dumps(l) for l in lines), encoding="utf-8")
    return p


def test_scan_reports_and_exit_code(tmp_path, capsys):
    p = _write(tmp_path, "t.jsonl", [
        {"type": "tool_call", "tool": "read_file"} for _ in range(8)
    ] + [{"type": "error", "message": "fail"}])
    assert main(["scan", str(p)]) == 1
    out = capsys.readouterr().out
    assert "TA001" in out and "TA004" in out


def test_scan_clean_exit_zero(tmp_path, capsys):
    p = _write(tmp_path, "t.jsonl", [
        {"type": "span", "permission": "read"},
        {"type": "tool_call", "tool": "read_file"},
        {"type": "terminal"},
    ])
    assert main(["scan", str(p)]) == 0
    assert "no findings" in capsys.readouterr().out


def test_missing_file_exit_two(tmp_path, capsys):
    assert main(["scan", str(tmp_path / "gone.jsonl")]) == 2
    assert "no such file" in capsys.readouterr().err


def test_rules_subcommand(tmp_path, capsys):
    assert main(["rules"]) == 0
    out = capsys.readouterr().out
    assert "TA001" in out and "TA005" in out


def test_no_command_is_usage_error(capsys):
    import pytest

    with pytest.raises(SystemExit):
        main([])
