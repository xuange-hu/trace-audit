# Contributing

Thanks for looking at trace-audit.

## Dev setup

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

## Adding a rule

1. Add the rule to `src/trace_audit/rules.py` with an ID, severity, and a
   fix text — every finding ships with a fix.
2. If the rule needs trace traversal, add the check to `model.py` and test
   it directly.
3. Add a test that shows the finding firing on a synthetic trace and
   staying silent on a clean one.

## Before you push

- `python -m pytest -q` is green.
- README example output matches what the tool actually prints today.
