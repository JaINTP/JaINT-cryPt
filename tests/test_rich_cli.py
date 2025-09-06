import sys

import pytest

from jaint_crypt import rich as rich_cli
from jaint_crypt.core.service import CodecService


def test_print_ops_plain_and_rich(capsys):
    service = CodecService.default()
    meta = service.capabilities()
    rich_cli._print_ops_plain(meta, "keys")
    assert "url" in capsys.readouterr().out
    rich_cli._print_ops_plain(meta, "json")
    assert "url" in capsys.readouterr().out
    rich_cli._print_ops_plain(meta, "table")
    assert "key\tlabel" in capsys.readouterr().out
    rich_cli._print_ops_plain(meta, "other")
    assert "url" in capsys.readouterr().out
    rich_cli._print_ops_rich(meta)
    assert capsys.readouterr().out


def test_rich_cli_list_ops(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["prog", "--list-ops", "keys"])
    rich_cli.main()
    assert "url" in capsys.readouterr().out


def test_rich_cli_list_ops_rich(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["prog", "--list-ops", "rich"])
    rich_cli.main()
    assert "JaiNT-cryPt operations" in capsys.readouterr().out


def test_rich_cli_no_input(monkeypatch):
    msgs = []
    monkeypatch.setattr(rich_cli.argparse.ArgumentParser, "error", lambda self, msg: msgs.append(msg))
    monkeypatch.setattr(rich_cli.CodecService, "read_input", staticmethod(lambda *a, **k: None))
    monkeypatch.setattr(sys, "argv", ["prog", "--url"])
    rich_cli.main()
    assert msgs and "No input provided" in msgs[0]


def test_rich_cli_run(monkeypatch):
    captured = []

    class FakePresenter:
        def render(self, rows, title, subtitle):
            captured.append((rows, title, subtitle))

    monkeypatch.setattr(rich_cli, "insert_rows", lambda rows: None)
    monkeypatch.setattr(rich_cli, "RichPresenter", lambda: FakePresenter())
    monkeypatch.setattr(sys, "argv", ["prog", "--url", "test"])
    rich_cli.main()
    expected = CodecService.default().registry.get("url").label()
    assert captured and captured[0][0][0][0] == expected
