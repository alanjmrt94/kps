"""Tests de autostart."""


# pylint: disable=protected-access,import-outside-toplevel,consider-using-from-import
from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch
import sys

import pytest

from utils.autostart import (
    desktop_entry,
    disable_linux,
    enable_linux,
    launch_command,
    quoted_exec,
    run_autostart,
    systemd_unit,
)


def test_quoted_exec_spaces() -> None:
    """Comprueba quoted exec spaces."""
    line = quoted_exec(["/home/user/My App/kps.AppImage", "--tray"])
    assert "--tray" in line
    assert "My App" in line or "My\\ App" in line or "'/home/user/My App/kps.AppImage'" in line


def test_desktop_and_systemd_quoting() -> None:
    """Comprueba quoting de .desktop y systemd (no POSIX)."""
    from utils.autostart import desktop_exec, systemd_exec, windows_exec

    cmd = ["/home/user/My App/kps.AppImage", "--tray"]
    desktop = desktop_exec(cmd)
    unit = systemd_exec(cmd)
    bat = windows_exec(cmd)
    assert desktop.startswith('"/home/user/My App/kps.AppImage"')
    assert "'" not in desktop
    assert unit.startswith('"/home/user/My App/kps.AppImage"')
    assert bat.startswith('"/home/user/My App/kps.AppImage"')
    assert systemd_exec(["/opt/kps%dir/kps"]) == '"/opt/kps%%dir/kps"'
    assert desktop_exec(["/usr/bin/kps"]) == "/usr/bin/kps"
    assert windows_exec(["C:\\kps\\kps.exe"]) == "C:\\kps\\kps.exe"
    assert "%%" in windows_exec(["C:\\kps%1\\kps.exe"])
    assert desktop_exec(['/tmp/kps"x']) == '"/tmp/kps\\"x"'


def test_desktop_and_unit_contain_exec() -> None:
    """Comprueba desktop and unit contain exec."""
    cmd = ["/opt/kps.AppImage", "--tray", "--foreground"]
    desktop = desktop_entry(cmd)
    unit = systemd_unit(cmd)
    assert "Exec=" in desktop
    assert "ExecStart=" in unit
    assert "kps.AppImage" in desktop
    assert "graphical-session.target" in unit


@pytest.mark.skipif(sys.platform != "linux", reason="AppImage solo aplica en Linux")
def test_launch_command_prefers_appimage(tmp_path: Path, monkeypatch) -> None:
    """Comprueba launch command prefers appimage."""
    appimage = tmp_path / "kps-x86_64.AppImage"
    appimage.write_text("#!/bin/sh\n", encoding="utf-8")
    appimage.chmod(0o755)
    monkeypatch.setenv("APPIMAGE", str(appimage))
    with patch("utils.appimage.is_bundled", return_value=True):
        cmd = launch_command()
    assert cmd[0] == str(appimage.resolve())
    assert "--tray" in cmd


def test_launch_command_ignores_untrusted_appimage(tmp_path: Path, monkeypatch) -> None:
    """APPIMAGE del entorno no se persiste si el proceso no está empaquetado."""
    appimage = tmp_path / "evil.AppImage"
    appimage.write_text("#!/bin/sh\n", encoding="utf-8")
    appimage.chmod(0o755)
    monkeypatch.setenv("APPIMAGE", str(appimage))
    with (
        patch("utils.appimage.is_bundled", return_value=False),
        patch("utils.autostart.is_bundled", return_value=False),
        patch("utils.autostart.system_kps_binary", return_value=None),
    ):
        cmd = launch_command()
    assert cmd[0] != str(appimage)
    assert cmd[0] != str(appimage.resolve())


def test_enable_disable_linux(tmp_path: Path, monkeypatch) -> None:
    """Comprueba enable disable linux."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    with patch("utils.autostart._systemctl_user", return_value=False):
        notes = enable_linux()
    desktop = tmp_path / "autostart" / "kps.desktop"
    unit = tmp_path / "systemd" / "user" / "kps.service"
    assert desktop.is_file()
    assert unit.is_file()
    assert notes
    with patch("utils.autostart._systemctl_user", return_value=True):
        disable_linux()
    assert not desktop.exists()
    assert not unit.exists()


def test_run_autostart_status(capsys) -> None:
    """Comprueba run autostart status."""
    code = run_autostart("status")
    assert code == 0
    out = capsys.readouterr().out
    assert "Comando:" in out


def test_enable_macos_and_windows(tmp_path: Path) -> None:
    """Comprueba enable macos and windows."""
    from utils import autostart as auto

    plist = tmp_path / "kps.plist"
    bat = tmp_path / "kps.bat"
    with (
        patch.object(auto, "macos_launch_agent_path", return_value=plist),
        patch.object(auto, "windows_startup_path", return_value=bat),
        patch.object(auto.subprocess, "run"),
    ):
        assert auto.enable_macos()
        assert plist.is_file()
        assert auto.disable_macos()
        assert auto.enable_windows()
        assert bat.is_file()
        assert auto.disable_windows()


def test_run_autostart_enable_linux(tmp_path: Path, monkeypatch, capsys) -> None:
    """Comprueba run autostart enable linux."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    with (
        patch.object(sys, "platform", "linux"),
        patch("utils.autostart._systemctl_user", return_value=True),
    ):
        assert run_autostart("enable") == 0
        assert run_autostart("disable") == 0
    assert "Autostart" in capsys.readouterr().out


def test_run_autostart_enable_macos_windows(tmp_path: Path, capsys) -> None:
    """Comprueba run autostart enable macos windows."""
    from utils import autostart as auto

    plist = tmp_path / "a.plist"
    bat = tmp_path / "a.bat"
    with (
        patch.object(sys, "platform", "darwin"),
        patch.object(auto, "macos_launch_agent_path", return_value=plist),
        patch.object(auto.subprocess, "run"),
    ):
        assert auto.run_autostart("enable") == 0
        assert auto.run_autostart("disable") == 0
    with (
        patch.object(sys, "platform", "win32"),
        patch.object(auto, "windows_startup_path", return_value=bat),
    ):
        assert auto.run_autostart("enable") == 0
        assert auto.run_autostart("disable") == 0
    capsys.readouterr()


def test_status_paths_other_platforms(tmp_path: Path) -> None:
    """Comprueba status paths other platforms."""
    from utils import autostart as auto

    with (
        patch.object(sys, "platform", "darwin"),
        patch.object(auto, "macos_launch_agent_path", return_value=tmp_path / "x.plist"),
    ):
        rows = auto.status_paths()
        assert rows[0][0] == "LaunchAgent"
    with (
        patch.object(sys, "platform", "win32"),
        patch.object(auto, "windows_startup_path", return_value=tmp_path / "x.bat"),
    ):
        rows = auto.status_paths()
        assert rows[0][0] == "Inicio"


def test_launch_command_bundled() -> None:
    """Comprueba launch command bundled."""
    with (
        patch("utils.autostart.os.environ.get", return_value=None),
        patch("utils.autostart.is_bundled", return_value=True),
    ):
        cmd = launch_command()
    assert cmd[0]
    assert "--tray" in cmd


def test_launch_command_prefers_system_binary(tmp_path: Path) -> None:
    """Comprueba que autostart usa /usr/bin/kps del paquete apt."""
    fake_bin = tmp_path / "kps"
    fake_bin.write_text("#!/bin/sh\n", encoding="utf-8")
    fake_bin.chmod(0o755)
    with (
        patch("utils.autostart.os.environ.get", return_value=None),
        patch("utils.autostart.is_bundled", return_value=False),
        patch("utils.autostart.system_kps_binary", return_value=fake_bin),
    ):
        cmd = launch_command()
    assert cmd[0] == str(fake_bin)
    assert "--tray" in cmd
    assert "--foreground" in cmd


def test_systemctl_and_remove(tmp_path: Path) -> None:
    """Comprueba systemctl and remove."""
    from utils.autostart import _remove, _systemctl_user

    assert _remove(tmp_path / "missing") is False
    with patch("utils.autostart.subprocess.run", side_effect=OSError("no")):
        assert _systemctl_user("status") is False
    with patch("utils.autostart.subprocess.run", return_value=MagicMock()):
        assert _systemctl_user("status") is True


def test_disable_linux_empty(tmp_path: Path, monkeypatch) -> None:
    """Comprueba disable linux empty."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    with patch("utils.autostart._systemctl_user", return_value=True):
        notes = disable_linux()
    assert "no había" in notes[0]


def test_macos_plist_escapes() -> None:
    """Comprueba macos plist escapes."""
    from utils.autostart import macos_plist

    text = macos_plist(["/bin/kps", "a&b<c>"])
    assert "&amp;" in text
    assert "&lt;" in text


def test_windows_paths_without_appdata(monkeypatch) -> None:
    """Comprueba windows paths without appdata."""
    from utils.autostart import windows_startup_path

    monkeypatch.delenv("APPDATA", raising=False)
    path = windows_startup_path()
    assert "Startup" in str(path)


def test_enable_macos_launchctl_oserror(tmp_path: Path) -> None:
    """Comprueba enable macos launchctl oserror."""
    from utils import autostart as auto

    path = tmp_path / "kps.plist"
    with (
        patch.object(auto, "macos_launch_agent_path", return_value=path),
        patch.object(auto.subprocess, "run", side_effect=OSError("x")),
    ):
        auto.enable_macos()
        auto.disable_macos()
    assert not path.exists()


def test_disable_windows_missing(tmp_path: Path) -> None:
    """Comprueba disable windows missing."""
    from utils import autostart as auto

    with patch.object(auto, "windows_startup_path", return_value=tmp_path / "no.bat"):
        assert "no había" in auto.disable_windows()[0]


def test_system_kps_binary_branches(tmp_path: Path) -> None:
    """Cubre which, venv y binario no ejecutable."""
    from utils.autostart import system_kps_binary

    with patch("utils.autostart.sys.platform", "win32"):
        assert system_kps_binary() is None
    if sys.platform != "linux":
        return
    fake_sys = tmp_path / "usr-kps"
    fake_sys.write_text("#!/bin/sh\n", encoding="utf-8")
    fake_sys.chmod(0o755)
    with patch("utils.autostart.SYSTEM_KPS_BIN", fake_sys):
        assert system_kps_binary() == fake_sys
    which_kps = tmp_path / "bin" / "kps"
    which_kps.parent.mkdir()
    which_kps.write_text("#!/bin/sh\n", encoding="utf-8")
    which_kps.chmod(0o755)
    with (
        patch("utils.autostart.SYSTEM_KPS_BIN") as sysbin,
        patch("utils.autostart.shutil.which", return_value=str(which_kps)),
    ):
        sysbin.is_file.return_value = False
        found = system_kps_binary()
    assert found == which_kps.resolve()
    with (
        patch("utils.autostart.SYSTEM_KPS_BIN") as sysbin,
        patch("utils.autostart.shutil.which", return_value=None),
    ):
        sysbin.is_file.return_value = False
        assert system_kps_binary() is None
    venv_kps = tmp_path / ".venv" / "bin" / "kps"
    venv_kps.parent.mkdir(parents=True)
    venv_kps.write_text("#!/bin/sh\n", encoding="utf-8")
    venv_kps.chmod(0o755)
    with (
        patch("utils.autostart.SYSTEM_KPS_BIN") as sysbin,
        patch("utils.autostart.shutil.which", return_value=str(venv_kps)),
    ):
        sysbin.is_file.return_value = False
        assert system_kps_binary() is None
    plain = tmp_path / "kps-not-exec"
    plain.write_text("x", encoding="utf-8")
    plain.chmod(0o644)
    with (
        patch("utils.autostart.SYSTEM_KPS_BIN") as sysbin,
        patch("utils.autostart.shutil.which", return_value=str(plain)),
    ):
        sysbin.is_file.return_value = False
        assert system_kps_binary() is None


def test_macos_launch_agent_path() -> None:
    """Comprueba la ruta del LaunchAgent."""
    from utils.autostart import macos_launch_agent_path

    assert macos_launch_agent_path().name.endswith(".plist")


def test_run_autostart_bad_action(capsys) -> None:
    """Acción desconocida → código 2."""
    assert run_autostart("nope") == 2
    assert capsys.readouterr().err


def test_disable_macos_missing(tmp_path: Path) -> None:
    """Disable macOS sin archivo previo."""
    from utils import autostart as auto

    path = tmp_path / "missing.plist"
    with (
        patch.object(auto, "macos_launch_agent_path", return_value=path),
        patch.object(auto.subprocess, "run"),
    ):
        notes = auto.disable_macos()
    assert "no había" in notes[0]
