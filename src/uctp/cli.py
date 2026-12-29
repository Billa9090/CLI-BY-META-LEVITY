import argparse
import json
from pathlib import Path

from .contract import validate_request
from .browser import BrowserRuntime


def main() -> None:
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

    args = parser.parse_args()

    if args.command == "validate":
        data = json.loads(
            args.file.read_text(encoding="utf-8")
        )
        validate_request(data)
        print("VALID: UCTP v1 request")

    elif args.command == "browser-check":
        manager, browser = BrowserRuntime().open_browser()

        try:
            page = browser.new_page()
            page.goto(args.url, wait_until="domcontentloaded")
            print("BROWSER: CONNECTED")
            print("URL:", page.url)
            print("TITLE:", page.title())
        finally:
            browser.close()
            manager.stop()


if __name__ == "__main__":
    main()