"""Command-line interface for JaiNT-cryPt."""

from __future__ import annotations

import argparse
import json

from .core.service import CodecService
from .core.types import Mode
from .output import UnixFilter
from .persistence.repo import insert_rows


def _print_ops(service: CodecService, fmt: str) -> None:
    """Print supported operations and exit."""
    meta = service.capabilities()
    if fmt == "keys":
        for m in meta:
            print(m["key"])
        return
    if fmt == "json":
        print(json.dumps(meta, ensure_ascii=False))
        return
    if fmt == "table":
        print("key\tlabel\tencode\tdecode")
        for m in meta:
            print(f"{m['key']}\t{m['label']}\t{int(m['encode'])}\t{int(m['decode'])}")
        return
    for m in meta:
        print(m["key"])


def main() -> None:
    """Entry point for the basic CLI."""

    service = CodecService.default()
    keys = service.registry.keys()

    ap = argparse.ArgumentParser(
        description="JaiNT-cryPt — Runs a SINGLE operation and prints ONLY the value."
    )
    ap.add_argument("input", nargs="?", help="Input string (or pipe via stdin)")
    ap.add_argument("--from-file", help="Read input from file (UTF-8)")
    ap.add_argument(
        "--decode", action="store_true", help="Run decoder instead of encoder"
    )

    ap.add_argument(
        "--list-ops",
        nargs="?",
        const="keys",
        choices=["keys", "json", "table"],
        help="List supported operations and exit. Default format: 'keys'.",
    )

    ap.add_argument(
        "--op",
        choices=keys,
        help="Operation key to run. Example: --op url | --op b64 | --op hex …",
    )

    ap.add_argument(
        "--no-newline", action="store_true", help="Suppress trailing newline"
    )
    ap.add_argument("--save", action="store_true", help="Also save to history")
    ap.add_argument("--name", help="Optional name saved in history")
    ap.add_argument("--tag", help="Optional tag saved in history")

    args = ap.parse_args()

    if args.list_ops:
        _print_ops(service, args.list_ops)
        return

    if not args.op:
        ap.error("Missing --op. Use --list-ops to see supported operations.")
        return

    s = service.read_input(args.input, args.from_file)
    if s is None:
        ap.error("No input provided. Pass input, --from-file, or pipe.")
        return

    mode = Mode.DECODE if args.decode else Mode.ENCODE

    key = args.op
    value = service.run(s, mode=mode, keys=[key])[0][1]

    UnixFilter.print_value(str(value), newline=not args.no_newline)

    if args.save:
        insert_rows(
            [
                (
                    mode.value,
                    key,
                    service.registry.get(key).label(),
                    s,
                    str(value),
                    args.name,
                    args.tag,
                )
            ]
        )
