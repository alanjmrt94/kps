"""Ruta AppImage de confianza (solo el proceso empaquetado actual)."""

from __future__ import annotations

import os
from pathlib import Path

from utils.install import is_bundled


def trusted_appimage_path() -> Path | None:
    """
    Devuelve ``$APPIMAGE`` solo si este proceso corre empaquetado y la ruta
    es un archivo absoluto, ejecutable y del usuario o de root.
    """
    raw = os.environ.get("APPIMAGE") or ""
    if not raw or not is_bundled():
        return None
    path = Path(raw)
    if not path.is_absolute():
        return None
    try:
        resolved = path.resolve(strict=True)
        owner = resolved.stat().st_uid
    except OSError:
        return None
    trusted = (
        resolved.is_file()
        and os.access(resolved, os.X_OK)
        and owner in (0, os.getuid())
    )
    return resolved if trusted else None
