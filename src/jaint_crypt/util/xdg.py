"""Minimal XDG helpers."""

from __future__ import annotations

import os
from pathlib import Path


def data_home(app_folder: str = "jaint_crypt") -> Path:
    """Return XDG-compliant data directory for the application."""
    xdg = os.environ.get("XDG_DATA_HOME")
    if xdg:
        return Path(xdg) / app_folder
    return Path.home() / f".{app_folder}"
