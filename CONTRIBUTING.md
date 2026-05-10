# Contributing

Before opening a pull request:

```bash
python -m pip install -e '.[dev]'
ruff check .
pytest
python scripts/scan_public_boundary.py
```

Keep examples runnable without external services. Do not add real credentials,
private API payloads, non-synthetic user records, or provider rankings without
reproducible measurements.
