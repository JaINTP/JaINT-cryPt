import io
import pytest

from jaint_crypt.output import RichPresenter, UnixFilter


def test_unixfilter(capsys):
    UnixFilter.print_value("x")
    assert capsys.readouterr().out == "x\n"
    UnixFilter.print_value("y", newline=False)
    assert capsys.readouterr().out == "y"


def test_rich_presenter(monkeypatch):
    presenter = RichPresenter()
    calls = []
    monkeypatch.setattr(presenter.console, "print", lambda *a, **k: calls.append(a))
    presenter.render([("A", "B")], "Title", "Sub")
    assert calls

    
def test_rich_presenter_missing(monkeypatch):
    monkeypatch.setattr("jaint_crypt.output.Console", None)
    with pytest.raises(RuntimeError):
        RichPresenter()
