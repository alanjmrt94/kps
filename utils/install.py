"""Instalación de dependencias de kps por plataforma."""

from __future__ import annotations

import importlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

from utils.const import OsType, VENV_DIR_NAME
from utils.i18n import t

# Verificación de imports tras instalar (por plataforma)
_VERIFY_LINUX = """
from utils.dbus_idle import DBusIdleError, get_session_idle_ms
from utils.uinput_device import UInputDevice, REL_X
"""

_VERIFY_WINDOWS = """
import pyautogui
"""

_VERIFY_MACOS = """
import pyautogui
from Quartz import CGEventSourceSecondsSinceLastEventType
"""

_UINPUT_DEVICE_TEST = """
from utils.uinput_device import REL_X, UInputDevice
with UInputDevice((REL_X,)) as device:
    device.emit(REL_X, 1)
"""

_BUNDLED_IMPORT_MODULES = {
    "linux": ("utils.dbus_idle", "utils.uinput_device"),
    "windows": ("pyautogui",),
    "macos": ("pyautogui", "Quartz"),
}


def is_bundled() -> bool:
    """True si kps corre como binario empaquetado (PyInstaller / AppImage)."""
    return bool(getattr(sys, "frozen", False))


def project_root() -> Path:
    """Ruta raíz del proyecto kps (o del bundle empaquetado)."""
    if is_bundled():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def scripts_dir() -> Path:
    """Directorio scripts/ del proyecto."""
    return project_root() / "scripts"


def venv_dir() -> Path:
    """Ruta del entorno virtual .venv."""
    return project_root() / VENV_DIR_NAME


def venv_python() -> Path:
    """Ejecutable python dentro del venv (o el binario empaquetado)."""
    if is_bundled():
        return Path(sys.executable).resolve()
    root = venv_dir()
    if sys.platform == "win32":
        return root / "Scripts" / "python.exe"
    return root / "bin" / "python3"


def venv_pip() -> Path:
    """Ejecutable pip dentro del venv según la plataforma."""
    root = venv_dir()
    if sys.platform == "win32":
        return root / "Scripts" / "pip.exe"
    return root / "bin" / "pip"


def detect_os() -> str:
    """Devuelve linux, windows o macos según el sistema actual."""
    if os.name == OsType.WINDOWS:
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    return "linux"


def requirements_file() -> Path:
    """Archivo requirements pip correspondiente a la plataforma."""
    name = {
        "linux": "requirements.txt",
        "windows": "requirements-windows.txt",
        "macos": "requirements-macos.txt",
    }[detect_os()]
    return scripts_dir() / name


def platform_install_script() -> Path:
    """Script de instalación del sistema operativo actual."""
    name = {
        "linux": "install.sh",
        "windows": "install.bat",
        "macos": "install-macos.sh",
    }[detect_os()]
    return scripts_dir() / name


def _run(cmd: list[str], *, cwd: Path | None = None) -> None:
    """Ejecuta un subprocess y propaga errores."""
    subprocess.run(cmd, cwd=cwd or project_root(), check=True)


def run_platform_install() -> None:
    """Ejecuta el script de instalación del sistema operativo actual."""
    script = platform_install_script()
    if not script.is_file():
        raise FileNotFoundError(t("install.script_missing", script=script))

    print(t("install.run", name=script.name))
    if detect_os() == "windows":
        comspec = os.environ.get("COMSPEC") or "cmd.exe"
        _run([comspec, "/c", str(script)])
    else:
        _run(["bash", str(script)])


def venv_has_system_site_packages() -> bool:
    """Comprueba si .venv fue creado con --system-site-packages (legacy)."""
    cfg = venv_dir() / "pyvenv.cfg"
    if not cfg.is_file():
        return False
    return "include-system-site-packages = true" in cfg.read_text(encoding="utf-8")


def ensure_venv() -> Path:
    """Crea .venv una sola vez si no existe."""
    path = venv_dir()
    if path.is_dir():
        if detect_os() == "linux" and venv_has_system_site_packages():
            print(t("install.recreate"))
            shutil.rmtree(path)
        else:
            print(t("install.venv_exists", path=path))
            return path

    print(t("install.venv_create", path=path))
    _run([sys.executable, "-m", "venv", str(path)])
    return path


def install_pip_deps() -> None:
    """Instala dependencias pip en .venv (fallback o uso directo desde Python)."""
    req = requirements_file()
    if not req.is_file():
        raise FileNotFoundError(t("install.req_missing", req=req))

    ensure_venv()
    pip = venv_pip()
    if not pip.is_file():
        raise FileNotFoundError(t("install.pip_missing", pip=pip))

    print(t("install.deps", name=req.name))
    _run([str(pip), "install", "--upgrade", "pip", "wheel", "setuptools"])
    _run([str(pip), "install", "-r", str(req)])


def _import_check_inprocess() -> bool:
    """Verifica imports en el proceso actual (PyInstaller no soporta ``-c``)."""
    try:
        for module_name in _BUNDLED_IMPORT_MODULES[detect_os()]:
            importlib.import_module(module_name)
        return True
    except ImportError:
        return False


def _uinput_check_inprocess() -> bool:
    """Prueba uinput en el proceso actual (binario empaquetado)."""
    try:
        uinput = importlib.import_module("utils.uinput_device")
        rel_x = uinput.REL_X
        with uinput.UInputDevice((rel_x,)) as device:
            device.emit(rel_x, 1)
        return True
    except (ImportError, OSError, PermissionError):
        return False


def _import_check_result() -> subprocess.CompletedProcess[str]:
    """Ejecuta la verificación de imports en el venv."""
    py = venv_python()
    code = {
        "linux": _VERIFY_LINUX,
        "windows": _VERIFY_WINDOWS,
        "macos": _VERIFY_MACOS,
    }[detect_os()]
    return subprocess.run(
        [str(py), "-c", code.strip()],
        capture_output=True,
        text=True,
        check=False,
    )


def _run_import_check() -> bool:
    """Comprueba imports en el venv o binario empaquetado sin imprimir mensajes."""
    if is_bundled():
        return _import_check_inprocess()
    py = venv_python()
    if not py.is_file():
        return False
    return _import_check_result().returncode == 0


def verify_imports() -> bool:
    """Comprueba que los imports principales funcionan en el venv."""
    if is_bundled():
        print(t("install.check"))
        if _import_check_inprocess():
            print(t("install.ok"))
            return True
        print(t("install.fail"))
        return False

    py = venv_python()
    if not py.is_file():
        print(t("install.no_venv"))
        return False

    print(t("install.check"))
    result = _import_check_result()
    if result.returncode != 0:
        print(t("install.fail"))
        if result.stderr:
            print(result.stderr.strip())
        return False

    print(t("install.ok"))
    return True


def test_package() -> bool:
    """Comprueba que el entorno está listo para ejecutar kps."""
    return _run_import_check()


def is_in_uinput_group() -> bool:
    """Indica si el usuario actual pertenece al grupo uinput."""
    try:
        import grp  # pylint: disable=import-outside-toplevel
    except ModuleNotFoundError:
        return False
    try:
        uinput_gid = grp.getgrnam("uinput").gr_gid
    except KeyError:
        return False
    return uinput_gid in os.getgroups()


def describe_uinput_issue() -> str:
    """Mensaje de ayuda según el estado de /dev/uinput y el grupo uinput."""
    uinput_dev = Path("/dev/uinput")
    if not uinput_dev.exists():
        return t("uinput.missing")
    if can_access_uinput():
        return ""
    if is_in_uinput_group():
        return t("uinput.relogin")
    return t("uinput.no_access")


def verify_uinput_device(*, quiet: bool = False) -> bool:
    """Prueba abrir uinput y emitir un evento mínimo (sin sudo)."""
    if detect_os() != "linux":
        return True

    if is_bundled():
        if not quiet:
            print(t("install.uinput_try"))
        if _uinput_check_inprocess():
            if not quiet:
                print(t("install.uinput_ok"))
            return True
        print(t("install.uinput_fail"))
        hint = describe_uinput_issue()
        if hint:
            print(f"[kps] {hint}")
        return False

    py = venv_python()
    if not py.is_file():
        return False

    if not quiet:
        print(t("install.uinput_try"))
    result = subprocess.run(
        [str(py), "-c", _UINPUT_DEVICE_TEST.strip()],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0:
        if not quiet:
            print(t("install.uinput_ok"))
        return True

    print(t("install.uinput_fail"))
    if result.stderr:
        print(result.stderr.strip())
    hint = describe_uinput_issue()
    if hint:
        print(f"[kps] {hint}")
    return False


def can_access_uinput() -> bool:
    """Comprueba acceso de lectura/escritura a /dev/uinput en Linux."""
    if detect_os() != "linux":
        return True
    uinput_dev = Path("/dev/uinput")
    if not uinput_dev.exists():
        return False
    return os.access(uinput_dev, os.R_OK | os.W_OK)


def verify_runtime() -> None:
    """Comprueba venv o bundle, imports (silencioso) y uinput antes de ejecutar kps."""
    if is_bundled():
        verify_bundled_runtime()
        return
    if not venv_dir().is_dir():
        raise RuntimeError(t("install.no_venv_runtime"))
    if not _run_import_check():
        raise RuntimeError(t("install.imports_venv"))
    if detect_os() == "linux":
        issue = describe_uinput_issue()
        if issue:
            raise RuntimeError(issue)
        if not verify_uinput_device(quiet=True):
            raise RuntimeError(t("install.uinput_perm"))
    print(t("install.ready"))


def verify_setup() -> None:
    """Alias de verify_runtime (compatibilidad)."""
    verify_runtime()


def ensure_venv_runtime() -> None:
    """Re-ejecuta kps con el Python del venv si aún no lo usa."""
    if is_bundled():
        return
    vpy = venv_python()
    if not vpy.is_file():
        return
    if Path(sys.executable).resolve() == vpy.resolve():
        return
    print(t("install.switch", path=vpy))
    os.execv(str(vpy), [str(vpy), *sys.argv])


def verify_bundled_runtime() -> None:
    """Comprueba imports y uinput cuando kps corre empaquetado (AppImage/.exe)."""
    if not _run_import_check():
        raise RuntimeError(t("install.imports_bundled"))
    if detect_os() == "linux":
        issue = describe_uinput_issue()
        if issue:
            raise RuntimeError(issue)
        if not verify_uinput_device(quiet=True):
            raise RuntimeError(t("install.uinput_perm_bundled"))
    print(t("install.ready_bundled"))


def setup_environment() -> None:
    """Instala dependencias si faltan, verifica el entorno y activa el venv."""
    if is_bundled():
        verify_bundled_runtime()
        return
    ensure_venv_runtime()
    if not venv_dir().is_dir() or not _run_import_check():
        autoinstall()
    verify_runtime()


def autoinstall() -> None:
    """
    No lanza sudo ni el script de instalación en el primer arranque.
    Pide ejecutar el instalador a mano y sale.
    """
    script = platform_install_script()
    raise RuntimeError(t("install.missing_deps", script=script))


Autoinstall = autoinstall  # compatibilidad con imports antiguos
