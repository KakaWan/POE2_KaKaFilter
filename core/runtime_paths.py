"""Runtime path helpers supporting both source execution and PyInstaller frozen EXEs."""

from __future__ import annotations

import pathlib
import sys


def is_frozen() -> bool:
    """Return True when running inside a PyInstaller / frozen executable."""
    return bool(getattr(sys, "frozen", False))


def get_app_root(fallback: pathlib.Path | None = None) -> pathlib.Path:
    """Return the writable application directory (folder containing the EXE, or project root)."""
    if is_frozen():
        return pathlib.Path(sys.executable).resolve().parent
    if fallback is not None:
        return fallback.resolve()
    return pathlib.Path(__file__).resolve().parent.parent


def get_bundle_root(fallback: pathlib.Path | None = None) -> pathlib.Path:
    """Return the read-only bundled resource directory (_MEIPASS when frozen, else project root)."""
    if is_frozen():
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            return pathlib.Path(meipass).resolve()
        return pathlib.Path(sys.executable).resolve().parent
    if fallback is not None:
        return fallback.resolve()
    return pathlib.Path(__file__).resolve().parent.parent
