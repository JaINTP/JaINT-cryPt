"""Runner that executes codec strategies."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from typing import List, Optional, Sequence, Tuple

from .registry import CodecRegistry
from .types import Mode


class CodecRunner:
    """Runs selected strategies and returns (label, output) pairs."""

    def __init__(self, registry: CodecRegistry, max_workers: Optional[int] = None) -> None:
        self.registry = registry
        self._executor = ThreadPoolExecutor(max_workers=max_workers)

    def run(
        self, s: str, mode: Mode, keys: Optional[Sequence[str]]
    ) -> List[Tuple[str, str]]:
        """Execute strategies, leveraging threads for concurrency."""

        pairs = (
            list(self.registry.items())
            if keys is None
            else [(k, self.registry.get(k)) for k in keys]
        )

        method_name = "encode" if mode == Mode.ENCODE else "decode"

        label_methods = [
            (strat.label(), getattr(strat, method_name))
            for _, strat in pairs
        ]

        return list(
            self._executor.map(
                lambda lm: (lm[0], lm[1](s)),
                label_methods,
            )
        )

    def close(self) -> None:
        """Shutdown the executor to clean up threads."""
        self._executor.shutdown(wait=True)

    def __del__(self) -> None:  # pragma: no cover - defensive cleanup
        self.close()

