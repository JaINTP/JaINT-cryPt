import sys

import pytest

from jaint_crypt import cli
from jaint_crypt.core.service import CodecService


def test_print_ops_formats(capsys):
    service = CodecService.default()
    cli._print_ops(service, "keys")
    out = capsys.readouterr().out
    assert "url" in out
    cli._print_ops(service, "json")
    assert "url" in capsys.readouterr().out
    cli._print_ops(service, "table")
    assert "key\tlabel" in capsys.readouterr().out
    cli._print_ops(service, "unknown")
    assert "url" in capsys.readouterr().out


def test_main_missing_op(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["prog", "hello"])
    with pytest.raises(SystemExit):
        cli.main()


def test_main_encode(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(sys, "argv", ["prog", "--op", "url", "hello world"])
    cli.main()
    assert capsys.readouterr().out.strip() == "hello%20world"


def test_main_save(monkeypatch, capsys, tmp_path):
    calls = []
    monkeypatch.setattr(cli, "insert_rows", lambda rows: calls.append(rows))
    monkeypatch.setattr(sys, "argv", ["prog", "--op", "url", "--save", "hi"])
    cli.main()
    assert calls and calls[0][0][0] == "encode"


def test_main_list_ops(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["prog", "--list-ops", "keys"])
    cli.main()
    assert "url" in capsys.readouterr().out


def test_main_missing_op_no_exit(monkeypatch):
    msgs = []
    monkeypatch.setattr(cli.argparse.ArgumentParser, "error", lambda self, msg: msgs.append(msg))
    monkeypatch.setattr(sys, "argv", ["prog", "hello"])
    cli.main()
    assert msgs and "Missing --op" in msgs[0]


def test_main_no_input(monkeypatch):
    msgs = []
    monkeypatch.setattr(cli.argparse.ArgumentParser, "error", lambda self, msg: msgs.append(msg))
    monkeypatch.setattr(cli.CodecService, "read_input", staticmethod(lambda *a, **k: None))
    monkeypatch.setattr(sys, "argv", ["prog", "--op", "url"])
    cli.main()
    assert msgs and "No input provided" in msgs[0]
