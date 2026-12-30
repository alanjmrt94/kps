"""Idioma de la interfaz: auto (sistema), español o inglés."""

from __future__ import annotations

import ctypes
import os
import sys
from pathlib import Path

UI_LANG_AUTO = "auto"
_PREF = UI_LANG_AUTO


def _locale_to_ui(raw: str) -> str:
    """Mapea un locale a es|en. Vacío si no es usable."""
    text = (raw or "").strip()
    if not text or text in {"C", "POSIX"}:
        return ""
    first = text.split(":", 1)[0].split(";", 1)[0]
    first = first.split(".", 1)[0].split("_", 1)[0].split("@", 1)[0].lower()
    if first in {"es", "spa", "spanish"}:
        return "es"
    if first in {"en", "eng", "english"}:
        return "en"
    return ""


def detect_os_language() -> str:
    """Detecta es|en según el locale del SO. Fallback: inglés."""
    for key in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
        code = _locale_to_ui(os.environ.get(key, ""))
        if code:
            return code
    if sys.platform == "win32":
        try:
            get_ui_lang = ctypes.windll.kernel32.GetUserDefaultUILanguage
            lang_id = get_ui_lang()  # type: ignore[attr-defined]
            primary = lang_id & 0x3FF
            if primary == 0x0A:
                return "es"
            if primary == 0x09:
                return "en"
        except (AttributeError, OSError, ValueError):
            pass
    locale_file = Path("/etc/default/locale")
    if locale_file.is_file():
        try:
            for line in locale_file.read_text(encoding="utf-8").splitlines():
                if line.startswith("LANG="):
                    code = _locale_to_ui(line.split("=", 1)[1].strip().strip('"'))
                    if code:
                        return code
        except OSError:
            pass
    return "en"


def normalize_pref(lang: str | None) -> str:
    """Normaliza la preferencia a auto|es|en."""
    value = (lang or "").strip().lower()
    if value in {"es", "es-es", "es_es", "es-ar", "es_ar", "spanish", "español"}:
        return "es"
    if value in {"en", "en-us", "en_us", "english"}:
        return "en"
    return UI_LANG_AUTO


def set_language(pref: str | None) -> str:
    """Fija la preferencia y devuelve el idioma resuelto es|en."""
    global _PREF  # pylint: disable=global-statement
    chosen = normalize_pref(pref)
    if chosen == UI_LANG_AUTO:
        env_pref = os.environ.get("KPS_LANG") or os.environ.get("UI_LANG")
        chosen = normalize_pref(env_pref) if env_pref else UI_LANG_AUTO
    _PREF = chosen
    return current_language()


def current_language() -> str:
    """Idioma efectivo de la UI."""
    if _PREF in {"es", "en"}:
        return _PREF
    return detect_os_language()


_ES: dict[str, str] = {
    "cli.description": (
        "Mantiene el cursor activo cuando estás ausente para evitar inactividad. "
        "El programa espera inactividad y mueve el ratón en segundo plano."
    ),
    "cli.epilog": (
        "Subcomandos: kps doctor · kps autostart enable|disable|status. "
        "Pulso: --pulse mouse|keyboard|both|inhibit "
        "(o --keyboard / --keyboard-only / --inhibit-only)."
    ),
    "cli.command": "Acción: ejecutar, diagnosticar o configurar arranque",
    "cli.autostart_action": "Acción de autostart (solo con 'autostart')",
    "cli.time": "Segundos de inactividad antes de mover el ratón",
    "cli.poll": "Intervalo de sondeo en segundos",
    "cli.verbose": "Salida detallada (DEBUG)",
    "cli.quiet": "Solo mensajes WARNING o superiores",
    "cli.dry_run": "Detectar inactividad sin mover el ratón",
    "cli.daemon": "Ejecutar en segundo plano",
    "cli.config": "Archivo de configuración (default: {path})",
    "cli.profile": "Perfil TOML (p. ej. work, night)",
    "cli.log_file": "Escribir logs también en un archivo",
    "cli.pid_file": "Ruta del archivo PID (útil con --daemon)",
    "cli.hotkey": "Tecla de cierre (F1–F12; Linux/macOS requiere pynput)",
    "cli.pulse": "Ratón, teclado, ambos, o solo inhibir sleep/idle del SO",
    "cli.keyboard": "Pulso de Shift además del ratón (equivale a --pulse both)",
    "cli.keyboard_only": "Solo pulso de teclado, sin mover el cursor",
    "cli.inhibit_only": "Solo inhibir idle/sleep del SO (sin ratón ni teclado)",
    "cli.tray": 'Icono en bandeja (python3-pystray o pip install "kps-idle[gui]")',
    "cli.lang": "Idioma de la interfaz: auto, es o en (default: auto)",
    "cli.err_time": "El tiempo de inactividad debe ser al menos 1 segundo.",
    "cli.err_poll": "El intervalo de sondeo debe ser al menos 1 segundo.",
    "cli.err_verbose_quiet": "No se pueden usar --verbose y --quiet a la vez.",
    "cli.err_pulse_aliases": "Usá solo uno de --keyboard, --keyboard-only o --inhibit-only.",
    "banner.profile": "Perfil: %s",
    "banner.schedule": "Horario: %s–%s",
    "banner.dry_run": "Modo dry-run: no se moverá el ratón.",
    "banner.daemon": "Proceso en segundo plano.",
    "banner.pulse_keyboard": "Pulso: solo teclado (sin mover el cursor).",
    "banner.pulse_both": "Pulso: ratón y teclado en paralelo.",
    "banner.pulse_inhibit": "Modo inhibit: solo idle/sleep del SO (sin ratón ni teclado).",
    "banner.tray": "Modo bandeja del sistema.",
    "doctor.warn": "AVISO",
    "doctor.fail": "FALLO",
    "doctor.critical": "{n} comprobación(es) crítica(s) fallaron.",
    "doctor.ok": "Sin fallos críticos.",
    "doctor.session": "Sesión",
    "doctor.unknown": "desconocido",
    "doctor.python_need": "kps requiere Python 3.10 o superior.",
    "doctor.wayland_missing": "Sesión Wayland sin WAYLAND_DISPLAY.",
    "doctor.dbus_none": "ninguno",
    "doctor.dbus_hint": "Instala libglib2.0-bin (gdbus) o dbus (busctl/dbus-send).",
    "doctor.na": "no aplica",
    "doctor.idle_none": "ningún servicio respondió",
    "doctor.idle_hint": (
        "En Wayland hace falta un compositor con idle D-Bus; "
        "en X11 hay fallback XScreenSaver."
    ),
    "doctor.uinput_missing": "/dev/uinput no existe",
    "doctor.uinput_missing_hint": (
        "sudo modprobe uinput; con el PPA: sudo usermod -aG uinput $USER "
        "(luego cierra sesión)."
    ),
    "doctor.uinput_hint": (
        "Añade tu usuario al grupo uinput "
        "(sudo usermod -aG uinput $USER) y vuelve a iniciar sesión."
    ),
    "doctor.uinput_session_hint": (
        "Tu sesión no tiene el grupo uinput. "
        "Cierra sesión tras: sudo usermod -aG uinput $USER"
    ),
    "doctor.macos_hint": "Si el ratón no se mueve: Ajustes → Privacidad → Accesibilidad.",
    "doctor.appimage_bundled": "binario empaquetado (sin APPIMAGE)",
    "doctor.appimage_no": "no corre como AppImage",
    "doctor.appimage_bad": "APPIMAGE inválido: {path}",
    "doctor.appimage_pgp": "PGP embebida",
    "doctor.appimage_verify": "Verificar con: gpg --import {path}",
    "doctor.appimage_unsigned": "sin firma embebida",
    "doctor.appimage_unsigned_hint": (
        "Reconstruí con la clave GPG (KPS_APPIMAGE_SIGN=1) o importá keys/kps-signing-key.asc."
    ),
    "doctor.caffeinate_missing": "caffeinate no está en PATH",
    "doctor.inhibit_missing": "systemd-inhibit no está en PATH",
    "doctor.inhibit_hint": (
        "Instalá systemd (o usá --pulse mouse). El modo --inhibit-only lo necesita."
    ),
    "autostart.usage": "Uso: kps autostart enable|disable|status",
    "autostart.command": "Comando: {cmd}",
    "autostart.yes": "sí",
    "autostart.no": "no",
    "autostart.enabled": "Autostart activado",
    "autostart.disabled": "Autostart desactivado",
    "status.active": "activo",
    "status.away": "ausente",
    "status.paused": "pausado",
    "run.move_fail": "{ts} — no se pudo mover el ratón: {error}",
    "run.move_fail_plain": "{ts} — no se pudo mover el ratón.",
    "run.inhibit_on": "Inhibición idle/sleep del SO activa.",
    "run.inhibit_fail": "No se pudo inhibir idle/sleep del SO.",
    "run.monitor_missing": "Monitor de inactividad no disponible en esta plataforma.",
    "run.presence": "Presencia tras {away} s de inactividad (sondeo cada {poll} s, pulso={pulse}).",
    "run.paused": "{ts} — Fuera de horario del perfil; pausado.",
    "run.dry": "{ts} — Inactividad {idle} s (> {away} s). Dry-run: sin pulso.",
    "run.inhibit_idle": "{ts} — Inactividad {idle} s; inhibit activo (sin pulso).",
    "run.pulse": "{ts} — Inactividad {idle} s (> {away} s). Pulso ({pulse})...",
    "run.active": "{ts} — Actividad detectada ({idle} s idle)",
    "run.stopped": "Detenido ({reason}).",
    "run.default_reason": "señal de cierre",
    "tray.active": "Bandeja del sistema activa.",
    "cfg.read_fail": "No se pudo leer {path}: {error}",
    "cfg.invalid": "Sección [kps] inválida en {path}",
    "cfg.loaded": "Configuración cargada desde {path}",
    "cfg.profile_missing": "Perfil {name!r} no encontrado en la configuración.",
    "icon.missing": "Sin icono de bandeja en assets/icons; se usa color plano.",
    "icon.load_fail": "No se pudo cargar icono de bandeja {path}: {error}",
    "hotkey.register_fail": "No se pudo registrar hotkey {label}",
    "hotkey.unknown": "Hotkey {label} no reconocida.",
    "inhibit.missing": "systemd-inhibit no está en PATH; no se inhibe el idle del SO.",
    "inhibit.fail": "No se pudo inhibir idle/sleep: {error}",
    "inhibit.active": "Inhibición activa: {cmd} (PID {pid})",
    "inhibit.win_fail": "SetThreadExecutionState falló: {error}",
    "inhibit.win_active": "Inhibición activa: SetThreadExecutionState",
    "idle.dbus_ss": "Monitor idle: D-Bus (org.freedesktop.ScreenSaver)",
    "idle.dbus_ss_fail": "D-Bus ScreenSaver no disponible: {error}",
    "idle.mutter": "Monitor idle: D-Bus (org.gnome.Mutter.IdleMonitor)",
    "idle.mutter_fail": "D-Bus Mutter IdleMonitor no disponible: {error}",
    "idle.mate": "Monitor idle: D-Bus (org.mate.ScreenSaver)",
    "idle.mate_fail": "D-Bus MATE ScreenSaver no disponible: {error}",
    "idle.xss": "Monitor idle: XScreenSaver (X11)",
    "idle.xss_fail": "XScreenSaver no disponible: {error}",
    "idle.wayland_none": (
        "Sin monitor idle en Wayland (D-Bus no disponible). "
        "Usa sesión X11 o un compositor con D-Bus idle."
    ),
    "hotkey.pynput": (
        "Hotkey {label} requiere pynput "
        "(sudo apt install python3-pynput o pip install pynput). "
        "Usa Ctrl+C o SIGUSR1."
    ),
    "shutdown.hotkey_unknown": (
        "Hotkey '{hotkey}' no reconocida; usa F1–F12 "
        "(o Ctrl+C / SIGUSR1 en daemon)."
    ),
    "kbd.pyauto": "pyautogui no disponible para pulso de teclado.",
    "kbd.fail": "No se pudo pulsar tecla: {error}",
    "kbd.uinput": "Pulso uinput falló: {error}",
    "app.no_display": "No se detectó DISPLAY; asumiendo sesión no-X11",
    "shutdown.req": "Cierre solicitado: {reason}",
    "shutdown.hotkey": "Hotkey de cierre: {label}",
    "install.run": "[kps] Ejecutando {name}...",
    "install.recreate": "[kps] Recreando venv (ya no se usa --system-site-packages)...",
    "install.venv_exists": "[kps] Entorno virtual existente: {path}",
    "install.venv_create": "[kps] Creando entorno virtual en {path}...",
    "install.deps": "[kps] Instalando dependencias desde {name}...",
    "install.check": "[kps] Verificando imports principales...",
    "install.ok": "[kps] OK: imports verificados.",
    "install.fail": "[kps] ERROR: falló la verificación de imports.",
    "install.no_venv": (
        "[kps] ERROR: no existe el intérprete del venv. Ejecuta la instalación primero."
    ),
    "install.uinput_try": "[kps] Probando acceso uinput (sin sudo)...",
    "install.uinput_ok": "[kps] OK: uinput operativo sin sudo.",
    "install.uinput_fail": "[kps] ERROR: uinput no operativo.",
    "install.ready": "[kps] Entorno listo.",
    "install.switch": "[kps] Cambiando al intérprete del venv: {path}",
    "install.ready_bundled": "[kps] Entorno listo (empaquetado).",
    "daemon.bg": "[kps] Ejecutando en segundo plano (PID {pid}).",
    "daemon.stop": "[kps] Detener: kill -TERM {pid} o kill -USR1 {pid}",
    "install.script_missing": "No se encontró el script de instalación: {script}",
    "install.req_missing": "No se encontró {req}",
    "install.pip_missing": "No se encontró pip en el venv: {pip}",
    "install.no_venv_runtime": (
        "No hay entorno virtual (.venv). Ejecuta ./scripts/install.sh o ./run"
    ),
    "install.imports_venv": "Los imports no están disponibles en el venv.",
    "install.imports_bundled": "Los imports no están disponibles en el binario empaquetado.",
    "install.uinput_perm": (
        "No se pudo usar uinput sin sudo. "
        "Revisa permisos de /dev/uinput y el grupo uinput."
    ),
    "install.uinput_perm_bundled": (
        "No se pudo usar uinput sin sudo. "
        "Ejecuta ./scripts/install.sh para permisos de /dev/uinput."
    ),
    "install.missing_deps": (
        "Faltan dependencias de kps. Instalalas a mano y volvé a ejecutar:\n"
        "  {script}\n"
        "Este arranque no pide sudo ni corre el instalador solo."
    ),
    "uinput.missing": (
        "El dispositivo /dev/uinput no existe. "
        "Ejecuta: sudo modprobe uinput (o ./scripts/install.sh)."
    ),
    "uinput.relogin": (
        "Perteneces al grupo uinput pero aún no tienes acceso efectivo. "
        "Cierra sesión y vuelve a entrar (o reinicia el equipo)."
    ),
    "uinput.no_access": (
        "No tienes acceso a /dev/uinput. "
        "Ejecuta: sudo usermod -aG uinput $USER "
        "(o ./scripts/install.sh) y cierra sesión."
    ),
    "tray.need_pystray": (
        "Modo tray requiere pystray: "
        "sudo apt install python3-pystray (PPA kps-idle) "
        'o pip install "kps-idle[gui]"'
    ),
    "autostart.xdg": "XDG: {path}",
    "autostart.systemd": "systemd: {path}",
    "autostart.systemd_ok": "systemctl --user enable --now kps.service",
    "autostart.systemd_fallback": (
        "systemd no disponible o sin sesión; el .desktop de XDG basta al iniciar sesión."
    ),
    "autostart.removed": "eliminado {path}",
    "autostart.none_linux": "no había archivos de autostart",
    "autostart.launchagent": "LaunchAgent: {path}",
    "autostart.none_macos": "no había LaunchAgent",
    "autostart.startup": "Inicio: {path}",
    "autostart.none_windows": "no había script de Inicio",
    "move.perm": (
        "[kps move] ERROR: permiso denegado en /dev/uinput. "
        "Ejecuta ./scripts/install.sh y vuelve a iniciar sesión."
    ),
    "move.uinput": "[kps move] ERROR: no se pudo usar uinput: {error}",
    "move.pyauto": "[kps move] ERROR: {error}",
    "shutdown.default_reason": "señal recibida",
    "app.pid_written": "PID {pid} escrito en {path}",
    "app.tray_quit": "bandeja",
    "app.stopped_user": "Detenido por el usuario.",
    "dbus.no_client": (
        "No hay cliente D-Bus (gdbus, busctl ni dbus-send). "
        "Instala libglib2.0-bin o dbus."
    ),
}

_EN: dict[str, str] = {
    "cli.description": (
        "Keeps the cursor active while you are away to avoid inactivity. "
        "The program waits for idle time and moves the mouse in the background."
    ),
    "cli.epilog": (
        "Subcommands: kps doctor · kps autostart enable|disable|status. "
        "Pulse: --pulse mouse|keyboard|both|inhibit "
        "(or --keyboard / --keyboard-only / --inhibit-only)."
    ),
    "cli.command": "Action: run, diagnose, or configure autostart",
    "cli.autostart_action": "Autostart action (only with 'autostart')",
    "cli.time": "Idle seconds before moving the mouse",
    "cli.poll": "Poll interval in seconds",
    "cli.verbose": "Verbose output (DEBUG)",
    "cli.quiet": "Only WARNING messages or higher",
    "cli.dry_run": "Detect idle without moving the mouse",
    "cli.daemon": "Run in the background",
    "cli.config": "Configuration file (default: {path})",
    "cli.profile": "TOML profile (e.g. work, night)",
    "cli.log_file": "Also write logs to a file",
    "cli.pid_file": "PID file path (useful with --daemon)",
    "cli.hotkey": "Quit key (F1–F12; Linux/macOS requires pynput)",
    "cli.pulse": "Mouse, keyboard, both, or only inhibit OS sleep/idle",
    "cli.keyboard": "Shift pulse in addition to the mouse (same as --pulse both)",
    "cli.keyboard_only": "Keyboard pulse only, without moving the cursor",
    "cli.inhibit_only": "Only inhibit OS idle/sleep (no mouse or keyboard)",
    "cli.tray": 'Tray icon (python3-pystray or pip install "kps-idle[gui]")',
    "cli.lang": "Interface language: auto, es, or en (default: auto)",
    "cli.err_time": "Idle time must be at least 1 second.",
    "cli.err_poll": "Poll interval must be at least 1 second.",
    "cli.err_verbose_quiet": "Cannot use --verbose and --quiet together.",
    "cli.err_pulse_aliases": "Use only one of --keyboard, --keyboard-only, or --inhibit-only.",
    "banner.profile": "Profile: %s",
    "banner.schedule": "Schedule: %s–%s",
    "banner.dry_run": "Dry-run mode: the mouse will not move.",
    "banner.daemon": "Background process.",
    "banner.pulse_keyboard": "Pulse: keyboard only (cursor is not moved).",
    "banner.pulse_both": "Pulse: mouse and keyboard in parallel.",
    "banner.pulse_inhibit": "Inhibit mode: OS idle/sleep only (no mouse or keyboard).",
    "banner.tray": "System tray mode.",
    "doctor.warn": "WARN",
    "doctor.fail": "FAIL",
    "doctor.critical": "{n} critical check(s) failed.",
    "doctor.ok": "No critical failures.",
    "doctor.session": "Session",
    "doctor.unknown": "unknown",
    "doctor.python_need": "kps requires Python 3.10 or newer.",
    "doctor.wayland_missing": "Wayland session without WAYLAND_DISPLAY.",
    "doctor.dbus_none": "none",
    "doctor.dbus_hint": "Install libglib2.0-bin (gdbus) or dbus (busctl/dbus-send).",
    "doctor.na": "not applicable",
    "doctor.idle_none": "no service responded",
    "doctor.idle_hint": (
        "Wayland needs a compositor with D-Bus idle; X11 can fall back to XScreenSaver."
    ),
    "doctor.uinput_missing": "/dev/uinput does not exist",
    "doctor.uinput_missing_hint": (
        "sudo modprobe uinput; with the PPA: sudo usermod -aG uinput $USER "
        "(then log out)."
    ),
    "doctor.uinput_hint": (
        "Add your user to the uinput group "
        "(sudo usermod -aG uinput $USER) and log in again."
    ),
    "doctor.uinput_session_hint": (
        "Your session does not have the uinput group. "
        "Log out after: sudo usermod -aG uinput $USER"
    ),
    "doctor.macos_hint": "If the mouse does not move: Settings → Privacy → Accessibility.",
    "doctor.appimage_bundled": "packaged binary (no APPIMAGE)",
    "doctor.appimage_no": "not running as AppImage",
    "doctor.appimage_bad": "invalid APPIMAGE: {path}",
    "doctor.appimage_pgp": "embedded PGP",
    "doctor.appimage_verify": "Verify with: gpg --import {path}",
    "doctor.appimage_unsigned": "no embedded signature",
    "doctor.appimage_unsigned_hint": (
        "Rebuild with the GPG key (KPS_APPIMAGE_SIGN=1) or import keys/kps-signing-key.asc."
    ),
    "doctor.caffeinate_missing": "caffeinate is not in PATH",
    "doctor.inhibit_missing": "systemd-inhibit is not in PATH",
    "doctor.inhibit_hint": "Install systemd (or use --pulse mouse). --inhibit-only needs it.",
    "autostart.usage": "Usage: kps autostart enable|disable|status",
    "autostart.command": "Command: {cmd}",
    "autostart.yes": "yes",
    "autostart.no": "no",
    "autostart.enabled": "Autostart enabled",
    "autostart.disabled": "Autostart disabled",
    "status.active": "active",
    "status.away": "away",
    "status.paused": "paused",
    "run.move_fail": "{ts} — could not move the mouse: {error}",
    "run.move_fail_plain": "{ts} — could not move the mouse.",
    "run.inhibit_on": "OS idle/sleep inhibit is active.",
    "run.inhibit_fail": "Could not inhibit OS idle/sleep.",
    "run.monitor_missing": "Idle monitor is not available on this platform.",
    "run.presence": "Presence after {away} s idle (poll every {poll} s, pulse={pulse}).",
    "run.paused": "{ts} — Outside the profile schedule; paused.",
    "run.dry": "{ts} — Idle {idle} s (> {away} s). Dry-run: no pulse.",
    "run.inhibit_idle": "{ts} — Idle {idle} s; inhibit active (no pulse).",
    "run.pulse": "{ts} — Idle {idle} s (> {away} s). Pulse ({pulse})...",
    "run.active": "{ts} — Activity detected ({idle} s idle)",
    "run.stopped": "Stopped ({reason}).",
    "run.default_reason": "shutdown signal",
    "tray.active": "System tray is active.",
    "cfg.read_fail": "Could not read {path}: {error}",
    "cfg.invalid": "Invalid [kps] section in {path}",
    "cfg.loaded": "Configuration loaded from {path}",
    "cfg.profile_missing": "Profile {name!r} was not found in the configuration.",
    "icon.missing": "No tray icon in assets/icons; using a solid color.",
    "icon.load_fail": "Could not load tray icon {path}: {error}",
    "hotkey.register_fail": "Could not register hotkey {label}",
    "hotkey.unknown": "Hotkey {label} is not recognized.",
    "inhibit.missing": "systemd-inhibit is not in PATH; OS idle is not inhibited.",
    "inhibit.fail": "Could not inhibit idle/sleep: {error}",
    "inhibit.active": "Inhibit active: {cmd} (PID {pid})",
    "inhibit.win_fail": "SetThreadExecutionState failed: {error}",
    "inhibit.win_active": "Inhibit active: SetThreadExecutionState",
    "idle.dbus_ss": "Idle monitor: D-Bus (org.freedesktop.ScreenSaver)",
    "idle.dbus_ss_fail": "D-Bus ScreenSaver unavailable: {error}",
    "idle.mutter": "Idle monitor: D-Bus (org.gnome.Mutter.IdleMonitor)",
    "idle.mutter_fail": "D-Bus Mutter IdleMonitor unavailable: {error}",
    "idle.mate": "Idle monitor: D-Bus (org.mate.ScreenSaver)",
    "idle.mate_fail": "D-Bus MATE ScreenSaver unavailable: {error}",
    "idle.xss": "Idle monitor: XScreenSaver (X11)",
    "idle.xss_fail": "XScreenSaver unavailable: {error}",
    "idle.wayland_none": (
        "No idle monitor on Wayland (D-Bus unavailable). "
        "Use an X11 session or a compositor with D-Bus idle."
    ),
    "hotkey.pynput": (
        "Hotkey {label} requires pynput "
        "(sudo apt install python3-pynput or pip install pynput). "
        "Use Ctrl+C or SIGUSR1."
    ),
    "shutdown.hotkey_unknown": (
        "Hotkey '{hotkey}' is not recognized; use F1–F12 "
        "(or Ctrl+C / SIGUSR1 in daemon)."
    ),
    "kbd.pyauto": "pyautogui is not available for keyboard pulse.",
    "kbd.fail": "Could not pulse key: {error}",
    "kbd.uinput": "uinput pulse failed: {error}",
    "app.no_display": "DISPLAY was not detected; assuming a non-X11 session",
    "shutdown.req": "Shutdown requested: {reason}",
    "shutdown.hotkey": "Quit hotkey: {label}",
    "install.run": "[kps] Running {name}...",
    "install.recreate": "[kps] Recreating venv (--system-site-packages is no longer used)...",
    "install.venv_exists": "[kps] Existing virtualenv: {path}",
    "install.venv_create": "[kps] Creating virtualenv at {path}...",
    "install.deps": "[kps] Installing dependencies from {name}...",
    "install.check": "[kps] Checking main imports...",
    "install.ok": "[kps] OK: imports verified.",
    "install.fail": "[kps] ERROR: import check failed.",
    "install.no_venv": "[kps] ERROR: venv interpreter is missing. Run the install first.",
    "install.uinput_try": "[kps] Testing uinput access (without sudo)...",
    "install.uinput_ok": "[kps] OK: uinput works without sudo.",
    "install.uinput_fail": "[kps] ERROR: uinput is not working.",
    "install.ready": "[kps] Environment ready.",
    "install.switch": "[kps] Switching to the venv interpreter: {path}",
    "install.ready_bundled": "[kps] Environment ready (bundled).",
    "daemon.bg": "[kps] Running in the background (PID {pid}).",
    "daemon.stop": "[kps] Stop: kill -TERM {pid} or kill -USR1 {pid}",
    "install.script_missing": "Install script not found: {script}",
    "install.req_missing": "Not found: {req}",
    "install.pip_missing": "pip was not found in the venv: {pip}",
    "install.no_venv_runtime": "No virtualenv (.venv). Run ./scripts/install.sh or ./run",
    "install.imports_venv": "Imports are not available in the venv.",
    "install.imports_bundled": "Imports are not available in the packaged binary.",
    "install.uinput_perm": (
        "Could not use uinput without sudo. "
        "Check /dev/uinput permissions and the uinput group."
    ),
    "install.uinput_perm_bundled": (
        "Could not use uinput without sudo. "
        "Run ./scripts/install.sh for /dev/uinput permissions."
    ),
    "install.missing_deps": (
        "kps dependencies are missing. Install them by hand and run again:\n"
        "  {script}\n"
        "This launch does not ask for sudo or run the installer by itself."
    ),
    "uinput.missing": (
        "The /dev/uinput device does not exist. "
        "Run: sudo modprobe uinput (or ./scripts/install.sh)."
    ),
    "uinput.relogin": (
        "You are in the uinput group but still do not have effective access. "
        "Log out and back in (or reboot)."
    ),
    "uinput.no_access": (
        "You do not have access to /dev/uinput. "
        "Run: sudo usermod -aG uinput $USER "
        "(or ./scripts/install.sh) and log out."
    ),
    "tray.need_pystray": (
        "Tray mode needs pystray: "
        "sudo apt install python3-pystray (PPA kps-idle) "
        'or pip install "kps-idle[gui]"'
    ),
    "autostart.xdg": "XDG: {path}",
    "autostart.systemd": "systemd: {path}",
    "autostart.systemd_ok": "systemctl --user enable --now kps.service",
    "autostart.systemd_fallback": (
        "systemd is unavailable or there is no session; the XDG .desktop is enough at login."
    ),
    "autostart.removed": "removed {path}",
    "autostart.none_linux": "no autostart files were present",
    "autostart.launchagent": "LaunchAgent: {path}",
    "autostart.none_macos": "no LaunchAgent was present",
    "autostart.startup": "Startup: {path}",
    "autostart.none_windows": "no Startup script was present",
    "move.perm": (
        "[kps move] ERROR: permission denied on /dev/uinput. "
        "Run ./scripts/install.sh and log in again."
    ),
    "move.uinput": "[kps move] ERROR: could not use uinput: {error}",
    "move.pyauto": "[kps move] ERROR: {error}",
    "shutdown.default_reason": "signal received",
    "app.pid_written": "PID {pid} written to {path}",
    "app.tray_quit": "tray",
    "app.stopped_user": "Stopped by the user.",
    "dbus.no_client": (
        "No D-Bus client (gdbus, busctl or dbus-send). "
        "Install libglib2.0-bin or dbus."
    ),
}


def t(key: str, /, **kwargs: object) -> str:
    """Traduce una clave al idioma actual."""
    catalog = _ES if current_language() == "es" else _EN
    text = catalog.get(key) or _EN.get(key) or key
    if kwargs:
        return text.format(**kwargs)
    return text
