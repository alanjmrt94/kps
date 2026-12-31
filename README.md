# kps

<small>[GitHub](https://github.com/alanjmrt94/kps) · [PyPI — `kps-idle`](https://pypi.org/project/kps-idle/) · [PPA — `ubuntu-tools`](https://launchpad.net/~alanjmrt94/+archive/ubuntu/ubuntu-tools) · [Releases](https://github.com/alanjmrt94/kps/releases) · <a href="README-es.md"><img src="https://flagcdn.com/w20/ar.png" width="20" alt="Leer versión en Español" /> Leer en Español</a></small>

Keep moving the cursor if you are away to avoid inactivity.

## Features

* Supports **Windows**, **Linux** and **macOS**.
* On Linux, supports both **X11** and **Wayland**.
* **Installs dependencies** via platform scripts and a virtualenv. First run does not call sudo.
* Requires **Python 3.10+**.
* Scheduled **profiles**, tray status, mouse/keyboard/`both`/`inhibit` pulse, `kps doctor`, and AppImage autostart.

The program runs in the background. After idle time it can move the mouse, pulse a key, do both, or only inhibit OS sleep.

## Pulse modes

| Mode | CLI | Effect |
|------|-----|--------|
| `mouse` | (default) | Move the cursor |
| `keyboard` | `--keyboard-only` | Shift pulse only |
| `both` | `--keyboard` | Mouse and keyboard together |
| `inhibit` | `--inhibit-only` | Keep the OS awake (`systemd-inhibit` / `caffeinate` / `SetThreadExecutionState`); no input faking |

Profiles (`work`, `night`, …) live in `config.toml` under `[profiles.name]` with `pulse` and `start`/`end`. Outside the window, kps is **paused** (tray) and releases inhibit.

Tray tooltip: **active** / **away** / **paused**. Commands: `kps doctor`, `kps autostart enable|disable|status`.

UI language: Spanish and English. Default is `auto` (system locale). Override with `--lang auto|es|en`, `lang` in `config.toml`, or `KPS_LANG` / `UI_LANG`.

## Latest changes

**v2.3.8** — English catalog descriptions with Spanish complements; bilingual release notes. Not published yet. Latest published: **v2.3.7** on [GitHub Releases](https://github.com/alanjmrt94/kps/releases/tag/v2.3.7) and PPA **`kps-idle` 2.3.7-1**. PyPI remains **2.3.6**.

**PPA `kps-idle`** — published on [ubuntu-tools](https://launchpad.net/~alanjmrt94/+archive/ubuntu/ubuntu-tools) (`2.3.7-1`, jammy / noble / resolute / stonking). Install with `sudo apt install kps-idle`.

**PyPI** — `pip install kps-idle==2.3.6` (CLI command: `kps`).

Release **v2.3.8** — English catalog text with Spanish complements; `CHANGES.md` in English and `CHANGES-es.md` in Spanish. Not published yet.

Release **v2.3.7** — config read without following a symlink; CI `setup-python` and `upload-artifact` pinned to SHAs. CI AppImage artifacts are **unsigned**. The signed AppImage is on the GitHub Release.

Release **v2.3.6** — P2 hygiene: PID/log without following symlinks; udev rule `99-kps-uinput.rules`; pinned SHA256 for AppImage tools; autostart quoting; default idle **30 s**.

Release **v2.3.5** — UI language `auto|es|en`; first run asks you to install deps by hand; uninstall keeps `libx11-6` / `libxss1`; PPA series include `stonking`; CI permissions and pylint stay at 10.00.

Release **v2.2.1** — after `apt install`, autostart prefers `/usr/bin/kps` and the tray icon is read from `/usr/share/kps-idle/icons`. Docs cover PPA install and the `uinput` group.

Release **v2.2.0** — inhibit-only:

* `--inhibit-only` / `--pulse inhibit` keeps the OS awake (no mouse/keyboard)
* Linux `systemd-inhibit`, macOS `caffeinate`, Windows `SetThreadExecutionState`

Release **v2.1.0** — profiles, tray, doctor, autostart:

* `--pulse mouse|keyboard|both|inhibit`; tray: active / away / paused
* `kps doctor` and `kps autostart enable` (AppImage via `$APPIMAGE`)

Release **v2.0.7** — AppImage for Ubuntu 18.04–26.04:

* Built against glibc 2.27 (Docker Ubuntu 18.04); static runtime (no `libfuse2`)
* AppImageUpdate (`.zsync`); tray by default; a single 128×128 icon

Release **v2.0.6** — AppImageHub catalog:

* A single `kps.png` at 128×128 inside the AppImage (no PyInstaller duplicate)

Release **v2.0.5** — PyPI `kps-idle`:

* PyPI package renamed to **`kps-idle`** (`pip install kps-idle`; CLI command `kps`)
* **`release.sh`**: artifacts and PyPI URL from `pyproject.toml`; explicit error if twine fails

Release **v2.0.4** — Windows CI and validation:

* Stable **`test-windows`** job (`linux_uinput_modules`, bundled paths via `Path.resolve()`)
* **Windows 10/11** verified manually (`kps.exe`, idle, movement)

Release **v2.0.2** — code quality:

* Docstrings in tests, `idle.py`, and `generate_icons.py`
* **`lint.sh`**: autopep8 plus pylint comment repair; pylint 10/10
* uinput tests compatible with Windows CI (`importlib`)

Release **v2.0.1** — AppImage patch:

* **AppStream** metadata in the AppImage (validated by `appimagetool`)
* **`run-appimage`**: prompts to install `libfuse2`; fallback without FUSE
* **CI:** `build-appimage` job on GitHub Actions (`kps-x86_64.AppImage` artifact, **unsigned**)

Release **v2.0.0** — minimal deps, packaging, and icons:

* **Linux:** 6 apt packages (no PyGObject or `python-uinput`); D-Bus via `gdbus`/`busctl`; uinput via ctypes
* **Packaging:** `dist/kps.exe` (Win), `dist/kps.app` (macOS), `dist/kps-*.AppImage` (Linux); `./run-appimage`
* **Icons:** suite under `assets/icons/` from `image_base.png` / `image_base.icns`; tray `--tray`
* **Uninstall:** `./run --uninstall` or `./scripts/install.sh --uninstall`. Uninstall does **not** remove the user from the `uinput` group or delete the udev rule (`uinput` is keyboard/mouse injection).
* **In-process movement** — no subprocess; fixes Linux import failures

**Migrating from v1.7.x (Linux):** `./run --uninstall -y` (optional) then `./run`. Delete an old `.venv` if it used `--system-site-packages`. See [CHANGES.md](CHANGES.md#200).

Release **v1.7.2** — CI and mypy patch; Wayland + GNOME verified (Ubuntu 26.04).

Release **v1.7.0** — tray, systemd, optional keyboard, Unix hotkey, Windows PyInstaller.

See [CHANGES.md](CHANGES.md) for full release notes. Spanish notes: [CHANGES-es.md](CHANGES-es.md).

## Compatibility

Tested or expected versions depending on the idle backend and mouse movement.

### Python

| Version | Status |
|---------|--------|
| 3.10 – 3.12 | Supported (primary target; Ubuntu 24.04) |
| 3.8 – 3.9 | Likely; not verified in CI |
| older than 3.8 | Not supported |

### Linux

**Distros with an install script:** Debian/Ubuntu (`scripts/install.sh`). Other distros: install `python3`, `libglib2.0-bin`, `libx11-6`, `libxss1`, uinput permissions, and `pip install pynput` yourself.

**Note:** kps **does not use GTK or PyGObject**. On Linux, idle is via **D-Bus** (`gdbus`/`busctl`) and, on X11, **XScreenSaver** (`libXss`). Mouse movement uses `/dev/uinput` (ctypes, no `python-uinput`).

| Desktop / environment | Typical session | Idle detection | Mouse movement |
|----------------------|-----------------|----------------|----------------|
| **GNOME** (Ubuntu, Fedora…) | Wayland | D-Bus `org.gnome.Mutter.IdleMonitor` (or freedesktop) — **tested on Ubuntu 26.04** | uinput |
| **GNOME** | X11 | D-Bus → XScreenSaver fallback | uinput |
| **Ubuntu MATE**, **Xfce**, **LXQt**, **Cinnamon** | X11 | XScreenSaver (`libXss`) | uinput |
| **KDE Plasma** | X11 | D-Bus freedesktop or XScreenSaver | uinput |
| **KDE Plasma** | Wayland | D-Bus freedesktop (if the compositor exposes it) | uinput |
| **i3**, **Openbox**, minimal WMs | X11 | XScreenSaver | uinput |

**Wayland without D-Bus idle** (e.g. experimental MATE on Wayland, some compositors): the monitor may be unavailable; use an **X11** session or a DE that exposes idle over D-Bus.

**Check on your machine:**

```bash
echo "$XDG_SESSION_TYPE"    # x11 or wayland
./run -v                    # logs which idle backend was chosen
```

### Windows

| Version | Idle detection | Movement |
|---------|----------------|----------|
| Windows 10 | `GetLastInputInfo` (WinAPI) | pyautogui |
| Windows 11 | Same | pyautogui |

Requirement: Python 3 on PATH (`python`).

### macOS

| Version | Idle detection | Movement |
|---------|----------------|----------|
| macOS 12+ (Monterey and later) | Quartz `CGEventSourceSecondsSinceLastEventType` | pyautogui |

Requirement: `python3`; **Accessibility** permission may be required for pyautogui (Settings → Privacy).

### Summary by platform

| Platform | Tested / target | Known limitations |
|----------|-----------------|-------------------|
| Ubuntu 22.04 / 24.04 / **26.04** + GNOME (Wayland) | **Yes** — Mutter D-Bus idle + uinput | Re-login after install (`uinput` group) |
| Ubuntu MATE (GTK3, X11) | Yes — XScreenSaver + uinput (v1.4.1) | MATE Wayland not verified |
| Windows 10/11 | **Yes** — WinAPI idle + pyautogui + `kps.exe` | F1–F12 hotkey on Windows only |
| macOS 12+ | Implemented | Accessibility; see [Open tasks](#open-tasks) |

## Quick start

### Linux (Debian/Ubuntu) — PPA (recommended)

PPA: **[ppa:alanjmrt94/ubuntu-tools](https://launchpad.net/~alanjmrt94/+archive/ubuntu/ubuntu-tools)** — package `kps-idle` **2.3.7-1**.

```bash
sudo add-apt-repository ppa:alanjmrt94/ubuntu-tools
sudo apt update
sudo apt install kps-idle
sudo usermod -aG uinput "$USER"
```

Log out and back in (for the `uinput` group). Then:

```bash
kps
kps --tray
kps doctor
```

Tray (`--tray`): on Ubuntu 24.04+ `python3-pystray` is pulled in via Recommends. On 22.04 it may be missing; the rest of the app still works.

PPA series: jammy (22.04), noble (24.04), resolute (26.04), stonking (26.10).

### Linux — development / without PPA

```bash
git clone https://github.com/alanjmrt94/kps
cd kps
./run
```

Venv only: `./scripts/install.sh`.

### Windows

Double-click or from CMD/PowerShell:

    run.bat

Install only:

    scripts\install.bat

### macOS

    ./run-macos

Install only:

    ./scripts/install-macos.sh

## Manual usage

After `apt install kps-idle` (or from source with the venv):

    kps
    # or: python3 kps.py

Use `-h` for options. Examples:

    kps -t 10
    kps -p 3 -v
    kps -q
    kps -n -t 5          # dry-run: probe idle without moving the mouse
    kps -d --pid-file "$XDG_RUNTIME_DIR/kps.pid"   # background (Linux)
    kps --keyboard-only  # Shift only, no cursor movement
    kps --keyboard       # mouse and keyboard in parallel
    kps --inhibit-only   # OS idle/sleep inhibit only
    kps --profile work
    kps doctor
    kps autostart enable

### Config file

Copy `config.example.toml` to `~/.config/kps/config.toml` (Linux) or `%APPDATA%\kps\config.toml` (Windows).
The CLI overrides the file. Example profiles: `[profiles.work]`, `[profiles.night]`.

```toml
[kps]
pulse = "mouse"          # mouse | keyboard | both | inhibit
profile = "work"

[profiles.work]
pulse = "both"
start = "09:00"
end = "18:00"
```

    mkdir -p ~/.config/kps
    cp config.example.toml ~/.config/kps/config.toml

Autostart (Linux, useful with the AppImage):

    kps autostart enable    # ~/.config/autostart + systemd --user
    kps autostart status
    kps autostart disable

Diagnose the environment (uinput, D-Bus idle, inhibit tool, AppImage signature):

    kps doctor

Stop the daemon on Linux:

    kill -USR1 "$(cat "$XDG_RUNTIME_DIR/kps.pid")"
    # or
    kill -TERM "$(cat "$XDG_RUNTIME_DIR/kps.pid")"

## Installation details

| Platform | Install script | pip requirements | Launcher |
|----------|----------------|------------------|----------|
| Linux | `scripts/install.sh` | `scripts/requirements.txt` | `run` |
| Windows | `scripts/install.bat` | `scripts/requirements-windows.txt` | `run.bat` |
| macOS | `scripts/install-macos.sh` | `scripts/requirements-macos.txt` | `run-macos` |

### Linux system packages (minimum)

`install.sh` installs **only if missing** (6 apt packages):

* `python3`, `python3-pip`, `python3-venv`
* `libglib2.0-bin` — D-Bus client (`gdbus`) for idle on Wayland/GNOME
* `libx11-6`, `libxss1` — XScreenSaver fallback on X11

It also configures `/dev/uinput` via udev (`scripts/udev-rules/99-kps-uinput.rules`). **No** PyGObject, build-essential, or `-dev` packages.

### PPA: Ubuntu Tools (maintainers)

PPA: **[ppa:alanjmrt94/ubuntu-tools](https://launchpad.net/~alanjmrt94/+archive/ubuntu/ubuntu-tools)** — package `kps-idle` **2.3.7-1** (2026-12-30). kps is multi-OS and lives outside the ubuntu-tools umbrella; the Ubuntu `.deb` uses the same PPA.

`setup.py` declares explicit metadata for Ubuntu 22.04 setuptools.
`make ppa-series` needs the maintainer helper `scripts/ppa-release-series.sh` (local, not in the public tree).

```bash
sudo apt install devscripts dput dh-python python3-all
export SHARED_KEYS=/path/to/_shared-keys   # optional (ubuntu-tools.env)

make ppa-series            # jammy noble resolute stonking: source + sign
make ppa-series-upload     # sign and dput
# or single series from changelog: make deb-src && make sign && make upload
```

Keep `VERSION` / `DEB_VERSION` in the `Makefile` aligned with `pyproject.toml` and `debian/changelog`. Builds: https://launchpad.net/~alanjmrt94/+archive/ubuntu/ubuntu-tools

### Packaging (end users, no Python install)

| Platform | Build | Output | Required icon |
|----------|-------|--------|---------------|
| Windows | `scripts\build_windows.bat` | `dist\kps.exe` | `assets/icons/kps.ico` |
| macOS | `bash scripts/build_macos.sh` | `dist/kps.app` | `assets/icons/kps.icns` |
| Linux | `./scripts/build_appimage.sh` | `dist/kps-*.AppImage` (+ `.zsync`) | `assets/icons/linux/kps.png` + `hicolor/` |

**Icon suite:** already under `assets/icons/`. Check with `./scripts/verify_icons.sh`.

**Development** (venv): `./run` · **AppImage** (no Python): `./run-appimage` or `./dist/kps-*.AppImage`

The AppImage is built on Ubuntu 18.04 (glibc 2.27) via Docker when the host is newer, covering Ubuntu 18.04–26.04. It includes a static runtime (no `libfuse2`) and, when published, a `.zsync` for AppImageUpdate.

**GPG signature:** the build signs the AppImage with the project key if it is in the local keyring (`KPS_GPG_KEY_ID`, default `73140C59FF3EBE5D`). To skip: `KPS_APPIMAGE_SIGN=0`. GitHub CI builds with signing off; those artifacts are **unsigned** and are not a signed release. `appimagetool` and the portable Python tarball are checked against a pinned SHA256.

```bash
# Verify a downloaded AppImage (do not set APPIMAGE_EXTRACT_AND_RUN)
./kps-x86_64.AppImage --appimage-signature

# Import the repo public key
gpg --import keys/kps-signing-key.asc
# Fingerprint: 5077A813F9AE818752168EA173140C59FF3EBE5D
# Key ID: 73140C59FF3EBE5D
# https://keys.openpgp.org
```

After `install.bat` / `install-macos.sh` / `install.sh`, run your platform build script. On macOS, **Accessibility** may be required for `pyautogui`. On Linux the AppImage still needs **gdbus** and **uinput** permissions on the host (see below).

### Python dependencies (pip)

**Linux** (`scripts/requirements.txt`):

* `pynput` (+ `wheel`, `setuptools`)
* D-Bus idle and uinput are **internal modules** (`utils/dbus_idle.py`, `utils/uinput_device.py`)

**Windows** (`scripts/requirements-windows.txt`):

* `pyautogui`, `pynput`

**macOS** (`scripts/requirements-macos.txt`):

* `pyautogui`, `pynput`, `pyobjc-framework-Quartz`

All Python packages are installed from **PyPI** into `.venv` at the project root (`pip install kps-idle` is also available; the command is still `kps`).

### Linux: uinput permissions (no sudo at runtime)

kps moves the cursor via `/dev/uinput`. **sudo is not used at runtime.**

With the PPA, `apt install kps-idle` installs the udev rule and creates the group; you still need:

    sudo usermod -aG uinput "$USER"
    # then log out and back in

From source:

1. Run `./scripts/install.sh`. `./run` does not auto-install or ask for sudo. The script:
   - loads the `uinput` kernel module
   - installs the udev rule in `/etc/udev/rules.d/99-kps-uinput.rules`
   - adds your user to the `uinput` group
2. **Log out and back in** (or reboot) so the group takes effect.
3. Verify access:

       ls -l /dev/uinput
       groups

   You should see the `uinput` group and `crw-rw----` permissions with group `uinput`.

4. On start, `kps.py` checks imports and opens uinput **without sudo**. If that fails, it prints the next step.

**udev rule** (`scripts/udev-rules/99-kps-uinput.rules`):

    SUBSYSTEM=="misc", KERNEL=="uinput", MODE="0660", GROUP="uinput"

## Development

Editable install with dev dependencies:

    pip install -e ".[dev]"

Tests and lint:

    pytest          # coverage ≥ 95% on Linux CI (~296 tests)
    pylint kps.py utils/*.py tests/*.py

GitHub CI runs the same checks on every push/PR to `main`: `lint`, `mypy`, `test-linux` (3.10–3.12), `test-windows`, and **`build-appimage`** (downloadable **unsigned** artifact).

Install as a global command (after `pip install .`):

    kps -h

## Project layout (install/run)

```
kps/
├── README.md              # English docs
├── README-es.md           # Spanish docs
├── CHANGES.md             # Release notes (English)
├── CHANGES-es.md          # Release notes (Spanish)
├── config.example.toml    # Sample profiles (work / night)
├── run                    # Linux: install + run
├── run-appimage           # Linux: run AppImage in dist/
├── run.bat                # Windows: install + run
├── run-macos              # macOS: install + run
├── kps.py                 # Main program
├── assets/
│   ├── image_base.png     # Icon source (PNG)
│   ├── image_base.icns    # Icon source (macOS, optional)
│   └── icons/             # Generated suite (ICO, ICNS, hicolor, tray)
├── scripts/
│   ├── install.sh         # Linux install / --uninstall
│   ├── install.bat        # Windows install
│   ├── install-macos.sh   # macOS install
│   ├── build_appimage.sh  # Linux AppImage
│   ├── build_macos.sh     # macOS .app
│   ├── build_windows.bat  # Windows .exe
│   ├── kps.spec           # PyInstaller Windows
│   ├── kps-macos.spec     # PyInstaller macOS
│   ├── kps-linux.spec     # PyInstaller Linux (AppImage)
│   ├── verify_icons.sh    # Verify icons before packaging
│   ├── requirements*.txt
│   └── udev-rules/
│       └── 99-kps-uinput.rules
├── keys/
│   └── kps-signing-key.asc  # GPG public key (AppImage / commits)
└── utils/                 # Core (cli, runner, inhibit, doctor, tray, …)
```

**v2.3.8** — English catalog and bilingual release notes. **v2.3.7** — symlink-safe config read. **v2.3.6** — P2 hygiene. **v2.3.5** — i18n, first-run without sudo, stonking, CI. **v2.2.1** — apt install paths. **v2.2.0** — `--inhibit-only`. **v2.1.0** — profiles, tray, doctor, autostart, bilingual docs.

## Open tasks

The project is **feature-complete** as of v2.3.8. These two items remain, but they are **not viable for now** (no Mac at hand / no Apple Developer Program):

* **macOS 12+ validation** — run `dist/kps.app` (or `./run-macos`): Quartz idle, pyautogui, and **Accessibility** (Settings → Privacy).
* **Apple notarization** of the `.app` (`codesign` / `notarytool`; Apple Developer account). The Linux AppImage is already GPG-signed at build time.

If you can do the macOS validation, please open a [pull request](https://github.com/alanjmrt94/kps/pulls) with what you tested (OS version, idle backend, movement, Accessibility) so we can mark it confirmed.

## Donations

If this tool helps you, you can support the work here:

[https://cafecito.app/alanjmrt94](https://cafecito.app/alanjmrt94)

## Older releases

Release v1.1.6:

* Auto install dependencies depending on OS platform and Python version
* Add version utilities
* Fix strings and typos
* Show kps version
