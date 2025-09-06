import types
import asyncio

from textual.widgets import Select

from jaint_crypt.core.types import Mode
import jaint_crypt.tui as tui_module
from jaint_crypt.tui import TUIApp, PaletteCommands


def test_set_mode_and_actions(monkeypatch):
    app = TUIApp()
    app.mode_select = types.SimpleNamespace(value="")
    app.notify = lambda *a, **k: None
    app.set_mode(Mode.DECODE)
    assert app.mode == Mode.DECODE and app.mode_select.value == Mode.DECODE.value
    app.action_encode()
    assert app.mode == Mode.ENCODE
    app.action_decode()
    assert app.mode == Mode.DECODE


def test_run_one_and_defaults(monkeypatch):
    app = TUIApp()
    app.mode_select = types.SimpleNamespace(value="")
    app.notify = lambda *a, **k: None
    app.input_box = types.SimpleNamespace(value="data")
    app.name_input = types.SimpleNamespace(value="name")
    app.tag_input = types.SimpleNamespace(value="")
    rows = []
    app.table = types.SimpleNamespace(
        add_rows=lambda r: rows.extend(r),
        clear=lambda: None,
    )
    saved = []
    monkeypatch.setattr(tui_module, "insert_rows", lambda r: saved.append(r))
    monkeypatch.setattr(tui_module, "recent", lambda limit=250: [])
    app.run_one("url")
    assert saved
    saved.clear()
    app.run_defaults()
    assert saved


def test_refresh_history(monkeypatch):
    app = TUIApp()
    rows = []
    cleared = []
    app.table = types.SimpleNamespace(clear=lambda: cleared.append(True), add_rows=lambda r: rows.extend(r))
    monkeypatch.setattr(tui_module, "recent", lambda limit=250: [(1, 0, "encode", "url", "URL", "i", "o", "n", "t")])
    app.refresh_history()
    assert cleared and rows


def test_get_input_and_meta():
    app = TUIApp()
    app.input_box = types.SimpleNamespace(value="a")
    app.name_input = types.SimpleNamespace(value="n")
    app.tag_input = types.SimpleNamespace(value="t")
    assert app._get_input_and_meta() == ("a", "n", "t")


def test_run_one_and_defaults_empty(monkeypatch):
    app = TUIApp()
    notes = []
    app.input_box = types.SimpleNamespace(value="")
    app.notify = lambda *a, **k: notes.append(a[0])
    app.mode_select = types.SimpleNamespace(value="")
    app.name_input = types.SimpleNamespace(value="")
    app.tag_input = types.SimpleNamespace(value="")
    app.run_one("url")
    app.run_defaults()
    assert len(notes) == 2


def test_actions_refresh_and_quit(monkeypatch):
    app = TUIApp()
    called = []
    app.refresh_history = lambda: called.append("refresh")
    app.exit = lambda: called.append("exit")
    app.action_refresh()
    app.action_quit()
    assert called == ["refresh", "exit"]


def test_action_defaults():
    app = TUIApp()
    called = []
    app.run_defaults = lambda: called.append("defaults")
    app.action_defaults()
    assert called == ["defaults"]


def test_action_save_meta(monkeypatch):
    app = TUIApp()
    notes = []
    app.notify = lambda *a, **k: notes.append(a[0])
    app.table = types.SimpleNamespace(cursor_row=None)
    app.action_save_meta()
    assert "Select a history row" in notes[-1]

    updates = []
    app.table = types.SimpleNamespace(cursor_row=0, get_row_at=lambda r: ["1"])
    app.name_input = types.SimpleNamespace(value="n")
    app.tag_input = types.SimpleNamespace(value="t")
    app.refresh_history = lambda: None
    monkeypatch.setattr(tui_module, "update_meta", lambda rid, n, t: updates.append((rid, n, t)))
    app.action_save_meta()
    assert updates and updates[0][0] == 1


def test_action_save_meta_invalid_id():
    app = TUIApp()
    notes = []
    app.notify = lambda msg, **k: notes.append(msg)
    app.table = types.SimpleNamespace(cursor_row=0, get_row_at=lambda r: ["bad"])
    app.name_input = types.SimpleNamespace(value="")
    app.tag_input = types.SimpleNamespace(value="")
    app.refresh_history = lambda: None
    app.action_save_meta()
    assert "Cannot parse selected row id" in notes[-1]


def test_on_button_pressed_and_select_changed(monkeypatch):
    app = TUIApp()
    calls = []
    app.op_select = types.SimpleNamespace(value="url")
    app.run_one = lambda key: calls.append(key)
    app.run_defaults = lambda: calls.append("defaults")
    event = types.SimpleNamespace(button=types.SimpleNamespace(id="run_one"))
    asyncio.run(app.on_button_pressed(event))
    assert calls == ["url"]

    app.op_select.value = Select.BLANK
    event = types.SimpleNamespace(button=types.SimpleNamespace(id="run_one"))
    asyncio.run(app.on_button_pressed(event))
    assert calls == ["url", "defaults"]

    event = types.SimpleNamespace(button=types.SimpleNamespace(id="run_defaults"))
    asyncio.run(app.on_button_pressed(event))
    assert calls == ["url", "defaults", "defaults"]

    app.mode_select = types.SimpleNamespace()
    app.set_mode = lambda m: calls.append(m)
    event = types.SimpleNamespace(select=app.mode_select, value=Mode.DECODE.value)
    asyncio.run(app.on_select_changed(event))
    assert calls[-1] == Mode.DECODE


def test_palette_commands(monkeypatch):
    app = TUIApp()
    app.set_mode = lambda m: None
    app.run_defaults = lambda: None
    app.run_one = lambda k: None
    screen = types.SimpleNamespace(app=app)
    pc = PaletteCommands(screen)
    asyncio.run(pc.startup())

    async def collect_search():
        return [hit async for hit in pc.search("run")]

    hits = asyncio.run(collect_search())
    assert hits

    async def collect_disc():
        return [hit async for hit in pc.discover()]

    disc = asyncio.run(collect_disc())
    assert disc
    asyncio.run(pc.shutdown())


def test_tui_main(monkeypatch):
    called = []
    monkeypatch.setattr(tui_module.TUIApp, "run", lambda self: called.append(True))
    tui_module.main()
    assert called
