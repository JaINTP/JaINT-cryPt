"""Textual TUI for JaiNT-cryPt."""

from __future__ import annotations

import time
from functools import partial
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.command import DiscoveryHit, Hit, Hits, Provider
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, DataTable, Footer, Header, Input, Label, Select

from .core.types import Mode
from .core.service import CodecService
from .core.strategies_std import DEFAULT_ORDER
from .persistence.repo import insert_rows, recent, update_meta


class PaletteCommands(Provider):
    """
    Command provider for JaiNT-cryPt.

    Adds:
      - 'mode encode' / 'mode decode'
      - 'run defaults'
      - 'run <op_key>' for each codec in DEFAULT_ORDER
    """

    async def startup(self) -> None:
        # Prepare data needed for searches; cheap here but kept for parity with the example
        app = self.app
        assert isinstance(app, TUIApp)
        self.op_keys = list(DEFAULT_ORDER)

    async def search(self, query: str) -> Hits:
        matcher = self.matcher(query)
        app = self.app
        assert isinstance(app, TUIApp)

        # Static commands
        for cmd, cb, help_text in [
            (
                "mode encode",
                partial(app.set_mode, Mode.ENCODE),
                "Switch to encode mode",
            ),
            (
                "mode decode",
                partial(app.set_mode, Mode.DECODE),
                "Switch to decode mode",
            ),
            ("run defaults", app.run_defaults, "Run the default set of operations"),
        ]:
            score = matcher.match(cmd)
            if score > 0:
                yield Hit(score, matcher.highlight(cmd), cb, help=help_text)

        # Dynamic commands: run <op_key>
        for key in self.op_keys:
            text = f"run {key}"
            score = matcher.match(text)
            if score > 0:
                yield Hit(
                    score,
                    matcher.highlight(text),
                    partial(app.run_one, key),
                    help=f"Run a single operation: {key}",
                )

    async def discover(self):
        """Show quick actions when the palette opens with an empty query."""
        app = self.app
        assert isinstance(app, TUIApp)

        # High-value first commands
        yield DiscoveryHit(
            "run defaults",
            app.run_defaults,
            help="Run the default set of operations for the current mode",
        )
        yield DiscoveryHit(
            "mode encode",
            partial(app.set_mode, Mode.ENCODE),
            help="Switch to encode mode",
        )
        yield DiscoveryHit(
            "mode decode",
            partial(app.set_mode, Mode.DECODE),
            help="Switch to decode mode",
        )

        # Suggest the first few ops
        for key in self.op_keys[:5]:
            yield DiscoveryHit(
                f"run {key}",
                partial(app.run_one, key),
                help=f"Run a single operation: {key}",
            )

    async def shutdown(self) -> None:
        # Nothing to clean up here, but provided for completeness
        return


class TUIApp(App):
    """JaiNT-cryPt TUI"""

    CSS = """
    Screen { layout: vertical; }
    #main { height: 1fr; }
    #left { width: 36%; min-width: 40; border: solid $accent; }
    #right { width: 64%; border: solid $accent; }
    DataTable { height: 1fr; }
    """

    # Use Textual's built-in command palette (Ctrl+P)
    BINDINGS = [
        Binding("ctrl+p", "command_palette", "Command Palette"),  # <-- built-in action
        Binding("e", "encode", "Encode"),
        Binding("d", "decode", "Decode"),
        Binding("a", "defaults", "Run defaults"),
        Binding("r", "refresh", "Refresh history"),
        Binding("q", "quit", "Quit"),
        Binding("s", "save_meta", "Save name/tag on selected row"),
    ]

    # Register our command provider
    COMMANDS = App.COMMANDS | {PaletteCommands}

    TITLE: str = "JaiNT-cryPt"

    def __init__(self):
        super().__init__()
        self.service = CodecService.default()
        self.mode: Mode = Mode.ENCODE

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal(id="main"):
            with Vertical(id="left"):
                yield Label("Input")
                self.input_box = Input(placeholder="Type or paste payload…")
                yield self.input_box

                yield Label("Name (optional)")
                self.name_input = Input(placeholder="e.g. login-bypass")
                yield self.name_input

                yield Label("Tag (optional)")
                self.tag_input = Input(placeholder="e.g. xss, waf, demo")
                yield self.tag_input

                yield Label("Mode")
                self.mode_select = Select(
                    options=[
                        ("Encode", Mode.ENCODE.value),
                        ("Decode", Mode.DECODE.value),
                    ],
                    value=Mode.ENCODE.value,
                )
                yield self.mode_select

                yield Label("Operation (optional)")
                self.op_select = Select(
                    options=[(k, k) for k in DEFAULT_ORDER],
                    allow_blank=True,
                    value=Select.BLANK,  # proper blank sentinel
                )
                yield self.op_select

                with Horizontal():
                    yield Button("Run Selected", id="run_one", variant="primary")
                    yield Button("Run Defaults", id="run_defaults")

            with Vertical(id="right"):
                self.table = DataTable(zebra_stripes=True)
                self.table.add_columns(
                    "ID", "When", "Mode", "Op", "Name", "Tag", "Input", "Output"
                )
                yield self.table

        yield Footer()

    def on_mount(self):
        self.refresh_history()
        self.input_box.focus()

    # ===== Actions =====

    def action_encode(self):
        self.set_mode(Mode.ENCODE)

    def action_decode(self):
        self.set_mode(Mode.DECODE)

    def action_defaults(self):
        self.run_defaults()

    def action_refresh(self):
        self.refresh_history()

    def action_quit(self):
        self.exit()

    def action_save_meta(self):
        # Update name/tag on the row selected in the table
        if self.table.cursor_row is None:
            self.notify("Select a history row first", severity="warning")
            return
        row = self.table.get_row_at(self.table.cursor_row)
        try:
            rid = int(row[0])  # ID column
        except Exception:
            self.notify("Cannot parse selected row id", severity="error")
            return
        name = self.name_input.value or None
        tag = self.tag_input.value or None
        update_meta(rid, name, tag)
        self.notify(f"Saved name/tag to row {rid}")
        self.refresh_history()

    # ===== Helpers =====

    def set_mode(self, mode: Mode):
        self.mode = mode
        self.mode_select.value = mode.value
        self.notify(f"Mode set to {mode.value}")

    def refresh_history(self):
        self.table.clear()
        rows = [
            (
                str(rid),
                time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts)),
                mode,
                f"{op_key} ({op_label})",
                name or "",
                tag or "",
                inp,
                out,
            )
            for rid, ts, mode, op_key, op_label, inp, out, name, tag in recent()
        ]
        if rows:
            self.table.add_rows(rows)

    def _get_input_and_meta(self):
        s = self.input_box.value or ""
        name = self.name_input.value or None
        tag = self.tag_input.value or None
        return s, name, tag

    def run_one(self, key: str):
        s = self.input_box.value or ""
        if not s:
            self.notify("Input is empty", severity="warning")
            return
        name = self.name_input.value or None
        tag = self.tag_input.value or None

        key = str(key)  # ensure string
        results = self.service.run(s, self.mode, keys=[key])
        insert_rows(
            [(self.mode.value, key, results[0][0], s, results[0][1], name, tag)]
        )
        self.refresh_history()
        self.notify(f"Ran {self.mode.value}:{key}")

    def run_defaults(self):
        s, name, tag = self._get_input_and_meta()
        if not s:
            self.notify("Input is empty", severity="warning")
            return
        keys = list(DEFAULT_ORDER)
        results = self.service.run(s, self.mode, keys=keys)
        insert_rows(
            [
                (self.mode.value, key, result[0], s, result[1], name, tag)
                for key, result in zip(keys, results)
            ]
        )
        self.refresh_history()
        self.notify(f"Ran {self.mode.value} defaults ({len(keys)} ops)")

    # ===== UI events =====

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "run_one":
            key = self.op_select.value
            if key in (None, Select.BLANK):
                self.run_defaults()
            else:
                self.run_one(str(key))
        elif event.button.id == "run_defaults":
            self.run_defaults()

    async def on_select_changed(self, event: Select.Changed) -> None:
        if event.select is self.mode_select:
            self.set_mode(Mode(event.value))


def main() -> None:
    """Entry point for the TUI."""

    TUIApp().run()
