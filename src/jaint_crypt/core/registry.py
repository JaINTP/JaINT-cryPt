"""Registry mapping keys to codec strategies."""

from __future__ import annotations

from typing import Dict, Iterable, List

from .strategy import CodecStrategy
from .types import OpDescriptor


class CodecRegistry:
    """Registry for codec strategies keyed by string."""

    def __init__(self, strategies: Iterable[CodecStrategy]) -> None:
        # dict preserves insertion order
        self._by_key: Dict[str, CodecStrategy] = {s.key(): s for s in strategies}

    def keys(self) -> List[str]:
        """Return registered keys."""
        return list(self._by_key.keys())

    def items(self) -> Iterable[tuple[str, CodecStrategy]]:
        """Return iterator of (key, strategy) pairs."""
        return self._by_key.items()

    def describe(self) -> List[OpDescriptor]:
        """Return descriptors for all registered operations."""
        return [
            OpDescriptor(key=k, label=self._by_key[k].label()) for k in self._by_key
        ]

    def get(self, key: str) -> CodecStrategy:
        """Fetch the strategy for *key*."""
        return self._by_key[key]
