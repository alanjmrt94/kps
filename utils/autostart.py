"""Autostart: XDG + systemd (Linux), LaunchAgent (macOS), Startup (Windows)."""

from __future__ import annotations

import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from utils.appimage import trusted_appimage_path
from utils.i18n import t
from utils.install import is_bundled, project_root
from utils.safe_io import write_text_nofollow

DESKTOP_NAME = "kps.desktop"
SYSTEMD_UNIT = "kps.service"
LAUNCH_AGENT = "io.github.alanjmrt94.kps.plist"
WINDOWS_STARTUP_BAT = "kps-autostart.bat"
SYSTEM_KPS_BIN = Path("/usr/bin/kps")


def system_kps_binary() -> Path | None:
    """Binario de sistema (paquete apt kps-idle) si está instalado."""
    if sys.platform != "linux":
        return None
    if SYSTEM_KPS_BIN.is_file() and os.access(SYSTEM_KPS_BIN, os.X_OK):
        return SYSTEM_KPS_BIN
    which = shutil.which("kps")
    if not which:
        return None
    path = Path(which).resolve()
    # Evitar el wrapper del venv de desarrollo
    if ".venv" in path.parts:
        return None
    if path.is_file() and os.access(path, os.X_OK):
        return path
    return None


def launch_command() -> list[str]:
    """Comando para relanzar kps (AppImage, bundle, apt o fuentes)."""
    appimage = trusted_appimage_path()
    extra = ["--tray", "--foreground"]
    if appimage is not None:
        return [str(appimage), *extra]
    if is_bundled():
        return [str(Path(sys.executable).resolve()), *extra]
    system_bin = system_kps_binary()
    if system_bin is not None:
        return [str(system_bin), *extra]
    python = sys.executable
    script = str(project_root() / "kps.py")
    return [python, script, *extra]


_DESKTOP_RESERVED = set(" \t\n\"'\\><~|&;$*?#()`")
_SYSTEMD_SPECIAL = set(" \t\n\"'\\$%")


def quoted_exec(cmd: list[str]) -> str:
    """Línea de comando POSIX para mostrar en status."""
    return " ".join(shlex.quote(part) for part in cmd)


def desktop_quote(part: str) -> str:
    """Cita un argumento según la especificación Desktop Entry."""
    if part and not any(char in _DESKTOP_RESERVED for char in part):
        return part
    escaped = (
        part.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("`", "\\`")
        .replace("$", "\\$")
    )
    return f'"{escaped}"'


def desktop_exec(cmd: list[str]) -> str:
    """Línea Exec= de un archivo .desktop."""
    return " ".join(desktop_quote(part) for part in cmd)


def systemd_quote(part: str) -> str:
    """Cita un argumento para ExecStart= de systemd."""
    escaped = part.replace("%", "%%")
    if escaped and not any(char in _SYSTEMD_SPECIAL for char in escaped):
        return escaped
    inner = escaped.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{inner}"'


def systemd_exec(cmd: list[str]) -> str:
    """Línea ExecStart= de una unidad systemd."""
    return " ".join(systemd_quote(part) for part in cmd)


def windows_quote(part: str) -> str:
    """Cita un argumento para cmd.exe / un .bat de Inicio."""
    if part and not any(char in ' \t"&<>|^()' for char in part):
        return part.replace("%", "%%")
    escaped = part.replace("%", "%%").replace('"', '""')
    return f'"{escaped}"'


def windows_exec(cmd: list[str]) -> str:
    """Línea de comando para el .bat de Inicio de Windows."""
    return " ".join(windows_quote(part) for part in cmd)


def xdg_autostart_path() -> Path:
    """~/.config/autostart/kps.desktop."""
    base = os.environ.get("XDG_CONFIG_HOME")
    config = Path(base) if base else Path.home() / ".config"
    return config / "autostart" / DESKTOP_NAME


def systemd_user_path() -> Path:
    """~/.config/systemd/user/kps.service."""
    base = os.environ.get("XDG_CONFIG_HOME")
    config = Path(base) if base else Path.home() / ".config"
    return config / "systemd" / "user" / SYSTEMD_UNIT


def macos_launch_agent_path() -> Path:
    """~/Library/LaunchAgents/...plist."""
    return Path.home() / "Library" / "LaunchAgents" / LAUNCH_AGENT


def windows_startup_path() -> Path:
    """Carpeta Inicio de Windows."""
    appdata = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
    return (
        Path(appdata)
        / "Microsoft"
        / "Windows"
        / "Start Menu"
        / "Programs"
        / "Startup"
        / WINDOWS_STARTUP_BAT
    )


def desktop_entry(cmd: list[str]) -> str:
    """Contenido .desktop para autostart gráfico."""
    exec_line = desktop_exec(cmd)
    return (
        "[Desktop Entry]\n"
        "Type=Application\n"
        "Name=kps\n"
        "Comment=Prevent inactivity when you are away\n"
        "Comment[es]=Evita inactividad cuando estás ausente\n"
        f"Exec={exec_line}\n"
        "Terminal=false\n"
        "Categories=Utility;\n"
        "X-GNOME-Autostart-enabled=true\n"
    )


def systemd_unit(cmd: list[str]) -> str:
    """Unidad systemd --user para el AppImage o kps.py."""
    exec_line = systemd_exec(cmd)
    return (
        "[Unit]\n"
        "Description=kps — prevent inactivity\n"
        "After=graphical-session.target\n"
        "PartOf=graphical-session.target\n"
        "\n"
        "[Service]\n"
        "Type=simple\n"
        f"ExecStart={exec_line}\n"
        "Restart=on-failure\n"
        "RestartSec=5\n"
        "\n"
        "[Install]\n"
        "WantedBy=graphical-session.target\n"
    )


def macos_plist(cmd: list[str]) -> str:
    """LaunchAgent macOS."""
    args = "".join(f"        <string>{_xml_escape(part)}</string>\n" for part in cmd)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
        '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
        '<plist version="1.0">\n'
        "<dict>\n"
        "    <key>Label</key>\n"
        f"    <string>{LAUNCH_AGENT.replace('.plist', '')}</string>\n"
        "    <key>ProgramArguments</key>\n"
        "    <array>\n"
        f"{args}"
        "    </array>\n"
        "    <key>RunAtLoad</key>\n"
        "    <true/>\n"
        "    <key>KeepAlive</key>\n"
        "    <false/>\n"
        "</dict>\n"
        "</plist>\n"
    )


def _xml_escape(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def windows_bat(cmd: list[str]) -> str:
    """Script de Inicio en Windows."""
    return f"@echo off\nstart \"\" {windows_exec(cmd)}\n"


def _write(path: Path, content: str) -> None:
    write_text_nofollow(path, content, mode=0o644)


def _remove(path: Path) -> bool:
    if path.is_file():
        path.unlink()
        return True
    return False


def _systemctl_user(*args: str) -> bool:
    try:
        subprocess.run(
            ["systemctl", "--user", *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=15,
        )
        return True
    except (OSError, subprocess.TimeoutExpired):
        return False


def enable_linux() -> list[str]:
    """Instala autostart XDG y unidad systemd de usuario."""
    cmd = launch_command()
    notes: list[str] = []
    desktop = xdg_autostart_path()
    _write(desktop, desktop_entry(cmd))
    notes.append(t("autostart.xdg", path=desktop))
    unit = systemd_user_path()
    _write(unit, systemd_unit(cmd))
    notes.append(t("autostart.systemd", path=unit))
    if _systemctl_user("daemon-reload") and _systemctl_user("enable", "--now", SYSTEMD_UNIT):
        notes.append(t("autostart.systemd_ok"))
    else:
        notes.append(t("autostart.systemd_fallback"))
    return notes


def disable_linux() -> list[str]:
    """Quita autostart Linux."""
    notes: list[str] = []
    _systemctl_user("disable", "--now", SYSTEMD_UNIT)
    if _remove(systemd_user_path()):
        notes.append(t("autostart.removed", path=systemd_user_path()))
    if _remove(xdg_autostart_path()):
        notes.append(t("autostart.removed", path=xdg_autostart_path()))
    if not notes:
        notes.append(t("autostart.none_linux"))
    return notes


def enable_macos() -> list[str]:
    """Instala LaunchAgent."""
    path = macos_launch_agent_path()
    _write(path, macos_plist(launch_command()))
    try:
        subprocess.run(
            ["launchctl", "load", str(path)],
            check=False,
            capture_output=True,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        pass
    return [t("autostart.launchagent", path=path)]


def disable_macos() -> list[str]:
    """Quita LaunchAgent."""
    path = macos_launch_agent_path()
    try:
        subprocess.run(
            ["launchctl", "unload", str(path)],
            check=False,
            capture_output=True,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        pass
    if _remove(path):
        return [t("autostart.removed", path=path)]
    return [t("autostart.none_macos")]


def enable_windows() -> list[str]:
    """Instala script en la carpeta Inicio."""
    path = windows_startup_path()
    _write(path, windows_bat(launch_command()))
    return [t("autostart.startup", path=path)]


def disable_windows() -> list[str]:
    """Quita el script de Inicio."""
    path = windows_startup_path()
    if _remove(path):
        return [t("autostart.removed", path=path)]
    return [t("autostart.none_windows")]


def status_paths() -> list[tuple[str, Path, bool]]:
    """Rutas relevantes según la plataforma."""
    if sys.platform == "darwin":
        path = macos_launch_agent_path()
        return [("LaunchAgent", path, path.is_file())]
    if sys.platform == "win32":
        path = windows_startup_path()
        return [("Inicio", path, path.is_file())]
    return [
        ("XDG", xdg_autostart_path(), xdg_autostart_path().is_file()),
        ("systemd", systemd_user_path(), systemd_user_path().is_file()),
    ]


def run_autostart(action: str) -> int:
    """enable / disable / status. Código 0 si ok."""
    action = (action or "status").strip().lower()
    if action not in ("enable", "disable", "status"):
        sys.stderr.write(t("autostart.usage") + "\n")
        return 2

    if action == "status":
        print(t("autostart.command", cmd=quoted_exec(launch_command())))
        for label, path, exists in status_paths():
            mark = t("autostart.yes") if exists else t("autostart.no")
            print(f"{label}: {mark} ({path})")
        return 0

    if sys.platform == "darwin":
        notes = enable_macos() if action == "enable" else disable_macos()
    elif sys.platform == "win32":
        notes = enable_windows() if action == "enable" else disable_windows()
    else:
        notes = enable_linux() if action == "enable" else disable_linux()

    verb = t("autostart.enabled") if action == "enable" else t("autostart.disabled")
    print(verb)
    for note in notes:
        print(f"  {note}")
    return 0
