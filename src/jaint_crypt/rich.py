"""Rich table CLI for JaiNT-cryPt."""

from __future__ import annotations

import argparse
import json

from rich.console import Console
from rich.table import Table
from rich.theme import Theme

from .core.service import CodecService
from .core.types import Mode
from .output import RichPresenter
from .persistence.repo import insert_rows


def _print_ops_plain(meta: list[dict], fmt: str) -> None:
    """Plain outputs for listing (keys/json/table)."""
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


def _print_ops_rich(meta: list[dict]) -> None:
    """Rich table output for listing; encode/decode columns right-aligned."""
    console = Console(theme=Theme({"meta": "bold cyan"}))
    table = Table(title="JaiNT-cryPt operations", header_style="bold", expand=True)
    table.add_column("Key", style="cyan", no_wrap=True)
    table.add_column("Label", style="white")
    table.add_column("Encode", justify="right")
    table.add_column("Decode", justify="right")
    for m in meta:
        enc = "✓" if m["encode"] else "—"
        dec = "✓" if m["decode"] else "—"
        table.add_row(m["key"], m["label"], enc, dec)
    console.print(table)


def main() -> None:
    """Entry point for the Rich table CLI."""

    service = CodecService.default()
    keys = service.registry.keys()

    ap = argparse.ArgumentParser(
        description="JaiNT-cryPt — Pretty viewer: multi-op Rich table with history."
    )
    ap.add_argument(
        "--list-ops",
        nargs="?",
        const="keys",
        choices=["keys", "json", "table", "rich"],
        help="List supported operations and exit. Default: keys. Use 'rich' for a colored table.",
    )
    ap.add_argument("input", nargs="?", help="Input string (or pipe via stdin)")
    ap.add_argument("--from-file", help="Read input from file (UTF-8)")
    ap.add_argument(
        "--decode", action="store_true", help="Run decoders instead of encoders"
    )
    for key in keys:
        ap.add_argument(f"--{key}", action="store_true", help=f"Include {key}")
    ap.add_argument("--name", help="Optional name saved in history")
    ap.add_argument("--tag", help="Optional tag saved in history")

    args = ap.parse_args()

    if args.list_ops:
        meta = service.capabilities()
        if args.list_ops == "rich":
            _print_ops_rich(meta)
        else:
            _print_ops_plain(meta, args.list_ops)
        return

    s = service.read_input(args.input, args.from_file)
    if s is None:
        ap.error("No input provided. Pass input, --from-file, or pipe.")
        return

    mode = Mode.DECODE if args.decode else Mode.ENCODE
    selected = [k for k in keys if getattr(args, k)] or list(keys)
    results = service.run(s, mode=mode, keys=selected)

    insert_rows(
        [
            (
                mode.value,
                key,
                result[0],
                s,
                result[1],
                args.name,
                args.tag,
            )
            for key, result in zip(selected, results)
        ]
    )

    presenter = RichPresenter()
    presenter.render(results, f"JaiNT-cryPt ({mode.value})", f"Input ({len(s)} chars)")
