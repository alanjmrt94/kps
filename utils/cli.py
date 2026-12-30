"""Línea de comandos y configuración de logging para kps."""

from __future__ import annotations

import argparse
import logging
import sys
from dataclasses import dataclass
from pathlib import Path

from utils.config_file import default_config_path, file_defaults
from utils.safe_io import open_append_nofollow
from utils.i18n import set_language, t
from utils.const import (
    DEFAULT_AWAY_TIME,
    DEFAULT_POLL_INTERVAL,
    PULSE_BOTH,
    PULSE_INHIBIT,
    PULSE_KEYBOARD,
    PULSE_MODES,
    PULSE_MOUSE,
)
from utils.version import App_version


@dataclass
class KpsConfig:  # pylint: disable=too-many-instance-attributes
    """Opciones de ejecución (archivo de config + CLI)."""

    away_time: int = DEFAULT_AWAY_TIME
    poll_interval: int = DEFAULT_POLL_INTERVAL
    verbose: bool = False
    quiet: bool = False
    dry_run: bool = False
    daemon: bool = False
    foreground: bool = False
    log_file: Path | None = None
    pid_file: Path | None = None
    hotkey: str | None = None
    keyboard_pulse: bool = False
    keyboard_only: bool = False
    pulse: str = PULSE_MOUSE
    tray: bool = False
    config_path: Path | None = None
    command: str = "run"
    autostart_action: str = "status"
    profile: str | None = None
    schedule_start: str | None = None
    schedule_end: str | None = None


def build_parser(defaults: dict | None = None) -> argparse.ArgumentParser:
    """Construye el parser de argumentos."""
    cfg = defaults or {}
    parser = argparse.ArgumentParser(
        description=t("cli.description"),
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
        epilog=t("cli.epilog"),
    )
    parser.add_argument(
        "command",
        nargs="?",
        default="run",
        choices=("run", "doctor", "autostart"),
        help=t("cli.command"),
    )
    parser.add_argument(
        "autostart_action",
        nargs="?",
        default="status",
        choices=("enable", "disable", "status"),
        help=t("cli.autostart_action"),
    )
    parser.add_argument(
        "-t",
        "--time",
        type=int,
        default=cfg.get("away_time", DEFAULT_AWAY_TIME),
        help=t("cli.time"),
    )
    parser.add_argument(
        "-p",
        "--poll",
        type=int,
        default=cfg.get("poll_interval", DEFAULT_POLL_INTERVAL),
        help=t("cli.poll"),
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        default=cfg.get("verbose", False),
        help=t("cli.verbose"),
    )
    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        default=cfg.get("quiet", False),
        help=t("cli.quiet"),
    )
    parser.add_argument(
        "-n",
        "--dry-run",
        action="store_true",
        default=cfg.get("dry_run", False),
        help=t("cli.dry_run"),
    )
    parser.add_argument(
        "-d",
        "--daemon",
        action="store_true",
        default=cfg.get("daemon", False),
        help=t("cli.daemon"),
    )
    parser.add_argument(
        "--foreground",
        action="store_true",
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        metavar="PATH",
        help=t("cli.config", path=default_config_path()),
    )
    parser.add_argument(
        "--profile",
        default=cfg.get("profile"),
        metavar="NAME",
        help=t("cli.profile"),
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        default=cfg.get("log_file"),
        metavar="PATH",
        help=t("cli.log_file"),
    )
    parser.add_argument(
        "--pid-file",
        type=Path,
        default=cfg.get("pid_file"),
        metavar="PATH",
        help=t("cli.pid_file"),
    )
    parser.add_argument(
        "--hotkey",
        default=cfg.get("hotkey"),
        metavar="KEY",
        help=t("cli.hotkey"),
    )
    parser.add_argument(
        "--pulse",
        choices=PULSE_MODES,
        default=cfg.get("pulse", PULSE_MOUSE),
        help=t("cli.pulse"),
    )
    parser.add_argument(
        "--keyboard",
        action="store_true",
        default=False,
        help=t("cli.keyboard"),
    )
    parser.add_argument(
        "--keyboard-only",
        action="store_true",
        default=False,
        help=t("cli.keyboard_only"),
    )
    parser.add_argument(
        "--inhibit-only",
        action="store_true",
        default=False,
        help=t("cli.inhibit_only"),
    )
    parser.add_argument(
        "--tray",
        action="store_true",
        default=cfg.get("tray", False),
        help=t("cli.tray"),
    )
    parser.add_argument(
        "--lang",
        default=cfg.get("lang", "auto"),
        choices=("auto", "es", "en"),
        help=t("cli.lang"),
    )
    return parser


def _pulse_from_args(args: argparse.Namespace, raw_argv: list[str]) -> str:
    """Prioridad: aliases CLI, luego --pulse / config."""
    if "--inhibit-only" in raw_argv:
        return PULSE_INHIBIT
    if "--keyboard-only" in raw_argv:
        return PULSE_KEYBOARD
    if "--keyboard" in raw_argv:
        return PULSE_BOTH
    return str(args.pulse)


def parse_args(argv: list[str] | None = None) -> KpsConfig:
    """Parsea argumentos, fusiona config TOML y devuelve KpsConfig."""
    raw_argv = list(argv if argv is not None else sys.argv[1:])

    pre = argparse.ArgumentParser(add_help=False)
    pre.add_argument("--config", type=Path, default=None)
    pre.add_argument("--profile", default=None)
    pre.add_argument("--lang", default=None)
    pre_args, _ = pre.parse_known_args(raw_argv)
    config_path = pre_args.config or default_config_path()
    defaults = file_defaults(config_path, profile=pre_args.profile)
    set_language(pre_args.lang or str(defaults.get("lang") or "auto"))

    args = build_parser(defaults).parse_args(raw_argv)
    set_language(getattr(args, "lang", "auto"))

    if args.command == "run":
        if args.time < 1:
            build_parser(defaults).error(t("cli.err_time"))
        if args.poll < 1:
            build_parser(defaults).error(t("cli.err_poll"))
        if args.verbose and args.quiet:
            build_parser(defaults).error(t("cli.err_verbose_quiet"))
        pulse_aliases = [
            flag
            for flag in ("--keyboard", "--keyboard-only", "--inhibit-only")
            if flag in raw_argv
        ]
        if len(pulse_aliases) > 1:
            build_parser(defaults).error(t("cli.err_pulse_aliases"))

    hotkey = args.hotkey.strip() if args.hotkey else None
    pulse = _pulse_from_args(args, raw_argv)
    profile = args.profile or defaults.get("profile")

    return KpsConfig(
        away_time=args.time,
        poll_interval=args.poll,
        verbose=args.verbose,
        quiet=args.quiet,
        dry_run=args.dry_run,
        daemon=args.daemon,
        foreground=args.foreground,
        log_file=args.log_file,
        pid_file=args.pid_file,
        hotkey=hotkey,
        keyboard_pulse=pulse == PULSE_BOTH,
        keyboard_only=pulse == PULSE_KEYBOARD,
        pulse=pulse,
        tray=args.tray,
        config_path=config_path if config_path.is_file() else None,
        command=args.command,
        autostart_action=args.autostart_action,
        profile=profile,
        schedule_start=defaults.get("schedule_start"),
        schedule_end=defaults.get("schedule_end"),
    )


class _NofollowFileHandler(logging.Handler):
    """Handler de archivo que no sigue symlinks."""

    def __init__(self, path: Path) -> None:
        super().__init__()
        self._stream = open_append_nofollow(path)

    def emit(self, record: logging.LogRecord) -> None:
        """Escribe una línea de log."""
        try:
            self._stream.write(self.format(record) + "\n")
            self._stream.flush()
        except Exception:  # pylint: disable=broad-exception-caught
            self.handleError(record)

    def close(self) -> None:
        """Cierra el archivo de log."""
        try:
            self._stream.close()
        finally:
            super().close()


def setup_logging(config: KpsConfig) -> logging.Logger:
    """Configura logging según -v / -q y --log-file."""
    if config.quiet:
        level = logging.WARNING
    elif config.verbose:
        level = logging.DEBUG
    else:
        level = logging.INFO

    formatter = logging.Formatter("[%(name)s] %(message)s")
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]

    if config.log_file:
        handlers.append(_NofollowFileHandler(config.log_file))

    logging.basicConfig(level=level, handlers=handlers, force=True)
    for handler in handlers:
        handler.setFormatter(formatter)

    return logging.getLogger("kps")


def print_banner(log: logging.Logger, config: KpsConfig) -> None:
    """Muestra la versión y opciones relevantes al iniciar."""
    log.info("kps v%s", App_version())
    if config.config_path:
        log.info("Config: %s", config.config_path)
    if config.profile:
        log.info(t("banner.profile"), config.profile)
    if config.schedule_start or config.schedule_end:
        log.info(t("banner.schedule"), config.schedule_start or "*", config.schedule_end or "*")
    if config.dry_run:
        log.info(t("banner.dry_run"))
    if config.daemon and config.foreground:
        log.info(t("banner.daemon"))
    if config.pulse == PULSE_KEYBOARD:
        log.info(t("banner.pulse_keyboard"))
    elif config.pulse == PULSE_BOTH:
        log.info(t("banner.pulse_both"))
    elif config.pulse == PULSE_INHIBIT:
        log.info(t("banner.pulse_inhibit"))
    if config.tray:
        log.info(t("banner.tray"))
