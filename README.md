# CLI By Meta Levity

Windows-first, local Python CLI browser automation engine. The CLI runs on your PC. A live demo website (for example, hosted on Render) is only a test target.

## What works now

- `uctp validate <file>` — validate a UCTP v1 JSON request
- `uctp browser-check [--url URL]` — check Chromium browser connection
- `uctp run "<task>" --url URL --provider mock|gemini|openai` — run a task through a provider adapter
- `uctp approve <task_id> --task "<task>" --url URL --provider ...` — approve and resume a paused task
- DOM engine actions: navigate, click, fill, select, snapshot
- Snapshot returns page title, URL, first heading (h1) and the saved snapshot file path (`snapshots/snapshot-<time>.png`)
- Provider adapters: mock, Gemini, OpenAI — the core stays model-independent
- Permission/policy checks, sessions, SQLite storage, approval gate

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

## Example

```powershell
uctp run "Open Wikipedia, read the page title and first heading, take a snapshot, and report the title, heading, and snapshot path. Do not click anything else." --url https://www.wikipedia.org --provider gemini
```
