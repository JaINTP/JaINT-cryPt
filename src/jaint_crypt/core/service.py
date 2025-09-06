"""Shared service layer for codec operations."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import Optional, Sequence, Tuple, List

from .registry import CodecRegistry
from .runner import CodecRunner
from .strategy import CodecStrategy
from .types import Mode


@dataclass
class CodecService:
    """High level facade providing registry, runner and helpers."""

    registry: CodecRegistry
    runner: CodecRunner

    @classmethod
    def default(cls) -> "CodecService":
        """Build a service with the default strategy set."""
        from .strategies_std import DEFAULT_STRATEGIES

        registry = CodecRegistry(DEFAULT_STRATEGIES)
        runner = CodecRunner(registry)
        return cls(registry=registry, runner=runner)

    @staticmethod
    def read_input(
        arg_input: str | None,
        from_file: str | None,
        max_bytes: int = 1_000_000,
    ) -> str | None:
        """Read input from argument, file or stdin with a size limit."""
        s = arg_input
        if s is None and from_file:
            with open(from_file, "r", encoding="utf-8", errors="replace") as f:
                s = f.read(max_bytes + 1)
                if len(s) > max_bytes:
                    raise ValueError("Input too large")
        if s is None and not sys.stdin.isatty():
            s = sys.stdin.read(max_bytes + 1)
            if len(s) > max_bytes:
                raise ValueError("Input too large")
        return s

    def capabilities(self) -> list[dict]:
        """Return registry capabilities metadata."""
        out: list[dict] = []
        for key, strat in self.registry.items():
            enc_supported = strat.__class__.encode is not CodecStrategy.encode
            dec_supported = strat.__class__.decode is not CodecStrategy.decode
            out.append(
                {
                    "key": key,
                    "label": strat.label(),
                    "encode": bool(enc_supported),
                    "decode": bool(dec_supported),
                }
            )
        return out

    def run(
        self, s: str, mode: Mode, keys: Optional[Sequence[str]] = None
    ) -> List[Tuple[str, str]]:
        """Run selected strategies through the runner."""
        return self.runner.run(s, mode=mode, keys=keys)
