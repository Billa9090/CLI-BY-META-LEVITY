import argparse
import json
import os
from pathlib import Path

from .contract import validate_request
from .browser import BrowserRuntime


def _load_env_file() -> None:
    env_path = Path(".env")
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        os.environ.setdefault(name.strip(), value.strip().strip('"').strip("'"))


def main() -> None:
    _load_env_file()
    parser = argparse.ArgumentParser(prog="uctp")

    sub = parser.add_subparsers(
        dest="command",
        required=True
    )

    validate = sub.add_parser(
        "validate",
        help="Validate a UCTP v1 JSON request"
    )
    validate.add_argument("file", type=Path)

    browser_check = sub.add_parser(
        "browser-check",
        help="Check Chromium browser connection"
    )
    browser_check.add_argument(
        "--url",
        default="https://example.com"
    )

    run_cmd = sub.add_parser("run", help="Run a task using a provider adapter")
    run_cmd.add_argument("task", help="Task description")
    run_cmd.add_argument("--url", required=True, help="Target URL")
    run_cmd.add_argument("--provider", default="mock", choices=["mock", "gemini", "openai"])
    run_cmd.add_argument("--headless", action="store_true", default=True)

    approve_cmd = sub.add_parser("approve", help="Approve and resume a paused task")
    approve_cmd.add_argument("task_id", help="Task ID to approve")
    approve_cmd.add_argument("--task", required=True, help="Original task description")
    approve_cmd.add_argument("--url", required=True, help="Target URL")
    approve_cmd.add_argument("--provider", default="mock", choices=["mock", "gemini", "openai"])

    serve_cmd = sub.add_parser("serve", help="Start local web interface")
    serve_cmd.add_argument("--port", type=int, default=8766)

    args = parser.parse_args()

    if args.command == "validate":
        data = json.loads(
            args.file.read_text(encoding="utf-8")
        )
        validate_request(data)
        print("VALID: UCTP v1 request")

    elif args.command == "browser-check":
        runtime = BrowserRuntime()
        manager, browser = runtime.open_browser()
        context = None

        try:
            context = runtime.new_context(browser)
            page = runtime.new_page(context)
            runtime.navigate(page, args.url)

            print("BROWSER: CONNECTED")
            print("URL:", page.url)
            print("TITLE:", page.title())

        finally:
            runtime.close(manager, browser, context)

    elif args.command == "run":
        from .orchestrator import TaskOrchestrator
        from .providers.gemini_adapter import GeminiProviderAdapter
        from .providers.mock_adapter import MockProviderAdapter
        from .providers.openai_adapter import OpenAIProviderAdapter

        providers = {
            "mock": MockProviderAdapter,
            "gemini": GeminiProviderAdapter,
            "openai": OpenAIProviderAdapter,
        }
        orchestrator = TaskOrchestrator(provider=providers[args.provider](), headless=args.headless)
        result = orchestrator.run(request_text=args.task, target_url=args.url)
        print(json.dumps(result, indent=2))

    elif args.command == "approve":
        from .orchestrator import TaskOrchestrator
        from .providers.gemini_adapter import GeminiProviderAdapter
        from .providers.mock_adapter import MockProviderAdapter
        from .providers.openai_adapter import OpenAIProviderAdapter

        providers = {
            "mock": MockProviderAdapter,
            "gemini": GeminiProviderAdapter,
            "openai": OpenAIProviderAdapter,
        }
        orchestrator = TaskOrchestrator(provider=providers[args.provider](), headless=True)
        result = orchestrator.run(
            request_text=args.task,
            target_url=args.url,
            task_id=args.task_id,
            approved=True,
        )
        print(json.dumps(result, indent=2))

    elif args.command == "serve":
        from .web import serve

        serve(port=args.port)


if __name__ == "__main__":
    main()