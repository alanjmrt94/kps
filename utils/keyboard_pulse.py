"""Pulso de tecla inocuo (Shift) para complementar el movimiento del ratón."""

from __future__ import annotations

import logging
import sys

from utils.i18n import t

log = logging.getLogger("kps.keyboard")


def pulse_shift() -> bool:
    """Emite un pulso breve de Shift; False si no se pudo."""
    if sys.platform in ("win32", "darwin"):
        return _pulse_pyautogui()
    return _pulse_uinput()


def _pulse_pyautogui() -> bool:
    try:
        import pyautogui  # pylint: disable=import-outside-toplevel
    except ImportError:
        log.warning(t("kbd.pyauto"))
        return False
    try:
        pyautogui.press("shift")
        return True
    except OSError as error:
        log.warning(t("kbd.fail", error=error))
        return False


def _pulse_uinput() -> bool:
    from utils.uinput_device import KEY_LEFTSHIFT, UInputDevice  # pylint: disable=import-outside-toplevel

    try:
        with UInputDevice((KEY_LEFTSHIFT,)) as device:
            device.emit(KEY_LEFTSHIFT, 1)
            device.emit(KEY_LEFTSHIFT, 0)
        return True
    except (OSError, PermissionError) as error:
        log.warning(t("kbd.uinput", error=error))
        return False
