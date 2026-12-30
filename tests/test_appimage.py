"""Tests de la ruta AppImage de confianza."""


# pylint: disable=protected-access,import-outside-toplevel,consider-using-from-import
from __future__ import annotations

import os
from pathlib import Path
from unittest.mock import patch

import pytest

from utils.appimage import trusted_appimage_path


def test_trusted_appimage_requires_bundle(tmp_path: Path, monkeypatch) -> None:
    """Sin proceso empaquetado se ignora APPIMAGE."""
    appimage = tmp_path / "kps.AppImage"
    appimage.write_text("x", encoding="utf-8")
    appimage.chmod(0o755)
    monkeypatch.setenv("APPIMAGE", str(appimage))
    with patch("utils.appimage.is_bundled", return_value=False):
        assert trusted_appimage_path() is None


@pytest.mark.skipif(os.name == "nt", reason="AppImage y bits POSIX no aplican en Windows")
def test_trusted_appimage_ok(tmp_path: Path, monkeypatch) -> None:
    """AppImage absoluto, ejecutable y empaquetado es de confianza."""
    appimage = tmp_path / "kps.AppImage"
    appimage.write_text("x", encoding="utf-8")
    appimage.chmod(0o755)
    monkeypatch.setenv("APPIMAGE", str(appimage))
    with patch("utils.appimage.is_bundled", return_value=True):
        assert trusted_appimage_path() == appimage.resolve()


def test_trusted_appimage_rejects_relative(monkeypatch) -> None:
    """Una ruta relativa no se acepta."""
    monkeypatch.setenv("APPIMAGE", "kps.AppImage")
    with patch("utils.appimage.is_bundled", return_value=True):
        assert trusted_appimage_path() is None


def test_trusted_appimage_missing_file(tmp_path: Path, monkeypatch) -> None:
    """Si el archivo no existe, no hay ruta de confianza."""
    monkeypatch.setenv("APPIMAGE", str(tmp_path / "missing.AppImage"))
    with patch("utils.appimage.is_bundled", return_value=True):
        assert trusted_appimage_path() is None


@pytest.mark.skipif(os.name == "nt", reason="chmod 644 no quita ejecución en Windows")
def test_trusted_appimage_not_executable(tmp_path: Path, monkeypatch) -> None:
    """Un archivo sin bit de ejecución no se acepta."""
    appimage = tmp_path / "kps.AppImage"
    appimage.write_text("x", encoding="utf-8")
    appimage.chmod(0o644)
    monkeypatch.setenv("APPIMAGE", str(appimage))
    with patch("utils.appimage.is_bundled", return_value=True):
        assert trusted_appimage_path() is None


def test_trusted_appimage_without_getuid(tmp_path: Path, monkeypatch) -> None:
    """Sin os.getuid (Windows) se omite el chequeo de dueño."""
    appimage = tmp_path / "kps.AppImage"
    appimage.write_text("x", encoding="utf-8")
    appimage.chmod(0o755)
    monkeypatch.setenv("APPIMAGE", str(appimage))
    monkeypatch.delattr(os, "getuid", raising=False)
    with patch("utils.appimage.is_bundled", return_value=True):
        trusted = trusted_appimage_path()
    if os.name == "nt":
        assert trusted is None or trusted == appimage.resolve()
    else:
        assert trusted == appimage.resolve()


def test_trusted_appimage_empty(monkeypatch) -> None:
    """Sin APPIMAGE no hay ruta."""
    monkeypatch.delenv("APPIMAGE", raising=False)
    with patch("utils.appimage.is_bundled", return_value=True):
        assert trusted_appimage_path() is None


def test_trusted_appimage_broken_symlink(tmp_path: Path, monkeypatch) -> None:
    """Un symlink roto no es de confianza."""
    link = tmp_path / "broken.AppImage"
    link.symlink_to(tmp_path / "missing-target")
    monkeypatch.setenv("APPIMAGE", str(link))
    with patch("utils.appimage.is_bundled", return_value=True):
        assert trusted_appimage_path() is None


@pytest.mark.skipif(os.name == "nt", reason="st_uid no aplica igual en Windows")
def test_trusted_appimage_wrong_owner(tmp_path: Path, monkeypatch) -> None:
    """Un archivo de otro usuario no se acepta."""
    appimage = tmp_path / "kps.AppImage"
    appimage.write_text("x", encoding="utf-8")
    appimage.chmod(0o755)
    monkeypatch.setenv("APPIMAGE", str(appimage))
    real_stat = Path.stat
    target = os.path.abspath(os.fspath(appimage))

    def fake_stat(self, *args, **kwargs):
        result = real_stat(self, *args, **kwargs)
        # No usar Path.resolve(): en 3.10–3.12 vuelve a llamar a stat y recursa.
        if os.path.abspath(os.fspath(self)) == target:
            return type("Stat", (), {"st_uid": os_uid_other(), "st_mode": result.st_mode})()
        return result

    with (
        patch("utils.appimage.is_bundled", return_value=True),
        patch.object(Path, "stat", fake_stat),
    ):
        assert trusted_appimage_path() is None


def os_uid_other() -> int:
    """UID distinto del actual (y de root si el test corre como root)."""
    uid = os.getuid()
    return 1 if uid == 0 else uid + 1
