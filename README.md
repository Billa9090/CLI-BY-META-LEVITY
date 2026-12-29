# CLI By Meta Levity — Phase 1 baseline

Windows-first, local Python CLI foundation. The CLI runs on your PC. A live demo website (for example, hosted on Render) is only a test target.

## Setup (PowerShell)

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev,browser]"
python -m playwright install chromium
pytest
uctp validate examples/valid_request.json
```

This baseline validates UCTP requests, defines provider-neutral adapter interfaces, checks approval context, and provides SQLite metadata storage. It does not yet perform website actions or reuse persistent browser sessions.
