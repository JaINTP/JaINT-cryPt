"""Shared type definitions for JaiNT-cryPt."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Mode(str, Enum):
    """Operation mode for codecs."""

    ENCODE = "encode"
    DECODE = "decode"


@dataclass(frozen=True)
class OpDescriptor:
    """Descriptor for registered operations."""

    key: str
    label: str
