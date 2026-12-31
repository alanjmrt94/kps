# Release notes

Spanish notes: [CHANGES-es.md](CHANGES-es.md).

## 2.3.8

**Catalog and changelog patch.** Not published yet.

* AppImage desktop, AppStream and autostart comments default to English; Spanish stays in `Comment[es]` / `xml:lang="es"`
* Release notes: English in `CHANGES.md`, Spanish in `CHANGES-es.md`

## 2.3.7

**Hygiene patch.**

* User config is read without following a symlink on the file
* CI: `setup-python` and `upload-artifact` pinned to SHA
* GitHub Release **v2.3.7**; PPA `kps-idle` **2.3.7-1** on jammy, noble, resolute and stonking. PyPI remains at **2.3.6**

## 2.3.6

**P2 hygiene patch.**

* The CI AppImage is marked **unsigned**; it is not a GPG release
* PID and log are written without following symlinks; docs use `$XDG_RUNTIME_DIR`
* `appimagetool` and portable Python are checked against a pinned SHA256
* Autostart only persists `$APPIMAGE` if the process is running packaged and the path is trusted
* The Windows installer runs `install.bat` via `cmd.exe /c` (no `shell=True`)
* The udev rule becomes `99-kps-uinput.rules` and does not overwrite a foreign `40-uinput.rules`
* `ExecStart` and `Exec=` use systemd / Desktop Entry quoting; the `.bat` uses `cmd` quoting
* The uinput jiggle registers relative axes only (`REL_X`/`REL_Y`)
* Default idle: **30 s**
* `install.sh` detects the `uinput` group without a `grep` pipeline under `set -e`
* CI: `actions/checkout` pinned to the v6 SHA
* GitHub Release **v2.3.6** with signed AppImage; PPA `kps-idle` **2.3.6-1** on jammy, noble, resolute and stonking; PyPI `kps-idle` **2.3.6**

## 2.3.5

**CI patch.** Unpublished.

* `permissions: contents: read`, checkout without persisted credentials, `--lang` ES/EN smoke
* `APPDATA` is read as `str` (pylint W1508)
* mypy includes `utils/i18n.py`

## 2.3.4

* PPA upload series: add `stonking`

## 2.3.3

* Docs: `./run` does not install on its own or ask for sudo

## 2.3.2

* `scripts/install.sh` no longer uninstalls `libx11-6` or `libxss1`

## 2.3.1

* First start does not launch sudo or `install.sh`; it asks to install by hand

## 2.3.0

**Minor: bilingual UI.**

* Language `auto|es|en` (`--lang`, `config.toml`, `KPS_LANG` / `UI_LANG`)
* ES/EN tests and catalogs

## 2.2.1

**PPA packaging and post-`apt install` usage patch.** Unpublished. The PPA remains at `kps-idle` **2.2.0-2**.

* Debian packaging (`debian/`, `Makefile`, `setup.py`) for `ppa:alanjmrt94/ubuntu-tools`
* The helper `scripts/ppa-release-series.sh` stays local; it is not versioned
* Published `kps-idle` **2.2.0-2** on jammy, noble and resolute (2026-12-27); `2.2.0-1` was superseded
* The `.deb` installs `/usr/bin/kps`, Python modules, udev rule and tray icon on the three series
* `setup.py` declares explicit metadata for Ubuntu 22.04 setuptools (`2.2.0-1` jammy did not install `kps`)
* Linux install documented first via PPA (`sudo apt install kps-idle`)
* Autostart prefers `/usr/bin/kps`; tray icon in `/usr/share/kps-idle/icons`
* Tray/hotkey/doctor messages with apt hints (`python3-pystray`, `python3-pynput`, uinput group)
* `.cursor/` out of the public repo; CI runs the docs sanitizer

---

## 2.2.0

**OS idle/sleep inhibit-only mode.**

* `--inhibit-only` / `--pulse inhibit`: does not move the cursor or pulse keys
* Linux: `systemd-inhibit --what=idle:sleep`; macOS: `caffeinate -dims`; Windows: `SetThreadExecutionState`
* Released when paused by profile schedule or on exit
* `kps doctor` checks the inhibit tool
* Docs and local plan aligned to v2.2.0 (`README.md` / `README-es.md`)

---

## 2.1.0

**Profiles, tray with status, keyboard/both pulse, doctor and autostart.**

### Product

* **Profiles** in `config.toml` (`[profiles.work]`, `[profiles.night]`) with `start`/`end` schedule (including ranges that cross midnight). CLI: `--profile`
* **Tray**: tooltip and tinted icon for **active** / **away** / **paused** (outside schedule)
* **Pulse**: `--pulse mouse|keyboard|both`. `--keyboard` = both in parallel; `--keyboard-only` = keyboard only
* **`kps doctor`**: session, D-Bus clients, idle, uinput, macOS Accessibility, AppImage GPG signature
* **`kps autostart enable|disable|status`**: XDG + systemd user (Linux, prefers `$APPIMAGE`), LaunchAgent (macOS), Startup folder (Windows)

### AppImage signing

* The build still embeds GPG (`appimagetool -s`) when the secret key is in the ring
* `kps doctor` checks `-----BEGIN PGP SIGNATURE-----` if running as AppImage
* Documentation: `README.md` (English) and `README-es.md` (Spanish), with cross-links via flags

---

## 2.0.7

**AppImage for Ubuntu 18.04–26.04 and AppImageHub catalog.**

### AppImage

* Build on Ubuntu 18.04 (glibc 2.27) via Docker if the host is newer
* Static type-2 runtime (`AppImage/appimagetool`): does not require `libfuse2` on the target
* Update information + `.zsync` for AppImageUpdate (`gh-releases-zsync`)
* Default start in the tray (`--tray`); `.desktop` with `Terminal=false`
* Tray dependencies (`pystray`, Pillow) included in the AppImage
* `--quiet` text without the word “errors” (avoids a catalog OCR false positive)
* Embedded GPG signature (`appimagetool -s`); public key in `keys/kps-signing-key.asc`

---

## 2.0.6

**AppImage valid for the AppImageHub catalog.**

### AppImage

* The PyInstaller bundle hicolor tree no longer travels inside the AppImage; the menu uses only `usr/share/icons`
* AppImageHub found two 128×128 `kps.png` files and aborted on `readlink`
* The build checks that a single `kps.png` remains in `*/128x128/*`
* The CI `build-appimage` job runs on Ubuntu 22.04 so the binary starts in the catalog test

---

## 2.0.5

**PyPI: `kps-idle` package (name conflict resolved).**

### Publication

* **PyPI**: [kps-idle](https://pypi.org/project/kps-idle/) — `pip install kps-idle` (CLI command: `kps`)
* The name `kps` already existed on PyPI (another project); the upload returned **403 Forbidden**
* **`release.sh`**: artifact globs derived from `pyproject.toml`, dynamic PyPI URL and explicit error if twine fails

### Documentation

* README, `scripts/README.md` and plan updated with `pip install kps-idle`

---

## 2.0.4

**Stable Windows CI and Windows validation.**

### CI

* **`test-windows` job**: uinput/move tests with `linux_uinput_modules()` (`fcntl` mock)
* Bundled AppImage paths compared with `Path.resolve()` (compatible with drive `D:` on GitHub Actions)
* **`tests/helpers.py`**: context manager to load `utils.move` / `utils.uinput_device` without Linux

### Publication

* **`release.sh`** and **`lint.sh`** scripts documented in `scripts/README.md`

### Manual validation

* **Windows 10/11**: `kps.exe`, WinAPI idle and pyautogui movement verified

---

## 2.0.2

**Code quality and CI patch.**

### Lint and documentation

* Docstrings in `utils/idle.py`, `scripts/generate_icons.py` and all tests
* **`scripts/lint.sh`**: post-autopep8 repair of split `# pylint: disable=...` comments
* Pylint **10/10** on the 41 `.py` files in the project

### Tests

* **`test_uinput_device`**: loaded via `importlib` after `importorskip("fcntl")` (Windows CI compatible)
* pylint fixes in `test_move` and idle `Protocol`

---

## 2.0.1

**AppImage and packaged runtime patch.**

### AppImage

* **AppStream** metadata (`io.github.alanjmrt94.kps.appdata.xml`) — `appstreamcli` validation OK
* Desktop entry with reverse-DNS id (`io.github.alanjmrt94.kps.desktop`)
* **`run-appimage`**: offers to install **libfuse2** with apt; `-y` option; fallback `APPIMAGE_EXTRACT_AND_RUN=1`

### Packaged runtime

* **`verify_bundled_runtime()`** — **in-process** import and uinput check via `importlib` (PyInstaller does not support `python -c`)
* Fixes: `Imports are not available in the packaged binary`

### CI

* **`build-appimage` job** on GitHub Actions (`.github/workflows/ci.yml`)
* Runs `build_appimage.sh`, smoke test with `APPIMAGE_EXTRACT_AND_RUN=1` and publishes artifact `kps-x86_64.AppImage` (14 days)

### Tests

* New bundled cases in `test_install.py`

---

## 2.0.0

**Major release — minimal dependencies, multi-platform packaging and icons.**

### Breaking changes (migration from v1.7.x)

* **Linux:** PyGObject (`python3-gi`) and pip `python-uinput` are no longer used. After updating:
  1. `./run --uninstall -y` (optional: cleans venv and kps apt packages)
  2. `./run` (reinstalls with 6 apt packages and a new venv without `--system-site-packages`)
  3. Log out if the `uinput` group changed
* If you keep an old `.venv` (with `--system-site-packages`), delete it and run `./scripts/install.sh`.
* D-Bus idle and uinput movement are **internal modules**; there is no need to install `gi` or compile anything.

### Linux — minimal apt (X11 and Wayland)

* Removed PyGObject, `python-uinput`, build-essential and `-dev` packages (~20 → **6** apt packages)
* apt packages: `python3`, `python3-pip`, `python3-venv`, `libglib2.0-bin`, `libx11-6`, `libxss1`
* D-Bus idle via `gdbus`/`busctl`/`dbus-send` (`utils/dbus_idle.py`)
* uinput movement via ctypes (`utils/uinput_device.py`)
* Standard venv (without `--system-site-packages`)
* Wayland: D-Bus Mutter / freedesktop / MATE (no functional change)
* X11: XScreenSaver fallback with `libx11-6` + `libxss1` (runtime)
* **`utils/idle.py`** simplified: delegates to `dbus_idle` and XScreenSaver; no `gi` imports
* **`utils/app.py`** — X11/Wayland detection from environment variables only (no Gdk)
* **`utils/keyboard_pulse.py`** — Linux Shift pulse via `uinput_device` (no `python-uinput`)

### Mouse movement and runtime

* **`run_move()`** runs movement **in-process** (dev and packaged); no longer launches subprocess `utils/move.py` (avoids `ModuleNotFoundError: utils`)
* **`utils/move.py`** — directly executable (`python utils/move.py`) with `sys.path` bootstrap
* **`is_bundled()`** (`utils/install.py`) — skips venv, autoinstall and pip verify in PyInstaller/AppImage binaries
* **Daemon** (`utils/daemon.py`) — in packaged mode re-executes the binary, not `kps.py`

### Uninstall

* `./scripts/install.sh --uninstall` — preview, confirmation and removal of `.venv` + kps apt packages
* `./run --uninstall` — delegates to `install.sh --uninstall`
* `-y` / `--yes` option to skip confirmation
* Does **not** remove `python3`, the udev rule or revert the `uinput` group

### Packaging (end user)

* **Windows:** `scripts/build_windows.bat` + `scripts/kps.spec` → `dist/kps.exe`
* **macOS:** `scripts/build_macos.sh` + `scripts/kps-macos.spec` → `dist/kps.app`
* **Linux:** `scripts/build_appimage.sh` + `scripts/kps-linux.spec` → `dist/kps-<arch>.AppImage`
* Specs versioned in the repo (`*.spec` in `scripts/`; exception in `.gitignore`)
* **`./run-appimage`** launcher (from the repo root)
* Builds exclude `gi` / PyGObject from the bundle

### Icons

* Suite in `assets/icons/` (ICO, ICNS, hicolor, tray, AppImage)
* Sources: `assets/image_base.png`, `assets/image_base.icns` (optional)
* Scripts: `scripts/generate_icons.sh`, `scripts/verify_icons.sh`, `scripts/generate_icons.py`
* **`utils/icons.py`** — icon paths in dev and packaged; `--tray` tray and PyInstaller data
* **`utils/tray.py`** — loads icon from `assets/icons/kps-tray.png`

### CI and quality

* **`test-linux` job**: removed PyGObject apt step; idle tests via `dbus_idle` mocks
* **211 tests** (1 skipped), coverage ~98% (CI threshold ≥ 95%)
* New: `test_dbus_idle.py`, `test_uinput_device.py`, `test_icons.py`
* Updated: `test_idle.py`, `test_install.py`, `test_runner.py`, `test_move.py`, `test_daemon.py`, …

### Other

* **`.gitignore`**: `build/appimage/`, `build/tools/`, `assets/icons/build/`, `*.AppImage`
* Pending plan: `.cursor/plans/kps_pending.plan.md`

---

## 1.7.2

**CI and mypy patch (post v1.7.1).**

### CI

* **GitHub Actions** updated to `actions/checkout@v6` and `actions/setup-python@v6` (**Node.js 24** runtime; no Node 20 deprecation warning)

### mypy

* Fixes the 5 errors from the CI `mypy` job:
  * `utils/app.py` — explicit `bool` return and `str` in Gdk class name
  * `utils/config_file.py` — `cast` after `tomllib.loads`
  * `utils/hotkey.py` — `ctypes.windll` on Windows (`type: ignore[attr-defined]`)
  * `utils/idle.py` — `_MonitorApi` protocol for cross-platform `Monitor`
* **mypy** job becomes **blocking** (`continue-on-error` removed)

---

## 1.7.1

**Documentation and CI patch (post v1.7.0).**

### CI and quality

* **Pylint in CI** extended to `tests/*.py` (previously only `kps.py` and `utils/`)
* **178 tests** (1 skipped), **100%** coverage on `utils/` + `kps` + `tests/` covered by the suite
* `.pylintrc`: `init-hook` to resolve `pytest` without activating the venv by hand
* Pre-commit aligned: pylint on `kps`, `utils` and `tests`

### Documentation

* README and plan updated to the real post-v1.7 state (metrics, pending items, §8)

---

## 1.7.0

**Post-plan: distribution, advanced UX and expanded coverage.**

### New features

* **`--keyboard`** / `keyboard_pulse` in TOML — Shift pulse in addition to the mouse; **off by default**
* **`--tray`** / `tray` in TOML — tray icon (`pip install "kps[gui]"`: pystray + Pillow)
* **F1–F12 hotkey** on Linux/macOS via `pynput` (previously Windows only)
* **MATE D-Bus** — `org.mate.ScreenSaver` in the idle chain (Wayland/X11 MATE)
* **systemd user** — `scripts/kps-user.service` + `scripts/install-systemd.sh`
* **PyInstaller** — `scripts/kps.spec` + `scripts/build_windows.bat`

### Quality

* **178 tests** (1 skipped), **100%** coverage (CI threshold ≥ 95%)
* Tests: hotkey, keyboard pulse, tray, MATE idle, multi-cycle timelapse (`-t` in long sessions)
* Gradual **mypy** in `pyproject.toml` + non-blocking CI job
* **pynput** dependency in Linux/Windows/macOS requirements

### New modules

* `utils/keyboard_pulse.py`, `utils/hotkey.py`, `utils/tray.py`

---

## 1.6.2

**Cross-platform CI and full coverage (patch on 1.6.1).**

### GitHub Actions

* **`test-linux`** (Python 3.10, 3.11, 3.12): apt + `PyGObject` step for `utils/idle.py` tests on the runner
* **`test-windows`**: Unix-only imports removed from module startup
* Fixes collection failures from `gi`, `uinput` and `StrEnum` on the full matrix

### Code

* **`StrEnum` on Python 3.10** — polyfill in `utils/const.py` (stdlib since 3.11)
* **`grp` Linux only** — deferred import in `is_in_uinput_group()` (Windows on CI)
* **lazy `uinput`** — import inside `move_once()` (collectors without pip `python-uinput`)

### Tests and coverage

* **152 tests** (1 skipped), coverage **~100%** on local 3.12; CI threshold **≥ 95%** (3.10 ~99% due to 3.11+ only branches)
* CI adjustments: `grp`/`uinput` mock on collectors; GObject deps on `test-linux`
* Coverage at 100% — previously uncovered branches:
  * `test_const.py` — `StrEnum` polyfill (simulates Python 3.10)
  * `test_install.py` — missing `grp`, `verify_imports` without stderr, `verify_uinput_device` without hint
  * `test_runner.py` — loop exit with shutdown already requested
  * `test_shutdown.py` — no `SIGUSR1`, `F13` key, Windows non-hotkey message
  * `test_idle.py` — alias `Monitor = DesktopIdleMonitor()` (reload as win32)
  * `test_move.py` — `move_once()` with mocked `uinput`
* `pyproject.toml`: `--cov-fail-under=95` on Linux; `test-windows` uses `--cov-fail-under=0` (GObject block of `idle.py` not loadable on win32)
* Portable tests: paths with `as_posix()`, mocked `project_root`, `grp` module injected in `sys.modules`

---

## 1.6.1

**Tests, coverage and pre-release validation (patch on 1.6.0).**

### Tests and coverage

* Expanded suite: **144 tests** (previously 51), **1 skipped**
* Coverage **~99%** on `utils/` + `kps` (CI threshold: **≥ 95%**)
* New/renewed: `tests/test_kps.py`, coverage of `install`, `idle`, `shutdown`, `daemon`, `move_*.py` entrypoints
* `pyproject.toml`: `--cov=kps`, without omitting platform modules; `fail-under=95`

### CI / lint

* **GitHub Actions** verified remotely (push/PR): `lint`, `test-linux` 3.10–3.12, `test-windows`
* **`.pylintrc`**: `ignored-modules=gi,gi.repository` (PyGObject is a system dep, not of the CI venv); `Autoinstall` alias in `good-names`

### Install validation

* **Clean Ubuntu (VM)**: `./run` from scratch without hacks — `install.sh`, venv, imports and startup OK

---

## 1.6.0

**Quality and distribution (Phase 5).**

### Tests

* **`tests/`** suite with pytest (51 tests, coverage ≥ 60% on `utils/`)
* `tests/test_cli.py`, `test_config_file.py`, `test_install.py`, `test_idle.py`, `test_move.py`, `test_runner.py`, …

### Packaging

* **`pyproject.toml`** — metadata, `pip install .`, entry point **`kps = kps:main`**
* Dev dependencies: `pip install ".[dev]"` (pytest, pytest-cov, pylint)

### CI/CD

* **`.github/workflows/ci.yml`** — jobs `lint`, `test-linux` (3.10–3.12), `test-windows`
* **`.pre-commit-config.yaml`** — local pylint + pytest

### Other

* `utils/move_pyautogui.py` — lazy pyautogui import (Linux without extra dep)

---

## 1.5.0

**User experience (Phase 4).**

### Persistent configuration

* File **`~/.config/kps/config.toml`** (Linux) or **`%APPDATA%\kps\config.toml`** (Windows)
* Example in **`config.example.toml`**
* New **`utils/config_file.py`** — TOML load (`tomllib` 3.11+ or minimal reader on 3.10)
* **CLI takes priority** over the config file

### New CLI options

| Option | Description |
|--------|-------------|
| `-n` / `--dry-run` | Detect inactivity without moving the mouse |
| `-d` / `--daemon` | Run in the background |
| `--config PATH` | Alternate TOML config path |
| `--log-file PATH` | Also write logs to a file |
| `--pid-file PATH` | Save PID (useful with `--daemon`) |
| `--hotkey KEY` | Quit with a key (Windows: F1–F12) |

### Graceful shutdown

* **SIGINT**, **SIGTERM** and **SIGUSR1** signals (Linux/macOS daemon)
* Interruptible loop between polls (`utils/shutdown.py`)
* Exit message with the shutdown reason

### Daemon

* **`utils/daemon.py`** — re-executes in the background (internal `--foreground`)
* Linux: `kill -TERM PID` or `kill -USR1 PID`

---

## 1.4.1

**Quieter logging and startup** — validated on Ubuntu MATE / Xfce (X11 + XScreenSaver).

### Install (`scripts/install.sh`)

* `pip install -q` — no *Requirement already satisfied* listing
* Post-install check aligned with runtime: **Gio** + **uinput** only (no Gtk/Gdk)
* Fixed launcher message: `./run` (previously `.run`)

### Startup (`utils/install.py`)

* No duplicate import check after `./run` (install.sh already verifies; kps checks silently)
* uinput: success messages suppressed on normal startup; errors remain visible

### Idle and loop

* D-Bus fallback (ScreenSaver, Mutter) moves to **DEBUG** — expected on MATE/Xfce
* One **INFO** line when choosing backend: `Monitor idle: XScreenSaver (X11)` (or D-Bus on GNOME)
* Internal monitor `Set interval` → DEBUG
* **Activity detected** in the loop → DEBUG; INFO only for mouse movements
* Full detail with `-v`

---

## 1.4.0

**Cross-platform support (Phase 3).**

### Linux (3.1)

* Idle detection via **Gio/D-Bus** without requiring GTK4/Gdk on import
* Wayland detected with `XDG_SESSION_TYPE` (no Gdk)
* Fallback: `org.freedesktop.ScreenSaver` → `org.gnome.Mutter.IdleMonitor` → XScreenSaver (X11 only)
* Linux post-install check: `Gio` + `uinput` only (not Gtk/Gdk)

### Windows (3.2)

* New **`utils/move_win.py`** — cursor movement with pyautogui
* Removed dependency on `utils/move.bat` (missing)
* **`utils/runner.py`** unifies move execution per platform via venv

### macOS (3.3)

* New **`utils/move_mac.py`** — movement with pyautogui
* **`MacIdleMonitor`** — idle time via Quartz (`CGEventSourceSecondsSinceLastEventType`)
* Lightweight desktop monitor without PyGObject on Windows/macOS

### Other

* **`utils/app.py`** — Wayland/X11 detection with fallback without Gdk
* Per-OS move constants in `utils/const.py` (`MOVE_SCRIPT_LINUX/WINDOWS/MACOS`)

### Documentation

* **Compatibility table** in README: Python, Linux distros, desktops (GNOME, MATE, KDE, Xfce…), X11/Wayland and idle backends
* `scripts/README.md`: additional Linux environments and requirements per graphical session

---

## 1.3.1

**Architectural refactor (Phase 2).**

* Remove `utils/sleepy.py` (unused legacy code)
* Centralize constants in `utils/const.py` (`DEFAULT_AWAY_TIME`, `DEFAULT_POLL_INTERVAL`, move paths)
* New `utils/cli.py` — argparse, `KpsConfig`, logging (`-v` / `-q`), CLI `-p` / `--poll`
* New `utils/runner.py` — inactivity loop and `run_move()`
* `kps.py` reduced to a minimal entrypoint
* User messages in Spanish via logging

---

## 1.3.0

**Fix Linux install on Ubuntu 24.04+** — venv, PyGObject and apt.

### Summary

* Linux venv with `--system-site-packages` (PyGObject/pycairo from apt, pip does not compile)
* Automatic `.venv` recreation if it does not include system packages
* apt dependencies corrected for GIRepository 2.0 (`libgirepository-2.0-dev`)
* More robust apt check (`gir1.2-glib-2.0` instead of `gir1.2-gio-2.0`)
* Pip on Linux: `python-uinput` only (+ wheel/setuptools)

### Changes in `scripts/install.sh`

* Use `.venv/bin/python3` explicitly (Debian does not always expose `python` in the venv)
* Detect incompatible venv and recreate it without manual intervention
* `is_pkg_satisfied()` / `apt_pkg_exists()` — avoids false “1 package missing” without installing anything
* Added apt packages: `libgirepository-2.0-dev`, `gir1.2-girepository-2.0-dev`

### Changes in `scripts/requirements.txt` (Linux)

* Removed `PyGObject` and `pycairo` from pip (provided by `python3-gi` / `python3-gi-cairo`)

### `utils/install.py`

* `ensure_venv()` aligned with `--system-site-packages` on Linux
* Automatic venv recreation if `system-site-packages` is missing

---

## 1.2.0

**Fix installation and startup flow** — Phase 0 + Phase 1 completed.

### Summary

* Cross-platform install with dedicated scripts and launchers (`run`, `run.bat`, `run-macos`)
* Single virtual environment (`.venv`) with pip dependencies from PyPI
* `kps.py` startup without a sudo password at runtime
* uinput configured via udev + `uinput` group (sudo only in `install.sh`)
* Automatic environment check before the main loop

---

### Phase 0 — Consolidation

* Refactor of `kps.py`: type hints, constants (`AWAY_TIME`, `POLL_INTERVAL`), better structure
* Restore empty `utils/__init__.py` as a Python package marker
* Normalize permissions: `644` on code/docs; `755` only on executable scripts
* Migrate backlog from `_NOTES.MD` to the development plan (§11) and delete the loose file
* `python-uinput` installed exclusively via **pip/PyPI** (no vendored lib in `libs/`)
* Cross-platform launchers at the project root

### Install and launchers

* **`scripts/install.sh`** (Debian/Ubuntu):
  * Installs apt packages **only if missing**
  * Creates `.venv` with `python3 -m venv .venv`
  * Activates the environment with `source .venv/bin/activate`
  * Installs pip deps from `scripts/requirements.txt`
  * Configures uinput: kernel module, udev rule, `uinput` group
  * Verifies imports (`gi`, `Gdk`, `Gio`, `uinput`)
* **`scripts/install.bat`** (Windows) and **`scripts/install-macos.sh`** (macOS): venv → activate → pip
* **`scripts/requirements-windows.txt`** and **`scripts/requirements-macos.txt`**
* **`scripts/udev-rules/40-uinput.rules`** — `0660` permissions for the `uinput` group
* Launchers: **`run`** (Linux), **`run.bat`** (Windows), **`run-macos`** (macOS)

---

### Phase 1 — Install and startup

#### `utils/install.py` (rewritten)

* `detect_os()` — linux / windows / macos
* `run_platform_install()` — delegates to the OS install script
* `ensure_venv()` — creates `.venv` once (fixes recreating venv per package)
* `install_pip_deps()` — pip fallback from Python
* `verify_imports()` — checks deps in the venv per platform
* `verify_setup()` — venv + imports + uinput on Linux
* `verify_uinput_device()` — real `/dev/uinput` test without sudo
* `is_in_uinput_group()` / `describe_uinput_issue()` — diagnosis and re-login messages
* `ensure_venv_runtime()` — re-executes kps with the venv Python
* `setup_environment()` — orchestrates install + verify + venv runtime
* `autoinstall()` / alias `Autoinstall` — public install API

#### `kps.py` (new flow)

```
CLI → setup_environment() → move_mouse()
```

* Removed `getpass`, `sudo` and `echo {pwd} | sudo -S` from runtime
* Late `Monitor` import (PyGObject only after activating the venv)
* `run_move()` uses `.venv/bin/python3 utils/move.py` (no sudo)
* Movement errors caught with a stderr message

#### `utils/move.py`

* Clear errors (`PermissionError`, `OSError`) with instructions in Spanish
* Exit codes for subprocess use

#### Security

* No passwords in the shell or in the mouse-move loop
* `sudo` elevation **only** in `scripts/install.sh` (one-time setup, interactive prompt)

#### Documentation

* `README.md` — quick start, script table, uinput permissions without sudo, re-login
* `scripts/README.md` — per-platform install flow and post-install check

---

### Changes versus 1.1.6

| Before (1.1.6) | Now (1.2.0) |
|---------------|---------------|
| `utils/install.py` recreated `.venv` on every pip package | single venv; install delegated to scripts |
| `Autoinstall()` after sudo at start | `setup_environment()` before the loop |
| sudo password on every mouse move | uinput via `uinput` group, no sudo at runtime |
| `python3 kps.py` with system Python | automatic re-exec with the venv Python |
| README: "Pure Python, no C modules" | real deps documented (PyGObject, uinput, etc.) |
| No launchers | `run`, `run.bat`, `run-macos` |

### Migration from 1.1.6

1. Clone/update the repo
2. Run `./scripts/install.sh` (or `./run`)
3. **Log out and back in** (`uinput` group)
4. Verify: `groups` includes `uinput`; `ls -l /dev/uinput` shows `crw-rw---- root uinput`
5. Run `./run` or `.venv/bin/python3 kps.py`

### Known limitations (1.2.0)

* Resolved in **1.4.0**: Windows (`move_win.py`) and macOS (`move_mac.py` + Quartz idle)
* Legacy `utils/install.py` in 1.1.6 replaced; use scripts + `setup_environment()`
* Test on clean Ubuntu (VM) — validated in **v1.6.1**

---

## 1.1.6

* Auto install dependencies depending on OS platform and py version
* Add version utilities
* Fix strings and typos
* Show kps version
* Fix const enums
* Fix .venv location

## 1.1.0

* Auto install dependencies on Linux
* Fix user space detection
* Update time settings

## 1.0.0

*-* Initial release.
