import argparse
import json
from pathlib import Path
from .contract import validate_request


def main() -> None:
    parser = argparse.ArgumentParser(prog="uctp")
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate", help="Validate a UCTP v1 JSON request")
    validate.add_argument("file", type=Path)
    args = parser.parse_args()
    if args.command == "validate":
        data = json.loads(args.file.read_text(encoding="utf-8"))
        validate_request(data)
        print("VALID: UCTP v1 request")
