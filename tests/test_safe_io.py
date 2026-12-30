"""Tests de escritura sin seguir symlinks."""


# pylint: disable=protected-access,import-outside-toplevel,consider-using-from-import
from __future__ import annotations

import os
from pathlib import Path

import pytest

from utils.safe_io import open_append_nofollow, read_text_nofollow, write_text_nofollow


def test_write_text_nofollow_roundtrip(tmp_path: Path) -> None:
    """Escribe y relee un archivo normal."""
    path = tmp_path / "out.txt"
    write_text_nofollow(path, "hola\n")
    assert path.read_text(encoding="utf-8") == "hola\n"
    assert read_text_nofollow(path) == "hola\n"


@pytest.mark.skipif(os.name == "nt", reason="O_NOFOLLOW no aplica en Windows")
def test_read_text_nofollow_rejects_symlink(tmp_path: Path) -> None:
    """Un symlink no redirige la lectura."""
    target = tmp_path / "secret.txt"
    target.write_text("keep", encoding="utf-8")
    link = tmp_path / "link.txt"
    link.symlink_to(target)
    with pytest.raises(OSError):
        read_text_nofollow(link)


@pytest.mark.skipif(os.name == "nt", reason="O_NOFOLLOW no aplica en Windows")
def test_write_text_nofollow_rejects_symlink(tmp_path: Path) -> None:
    """Un symlink no redirige la escritura."""
    target = tmp_path / "secret.txt"
    target.write_text("keep", encoding="utf-8")
    link = tmp_path / "link.txt"
    link.symlink_to(target)
    with pytest.raises(OSError):
        write_text_nofollow(link, "pwned")
    assert target.read_text(encoding="utf-8") == "keep"


def test_open_append_nofollow(tmp_path: Path) -> None:
    """Append crea el archivo y agrega líneas."""
    path = tmp_path / "log.txt"
    with open_append_nofollow(path) as handle:
        handle.write("a\n")
    with open_append_nofollow(path) as handle:
        handle.write("b\n")
    assert path.read_text(encoding="utf-8") == "a\nb\n"
