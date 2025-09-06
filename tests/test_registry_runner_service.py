from __future__ import annotations

import io
import sys
import pytest

from jaint_crypt.core.registry import CodecRegistry
from jaint_crypt.core.runner import CodecRunner
from jaint_crypt.core.service import CodecService
from jaint_crypt.core.strategies_std import DEFAULT_STRATEGIES
from jaint_crypt.core.types import Mode


def test_registry_basic():
    reg = CodecRegistry(DEFAULT_STRATEGIES[:2])
    assert reg.keys() == [s.key() for s in DEFAULT_STRATEGIES[:2]]
    assert list(reg.items())[0][0] == DEFAULT_STRATEGIES[0].key()
    desc = reg.describe()[0]
    assert desc.key == DEFAULT_STRATEGIES[0].key()
    assert reg.get(DEFAULT_STRATEGIES[0].key()) is DEFAULT_STRATEGIES[0]


def test_runner_run_selected():
    reg = CodecRegistry(DEFAULT_STRATEGIES[:2])
    runner = CodecRunner(reg, max_workers=2)
    res_all = runner.run("hi", Mode.ENCODE, None)
    assert len(res_all) == 2
    key = DEFAULT_STRATEGIES[1].key()
    res_one = runner.run("hi", Mode.ENCODE, keys=[key])
    assert res_one == [
        (DEFAULT_STRATEGIES[1].label(), DEFAULT_STRATEGIES[1].encode("hi"))
    ]
    runner.close()


def test_service_default_and_capabilities():
    service = CodecService.default()
    caps = {m["key"]: m for m in service.capabilities()}
    assert "url" in caps and caps["sql"]["decode"] is False
    result = service.run("hi", Mode.ENCODE, keys=["url"])
    assert result[0][1] == DEFAULT_STRATEGIES[0].encode("hi")


def test_read_input_from_file_and_stdin(tmp_path, monkeypatch):
    file = tmp_path / "inp.txt"
    file.write_text("abc")
    assert CodecService.read_input(None, str(file)) == "abc"

    class FakeStdin(io.StringIO):
        def isatty(self):
            return False

    monkeypatch.setattr(sys, "stdin", FakeStdin("xyz"))
    assert CodecService.read_input(None, None) == "xyz"

    file.write_text("a" * 1_000_001)
    with pytest.raises(ValueError):
        CodecService.read_input(None, str(file))

    class TooBig(io.StringIO):
        def isatty(self):
            return False

    monkeypatch.setattr(sys, "stdin", TooBig("a" * 1_000_001))
    with pytest.raises(ValueError):
        CodecService.read_input(None, None)
