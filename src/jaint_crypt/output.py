"""Output helpers for JaiNT-cryPt."""

from __future__ import annotations

import sys
from typing import Sequence, Tuple

# Rich is optional; only needed by RichPresenter.
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.theme import Theme
except Exception:  # pragma: no cover
    Console = None  # type: ignore


class UnixFilter:
    """Unix-style output: print ONLY the value (suitable for pipes / redirects)."""

    @staticmethod
    def print_value(value: str, *, newline: bool = True) -> None:
        if newline:
            print(value)
        else:
            sys.stdout.write(value)
            sys.stdout.flush()


class RichPresenter:
    """Pretty table rendering for multiple (label, value) pairs (used by jaint-crypt-show)."""

    def __init__(self) -> None:
        if Console is None:
            raise RuntimeError(
                "Rich not available. Install 'rich' or use the unix 'jaint-crypt' command."
            )
        self.console = Console(theme=Theme({"meta": "bold cyan"}))

    def render(
        self, rows: Sequence[Tuple[str, str]], title: str, subtitle: str
    ) -> None:
        table = Table(header_style="bold", expand=True)
        table.add_column("Operation", style="cyan", no_wrap=True)
        table.add_column("Output", style="white", overflow="fold")
        for lbl, val in rows:
            table.add_row(lbl, str(val))
        self.console.print(
            Panel.fit(
                table,
                title=f"[meta]{title}[/meta]",
                subtitle=subtitle,
                border_style="cyan",
            )
        )
