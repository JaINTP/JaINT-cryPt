"""Strategy interface definition for codecs."""

from __future__ import annotations

from abc import ABC, abstractmethod


class CodecStrategy(ABC):
    """Strategy interface for codecs. Implement encode and/or decode."""

    @abstractmethod
    def key(self) -> str: ...

    @abstractmethod
    def label(self) -> str: ...

    def encode(self, s: str) -> str:
        raise NotImplementedError(f"{self.key()} does not support encode()")

    def decode(self, s: str) -> str:
        raise NotImplementedError(f"{self.key()} does not support decode()")
