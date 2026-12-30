"""Tests de constantes y enums."""


# pylint: disable=protected-access,import-outside-toplevel,consider-using-from-import
from __future__ import annotations

import importlib
import sys
from unittest.mock import patch

import utils.const as const_mod
from utils.const import (
    CONFIG_FILENAME,
    DEFAULT_AWAY_TIME,
    DEFAULT_POLL_INTERVAL,
    Display,
    IdleState,
    OsType,
    PULSE_MODES,
    Version,
)


def test_version_format() -> None:
    """Comprueba version format."""
    parts = Version.split(".")
    assert len(parts) == 3


def test_defaults_positive() -> None:
    """Comprueba defaults positive."""
    assert DEFAULT_AWAY_TIME == 30
    assert DEFAULT_POLL_INTERVAL >= 1


def test_config_filename() -> None:
    """Comprueba config filename."""
    assert CONFIG_FILENAME.endswith(".toml")


def test_pulse_modes() -> None:
    """Comprueba pulse modes."""
    assert "mouse" in PULSE_MODES
    assert "keyboard" in PULSE_MODES
    assert "both" in PULSE_MODES
    assert "inhibit" in PULSE_MODES


def test_display_str_and_values() -> None:
    """Comprueba display str and values."""
    assert str(Display.X11) == Display.X11.value
    assert str(Display.WAYLAND) == "GdkWaylandDisplay"
    assert str(Display.WIN32) == Display.WIN32.value
    assert str(Display.QUARTZ) == Display.QUARTZ.value


def test_idle_state_values() -> None:
    """Comprueba idle state values."""
    assert str(IdleState.AWAKE) == "awake"
    assert str(IdleState.AWAY) == "away"
    assert str(IdleState.XA) == "extended away"
    assert str(IdleState.UNKNOWN) == IdleState.UNKNOWN.value


def test_os_type_values() -> None:
    """Comprueba os type values."""
    assert str(OsType.UNIX) == "posix"
    assert str(OsType.WINDOWS) == "nt"


def test_strenum_polyfill_on_python310() -> None:
    """Cubre el polyfill StrEnum cuando version_info < 3.11."""
    with patch.object(sys, "version_info", (3, 10, 12, "final", 0)):
        importlib.reload(const_mod)
        assert issubclass(const_mod.StrEnum, str)

        class _Sample(const_mod.StrEnum):
            """Clase auxiliar _Sample para pruebas."""
            FOO = "bar"

        assert _Sample.FOO == "bar"
    importlib.reload(const_mod)
