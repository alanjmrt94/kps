"""Tests de CLI y configuración de logging."""


# pylint: disable=protected-access,import-outside-toplevel,consider-using-from-import
from __future__ import annotations

import argparse
import logging
import os
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from utils.cli import KpsConfig, parse_args, print_banner, setup_logging


def test_parse_args_defaults(tmp_path: Path) -> None:
    """Comprueba parse args defaults."""
    missing = tmp_path / "missing.toml"
    with patch("utils.cli.default_config_path", return_value=missing):
        config = parse_args([])
    assert config.away_time == 30
    assert config.poll_interval == 5
    assert config.dry_run is False
    assert config.config_path is None
    assert config.command == "run"
    assert config.pulse == "mouse"


def test_parse_args_overrides(sample_config: Path) -> None:
    """Comprueba parse args overrides."""
    config = parse_args(["--config", str(sample_config), "-t", "3"])
    assert config.away_time == 3
    assert config.poll_interval == 7
    assert config.verbose is True
    assert config.dry_run is True
    assert config.config_path == sample_config


def test_parse_args_dry_run_and_daemon() -> None:
    """Comprueba parse args dry run and daemon."""
    config = parse_args(["-n", "-d", "--foreground"])
    assert config.dry_run is True
    assert config.daemon is True
    assert config.foreground is True


def test_parse_args_hotkey_stripped() -> None:
    """Comprueba parse args hotkey stripped."""
    config = parse_args(["--hotkey", "  F10  "])
    assert config.hotkey == "F10"


def test_parse_args_rejects_invalid_time() -> None:
    """Comprueba parse args rejects invalid time."""
    with pytest.raises(SystemExit):
        parse_args(["-t", "0"])


def test_parse_args_rejects_invalid_poll() -> None:
    """Comprueba parse args rejects invalid poll."""
    with pytest.raises(SystemExit):
        parse_args(["-p", "0"])


def test_parse_args_rejects_verbose_and_quiet() -> None:
    """Comprueba parse args rejects verbose and quiet."""
    with pytest.raises(SystemExit):
        parse_args(["-v", "-q"])


def test_setup_logging_quiet() -> None:
    """Comprueba setup logging quiet."""
    config = KpsConfig(quiet=True)
    log = setup_logging(config)
    assert log.getEffectiveLevel() == logging.WARNING


def test_setup_logging_verbose(tmp_path: Path) -> None:
    """Comprueba setup logging verbose."""
    log_file = tmp_path / "kps.log"
    config = KpsConfig(verbose=True, log_file=log_file)
    log = setup_logging(config)
    log.debug("probe")
    assert log_file.parent.exists()
    assert log_file.is_file()
    assert "probe" in log_file.read_text(encoding="utf-8")


@pytest.mark.skipif(os.name == "nt", reason="O_NOFOLLOW no aplica en Windows")
def test_setup_logging_rejects_symlink(tmp_path: Path) -> None:
    """El log no se escribe a través de un symlink."""
    target = tmp_path / "other.log"
    target.write_text("keep", encoding="utf-8")
    log_file = tmp_path / "kps.log"
    log_file.symlink_to(target)
    with pytest.raises(OSError):
        setup_logging(KpsConfig(log_file=log_file))
    assert target.read_text(encoding="utf-8") == "keep"


def test_nofollow_handler_emit_error(tmp_path: Path) -> None:
    """Si el stream falla, el handler no relanza."""
    from utils.cli import _NofollowFileHandler

    handler = _NofollowFileHandler(tmp_path / "kps.log")
    handler._stream.close()  # pylint: disable=protected-access
    record = logging.LogRecord("kps", logging.INFO, __file__, 1, "x", (), None)
    handler.emit(record)
    handler.close()


def test_setup_logging_info_default() -> None:
    """Comprueba setup logging info default."""
    log = setup_logging(KpsConfig())
    assert log.getEffectiveLevel() == logging.INFO


def test_parse_args_invalid_time_message(tmp_path: Path) -> None:
    """Comprueba parse args invalid time message."""
    missing = tmp_path / "missing.toml"
    with (
        patch("utils.cli.default_config_path", return_value=missing),
        patch.object(argparse.ArgumentParser, "error", side_effect=SystemExit) as mock_error,
    ):
        with pytest.raises(SystemExit):
            parse_args(["-t", "0"])
        mock_error.assert_called_once()


def test_parse_args_invalid_poll_message(tmp_path: Path) -> None:
    """Comprueba parse args invalid poll message."""
    missing = tmp_path / "missing.toml"
    with (
        patch("utils.cli.default_config_path", return_value=missing),
        patch.object(argparse.ArgumentParser, "error", side_effect=SystemExit),
    ):
        with pytest.raises(SystemExit):
            parse_args(["-p", "0"])


def test_print_banner_inhibit() -> None:
    """Comprueba print banner inhibit."""
    log = MagicMock()
    print_banner(log, KpsConfig(pulse="inhibit"))
    assert any("inhibit" in str(c).lower() for c in log.info.call_args_list)


def test_print_banner_minimal() -> None:
    """Comprueba print banner minimal."""
    log = MagicMock()
    print_banner(log, KpsConfig())
    log.info.assert_called()


def test_parse_args_keyboard_only() -> None:
    """Comprueba parse args keyboard only."""
    config = parse_args(["--keyboard-only"])
    assert config.pulse == "keyboard"
    assert config.keyboard_only is True
    assert config.keyboard_pulse is False


def test_parse_args_keyboard_both() -> None:
    """Comprueba parse args keyboard both."""
    config = parse_args(["--keyboard"])
    assert config.pulse == "both"
    assert config.keyboard_pulse is True


def test_parse_args_pulse_explicit() -> None:
    """Comprueba parse args pulse explicit."""
    config = parse_args(["--pulse", "both"])
    assert config.pulse == "both"


def test_parse_args_inhibit_only() -> None:
    """Comprueba parse args inhibit only."""
    config = parse_args(["--inhibit-only"])
    assert config.pulse == "inhibit"


def test_parse_args_rejects_inhibit_conflict() -> None:
    """Comprueba parse args rejects inhibit conflict."""
    with pytest.raises(SystemExit):
        parse_args(["--inhibit-only", "--keyboard"])


def test_parse_args_rejects_keyboard_conflict() -> None:
    """Comprueba parse args rejects keyboard conflict."""
    with pytest.raises(SystemExit):
        parse_args(["--keyboard", "--keyboard-only"])


def test_parse_args_doctor() -> None:
    """Comprueba parse args doctor."""
    config = parse_args(["doctor"])
    assert config.command == "doctor"


def test_parse_args_autostart_enable() -> None:
    """Comprueba parse args autostart enable."""
    config = parse_args(["autostart", "enable"])
    assert config.command == "autostart"
    assert config.autostart_action == "enable"


def test_print_banner_keyboard_only() -> None:
    """Comprueba print banner keyboard only."""
    log = MagicMock()
    print_banner(
        log,
        KpsConfig(
            pulse="keyboard",
            profile="night",
            schedule_start="22:00",
            schedule_end="07:00",
        ),
    )
    messages = " ".join(str(c) for c in log.info.call_args_list)
    assert "night" in messages or log.info.call_count >= 3


def test_print_banner_all_flags() -> None:
    """Comprueba print banner all flags."""
    log = MagicMock()
    print_banner(
        log,
        KpsConfig(
            config_path=Path("/tmp/cfg.toml"),
            dry_run=True,
            daemon=True,
            foreground=True,
            pulse="both",
            keyboard_pulse=True,
            tray=True,
        ),
    )
    assert log.info.call_count >= 5
