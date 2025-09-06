import importlib
import os
from pathlib import Path


def test_data_home_env(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    from jaint_crypt.util import xdg

    importlib.reload(xdg)
    assert xdg.data_home("app") == tmp_path / "app"


def test_data_home_home(monkeypatch, tmp_path):
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    from jaint_crypt.util import xdg

    importlib.reload(xdg)
    assert xdg.data_home("app") == Path(tmp_path) / ".app"
