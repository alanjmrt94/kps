#!/usr/bin/env python3
"""Metadatos explícitos para pybuild.

Ubuntu 22.04 trae setuptools < 61, que no aplica PEP 621 desde pyproject.toml.
Sin estos argumentos el .deb jammy queda como UNKNOWN-0.0.0 y no instala `kps`.
"""

from pathlib import Path

from setuptools import find_packages, setup

ROOT = Path(__file__).resolve().parent


def read_version() -> str:
    """Lee la versión de pyproject.toml (fuente única con el resto del proyecto)."""
    for line in (ROOT / "pyproject.toml").read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("version = "):
            return stripped.split("=", 1)[1].strip().strip('"')
    raise RuntimeError("No se encontró version en pyproject.toml")


setup(
    name="kps-idle",
    version=read_version(),
    description=(
        "Keep the session alive when you are away: mouse, keyboard, or OS sleep inhibit"
    ),
    python_requires=">=3.10",
    py_modules=["kps"],
    packages=find_packages(include=["utils", "utils.*"]),
    entry_points={"console_scripts": ["kps = kps:main"]},
)
