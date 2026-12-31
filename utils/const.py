"""Constantes, enums y versión de kps."""

import sys
from enum import Enum, unique

if sys.version_info >= (3, 11):
    from enum import StrEnum
else:

    class StrEnum(str, Enum):  # type: ignore[misc]
        """Compatibilidad StrEnum para Python 3.10."""

Version = "2.3.8"  # pylint: disable=invalid-name  # Mayor.minor.patch; usado por App_version()

# Tiempos por defecto (segundos)
DEFAULT_AWAY_TIME = 30
DEFAULT_POLL_INTERVAL = 5

# Pulso de presencia: ratón, teclado o ambos en paralelo
PULSE_MOUSE = "mouse"
PULSE_KEYBOARD = "keyboard"
PULSE_BOTH = "both"
PULSE_INHIBIT = "inhibit"
PULSE_MODES = (PULSE_MOUSE, PULSE_KEYBOARD, PULSE_BOTH, PULSE_INHIBIT)

# Configuración persistente
CONFIG_FILENAME = "config.toml"

# Rutas de scripts de movimiento del ratón por plataforma
MOVE_SCRIPT_LINUX = "utils/move.py"
MOVE_SCRIPT_WINDOWS = "utils/move_win.py"
MOVE_SCRIPT_MACOS = "utils/move_mac.py"

VENV_DIR_NAME = ".venv"


class Display(StrEnum):
    """Tipo de display GDK detectado."""

    def __str__(self):
        return str(self.value)

    X11 = "X11Display"
    WAYLAND = "GdkWaylandDisplay"
    WIN32 = "GdkWin32Display"
    QUARTZ = "GdkQuartzDisplay"


@unique
class IdleState(StrEnum):
    """Estado de inactividad del usuario."""

    def __str__(self):
        return str(self.value)

    UNKNOWN = "OS probably not supported"
    XA = "extended away"
    AWAY = "away"
    AWAKE = "awake"


@unique
class OsType(StrEnum):
    """Identificador de familia OS (os.name)."""

    def __str__(self):
        return str(self.value)

    UNIX = "posix"
    WINDOWS = "nt"
