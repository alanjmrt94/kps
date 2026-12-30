"""Escritura de archivos sin seguir enlaces simbólicos."""

from __future__ import annotations

import os
from pathlib import Path


def read_text_nofollow(path: Path) -> str:
    """Lee texto sin seguir un symlink en ``path`` (O_NOFOLLOW si existe)."""
    flags = os.O_RDONLY
    nofollow = getattr(os, "O_NOFOLLOW", 0)
    if nofollow:
        flags |= nofollow
    fd = os.open(path, flags)
    try:
        with os.fdopen(fd, "r", encoding="utf-8") as handle:
            fd = -1
            return handle.read()
    finally:
        if fd >= 0:
            os.close(fd)


def write_text_nofollow(path: Path, text: str, *, mode: int = 0o600) -> None:
    """Escribe texto sin seguir un symlink en ``path`` (O_NOFOLLOW si existe)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
    nofollow = getattr(os, "O_NOFOLLOW", 0)
    if nofollow:
        flags |= nofollow
    fd = os.open(path, flags, mode)
    try:
        os.write(fd, text.encode("utf-8"))
    finally:
        os.close(fd)


def open_append_nofollow(path: Path, *, mode: int = 0o600):
    """Abre un archivo en append sin seguir symlink; el caller cierra el handle."""
    path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND
    nofollow = getattr(os, "O_NOFOLLOW", 0)
    if nofollow:
        flags |= nofollow
    fd = os.open(path, flags, mode)
    return os.fdopen(fd, "a", encoding="utf-8")
