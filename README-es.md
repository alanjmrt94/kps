# kps

<small>[GitHub](https://github.com/alanjmrt94/kps) · [PyPI — `kps-idle`](https://pypi.org/project/kps-idle/) · [PPA — `ubuntu-tools`](https://launchpad.net/~alanjmrt94/+archive/ubuntu/ubuntu-tools) · [Releases](https://github.com/alanjmrt94/kps/releases) · <a href="README.md"><img src="https://flagcdn.com/w20/us.png" width="20" alt="Read in English" /> Read in English</a></small>

Mantiene el cursor en movimiento si estás ausente para evitar inactividad.

## Características

* Soporta **Windows**, **Linux** y **macOS**.
* En Linux, **X11** y **Wayland**.
* **Instala dependencias** con scripts de plataforma y un virtualenv.
* Requiere **Python 3.10+**.
* **Perfiles** con horario, estado en bandeja, pulso ratón/teclado/`both`/`inhibit`, `kps doctor` y autostart del AppImage.

El programa corre en segundo plano. Tras inactividad puede mover el ratón, pulsar una tecla, hacer ambas cosas, o solo inhibir el sleep del SO.

Idioma de la UI: español e inglés. Por defecto `auto` (locale del sistema). Forzar con `--lang auto|es|en`, `lang` en `config.toml`, o `KPS_LANG` / `UI_LANG`.

## Modos de pulso

| Modo | CLI | Efecto |
|------|-----|--------|
| `mouse` | (por defecto) | Mueve el cursor |
| `keyboard` | `--keyboard-only` | Solo pulso de Shift |
| `both` | `--keyboard` | Ratón y teclado a la vez |
| `inhibit` | `--inhibit-only` | El SO no duerme (`systemd-inhibit` / `caffeinate` / `SetThreadExecutionState`); sin fingir entrada |

Los perfiles (`work`, `night`, …) van en `config.toml` en `[profiles.nombre]` con `pulse` y `start`/`end`. Fuera de horario kps queda **pausado** (bandeja) y suelta la inhibición.

Bandeja: **activo** / **ausente** / **pausado**. Comandos: `kps doctor`, `kps autostart enable|disable|status`.

## Últimos cambios

**v2.3.8** — descripciones de catálogo en inglés con complemento en español; notas de versión bilingües. Todavía no publicado. Última publicada: **v2.3.7** en [GitHub Releases](https://github.com/alanjmrt94/kps/releases/tag/v2.3.7) y PPA **`kps-idle` 2.3.7-1**. PyPI sigue en **2.3.6**.

**PPA `kps-idle`** — publicado en [ubuntu-tools](https://launchpad.net/~alanjmrt94/+archive/ubuntu/ubuntu-tools) (`2.3.7-1`, jammy / noble / resolute / stonking). Instalación: `sudo apt install kps-idle`.

**PyPI** — `pip install kps-idle==2.3.6` (comando CLI: `kps`).

Release **v2.3.8** — texto de catálogo en inglés con complemento en español; `CHANGES.md` en inglés y `CHANGES-es.md` en español. Todavía no publicado.

Release **v2.3.7** — lectura de config sin seguir un symlink; `setup-python` y `upload-artifact` pineados a SHA. Los artefactos AppImage de CI van **sin firma**. El AppImage firmado está en el GitHub Release.

Release **v2.3.6** — higiene P2: PID/log sin seguir symlinks; regla udev `99-kps-uinput.rules`; SHA256 pineado de tools AppImage; quoting de autostart; idle por defecto **30 s**.

Release **v2.3.5** — idioma de UI `auto|es|en`; el primer arranque pide instalar deps a mano; el uninstall deja `libx11-6` / `libxss1`; series PPA con `stonking`; CI con permisos mínimos y pylint en 10.00.

Release **v2.2.1** — tras `apt install`, el autostart prioriza `/usr/bin/kps` y el icono de bandeja sale de `/usr/share/kps-idle/icons`. Docs de instalación PPA y grupo `uinput`.

Release **v2.2.0** — solo inhibir idle/sleep:

* `--inhibit-only` / `--pulse inhibit`: el SO no duerme (sin ratón ni teclado)
* Linux `systemd-inhibit`, macOS `caffeinate`, Windows `SetThreadExecutionState`

Release **v2.1.0** — perfiles, bandeja, doctor, autostart:

* `--pulse mouse|keyboard|both|inhibit`; bandeja: activo / ausente / pausado
* `kps doctor` y `kps autostart enable` (AppImage vía `$APPIMAGE`)

Release **v2.0.7** — AppImage para Ubuntu 18.04–26.04:

* Build en glibc 2.27 (Docker Ubuntu 18.04); runtime estático (sin `libfuse2`)
* AppImageUpdate (`.zsync`); bandeja por defecto; un solo icono 128×128

Release **v2.0.6** — AppImage para AppImageHub:

* Un solo `kps.png` de 128×128 dentro del AppImage (sin la copia del bundle PyInstaller)

Release **v2.0.5** — PyPI `kps-idle`:

* Paquete PyPI renombrado a **`kps-idle`** (`pip install kps-idle`; comando CLI `kps`)
* **`release.sh`**: artefactos y URL PyPI según `pyproject.toml`; error explícito si twine falla

Release **v2.0.4** — Windows CI y validación:

* Job **`test-windows`** estable (`linux_uinput_modules`, rutas bundled con `Path.resolve()`)
* **Windows 10/11** validado manualmente (`kps.exe`, idle, movimiento)

Release **v2.0.2** — calidad de código:

* Docstrings en tests, `idle.py` y `generate_icons.py`
* **`lint.sh`**: autopep8 + reparación de comentarios pylint; pylint 10/10
* Tests uinput compatibles con CI Windows (`importlib`)

Release **v2.0.1** — parche AppImage:

* **AppStream** en AppImage (metadatos validados por `appimagetool`)
* **`run-appimage`**: pregunta por instalar `libfuse2`; fallback sin FUSE
* **CI:** job `build-appimage` en GitHub Actions (artefacto `kps-x86_64.AppImage` **sin firma**)

Release **v2.0.0** — dependencias mínimas, empaquetado e iconos:

* **Linux:** 6 paquetes apt (sin PyGObject ni `python-uinput`); D-Bus vía `gdbus`/`busctl`; uinput vía ctypes
* **Empaquetado:** `dist/kps.exe` (Win), `dist/kps.app` (macOS), `dist/kps-*.AppImage` (Linux); `./run-appimage`
* **Iconos:** suite en `assets/icons/` desde `image_base.png` / `image_base.icns`; bandeja `--tray`
* **Desinstalar:** `./run --uninstall` o `./scripts/install.sh --uninstall`. El uninstall **no** saca al usuario del grupo `uinput` ni borra la regla udev (`uinput` es inyección de teclado/mouse).
* **Movimiento in-process** — sin subprocess; corrige fallos de import en Linux

**Migración desde v1.7.x (Linux):** `./run --uninstall -y` (opcional) y luego `./run`. Borra un `.venv` antiguo si usaba `--system-site-packages`. Ver [CHANGES-es.md](CHANGES-es.md#200).

Release **v1.7.2** — parche CI y mypy; Wayland + GNOME validado (Ubuntu 26.04).

Release **v1.7.0** — tray, systemd, teclado opcional, hotkey Unix, PyInstaller Windows.

Notas completas: [CHANGES-es.md](CHANGES-es.md). Inglés: [CHANGES.md](CHANGES.md).

## Compatibilidad

Versiones y entornos probados o esperados según el backend de inactividad y movimiento del ratón.

### Python

| Versión | Estado |
|---------|--------|
| 3.10 – 3.12 | Compatible (objetivo principal; Ubuntu 24.04) |
| 3.8 – 3.9 | Probable; no verificado en CI |
| menor que 3.8 | No soportado |

### Linux

**Distros con script de instalación:** Debian/Ubuntu (`scripts/install.sh`). Otras distros: instalar manualmente `python3`, `libglib2.0-bin`, `libx11-6`, `libxss1`, permisos uinput y `pip install pynput`.

**Importante:** kps **no usa GTK ni PyGObject**. En Linux, idle vía **D-Bus** (`gdbus`/`busctl`) y, en X11, **XScreenSaver** (`libXss`). Movimiento del ratón vía `/dev/uinput` (ctypes, sin `python-uinput`).

| Escritorio / entorno | Sesión típica | Detección idle | Movimiento ratón |
|----------------------|---------------|----------------|------------------|
| **GNOME** (Ubuntu, Fedora…) | Wayland | D-Bus `org.gnome.Mutter.IdleMonitor` (o freedesktop) — **probado Ubuntu 26.04** | uinput |
| **GNOME** | X11 | D-Bus → fallback XScreenSaver | uinput |
| **Ubuntu MATE**, **Xfce**, **LXQt**, **Cinnamon** | X11 | XScreenSaver (`libXss`) | uinput |
| **KDE Plasma** | X11 | D-Bus freedesktop o XScreenSaver | uinput |
| **KDE Plasma** | Wayland | D-Bus freedesktop (si el compositor lo expone) | uinput |
| **i3**, **Openbox**, WM mínimos | X11 | XScreenSaver | uinput |

**Wayland sin D-Bus idle** (p. ej. MATE experimental en Wayland, algunos compositores): el monitor puede quedar no disponible; usar sesión **X11** o un DE que exponga idle por D-Bus.

**Comprobar en tu máquina:**

```bash
echo "$XDG_SESSION_TYPE"    # x11 o wayland
./run -v                    # logs del backend idle elegido
```

### Windows

| Versión | Detección idle | Movimiento |
|---------|----------------|------------|
| Windows 10 | `GetLastInputInfo` (WinAPI) | pyautogui |
| Windows 11 | Idem | pyautogui |

Requisito: Python 3 en PATH (`python`).

### macOS

| Versión | Detección idle | Movimiento |
|---------|----------------|------------|
| macOS 12+ (Monterey y posteriores) | Quartz `CGEventSourceSecondsSinceLastEventType` | pyautogui |

Requisito: `python3`; permisos de **Accesibilidad** pueden ser necesarios para pyautogui (Ajustes → Privacidad).

### Resumen por plataforma

| Plataforma | Probado / objetivo | Limitaciones conocidas |
|------------|-------------------|------------------------|
| Ubuntu 22.04 / 24.04 / **26.04** + GNOME (Wayland) | **Sí** — idle Mutter D-Bus + uinput | Re-login tras install (grupo `uinput`) |
| Ubuntu MATE (GTK3, X11) | Sí — XScreenSaver + uinput (v1.4.1) | Wayland MATE no verificado |
| Windows 10/11 | **Sí** — idle WinAPI + pyautogui + `kps.exe` | Hotkey F1–F12 solo en Windows |
| macOS 12+ | Implementado | Accesibilidad; ver [Tareas pendientes](#tareas-pendientes) |

## Inicio rápido

### Linux (Debian/Ubuntu) — PPA (recomendado)

PPA: **[ppa:alanjmrt94/ubuntu-tools](https://launchpad.net/~alanjmrt94/+archive/ubuntu/ubuntu-tools)** — paquete `kps-idle` **2.3.7-1**.

```bash
sudo add-apt-repository ppa:alanjmrt94/ubuntu-tools
sudo apt update
sudo apt install kps-idle
sudo usermod -aG uinput "$USER"
```

Cerrá sesión y volvé a entrar (grupo `uinput`). Luego:

```bash
kps
kps --tray
kps doctor
```

Bandeja (`--tray`): en Ubuntu 24.04+ viene con `python3-pystray` (Recommends). En 22.04 puede faltar; el resto del programa funciona igual.

Series del PPA: jammy (22.04), noble (24.04), resolute (26.04), stonking (26.10).

### Linux — desarrollo / sin PPA

```bash
git clone https://github.com/alanjmrt94/kps
cd kps
./run
```

Solo instalar el venv: `./scripts/install.sh`.

### Windows

Doble clic o en CMD/PowerShell:

    run.bat

Solo instalar:

    scripts\install.bat

### macOS

    ./run-macos

Solo instalar:

    ./scripts/install-macos.sh

## Uso manual

Tras `apt install kps-idle` (o desde fuentes con el venv):

    kps
    # o: python3 kps.py

Usá `-h` para ver opciones. Ejemplos:

    kps -t 10
    kps -p 3 -v
    kps -q
    kps -n -t 5          # dry-run: probar idle sin mover ratón
    kps -d --pid-file "$XDG_RUNTIME_DIR/kps.pid"   # segundo plano (Linux)
    kps --keyboard-only  # solo Shift, sin mover el cursor
    kps --keyboard       # ratón y teclado en paralelo
    kps --inhibit-only   # solo inhibir idle/sleep del SO
    kps --profile work
    kps doctor
    kps autostart enable

### Archivo de configuración

Copiá `config.example.toml` a `~/.config/kps/config.toml` (Linux) o `%APPDATA%\kps\config.toml` (Windows).
La CLI tiene prioridad sobre el archivo. Perfiles de ejemplo: `[profiles.work]`, `[profiles.night]`.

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

Autostart (Linux, útil con AppImage):

    kps autostart enable    # ~/.config/autostart + systemd --user
    kps autostart status
    kps autostart disable

Diagnóstico (uinput, idle D-Bus, herramienta inhibit, firma AppImage):

    kps doctor

Detener daemon en Linux:

    kill -USR1 "$(cat "$XDG_RUNTIME_DIR/kps.pid")"
    # o
    kill -TERM "$(cat "$XDG_RUNTIME_DIR/kps.pid")"

## Detalles de instalación

| Plataforma | Script install | Requirements pip | Lanzador |
|------------|----------------|------------------|----------|
| Linux | `scripts/install.sh` | `scripts/requirements.txt` | `run` |
| Windows | `scripts/install.bat` | `scripts/requirements-windows.txt` | `run.bat` |
| macOS | `scripts/install-macos.sh` | `scripts/requirements-macos.txt` | `run-macos` |

### Paquetes de sistema Linux (mínimo)

`install.sh` instala **solo si faltan** (6 paquetes apt):

* `python3`, `python3-pip`, `python3-venv`
* `libglib2.0-bin` — cliente D-Bus (`gdbus`) para idle en Wayland/GNOME
* `libx11-6`, `libxss1` — fallback XScreenSaver en sesión X11

Además configura `/dev/uinput` vía udev (`scripts/udev-rules/99-kps-uinput.rules`). **No** se instalan PyGObject, build-essential ni paquetes `-dev`.

### PPA: Ubuntu Tools (maintainers)

PPA: **[ppa:alanjmrt94/ubuntu-tools](https://launchpad.net/~alanjmrt94/+archive/ubuntu/ubuntu-tools)** — paquete `kps-idle` **2.3.7-1** (2026-12-30). kps es multi-OS y vive fuera del paraguas ubuntu-tools; el `.deb` de Ubuntu usa el mismo PPA.

`setup.py` declara metadatos explícitos para setuptools de Ubuntu 22.04.
`make ppa-series` usa el helper del mantenedor `scripts/ppa-release-series.sh` (local, no va al árbol público).

```bash
sudo apt install devscripts dput dh-python python3-all
export SHARED_KEYS=/ruta/a/_shared-keys   # opcional (ubuntu-tools.env)

make ppa-series            # jammy noble resolute stonking: fuente + firma
make ppa-series-upload     # firma y dput
# o una sola serie del changelog: make deb-src && make sign && make upload
```

Alineá `VERSION` / `DEB_VERSION` en el `Makefile` con `pyproject.toml` y `debian/changelog`. Builds: https://launchpad.net/~alanjmrt94/+archive/ubuntu/ubuntu-tools

### Empaquetado (usuario final, sin instalar Python)

| Plataforma | Build | Salida | Icono requerido |
|------------|-------|--------|-----------------|
| Windows | `scripts\build_windows.bat` | `dist\kps.exe` | `assets/icons/kps.ico` |
| macOS | `bash scripts/build_macos.sh` | `dist/kps.app` | `assets/icons/kps.icns` |
| Linux | `./scripts/build_appimage.sh` | `dist/kps-*.AppImage` (+ `.zsync`) | `assets/icons/linux/kps.png` + `hicolor/` |

**Suite de iconos:** ya está en `assets/icons/`. Comprobar con `./scripts/verify_icons.sh`.

**Desarrollo** (con venv): `./run` · **AppImage** (sin Python): `./run-appimage` o `./dist/kps-*.AppImage`

El AppImage se construye en Ubuntu 18.04 (glibc 2.27) vía Docker cuando el host es más nuevo, para cubrir Ubuntu 18.04–26.04. Incluye runtime estático (no necesita `libfuse2`) y, al publicarlo, el `.zsync` para AppImageUpdate.

**Firma GPG:** el build firma el AppImage con la clave del proyecto si está disponible en el anillo local (`KPS_GPG_KEY_ID`, por defecto `73140C59FF3EBE5D`). Para omitir: `KPS_APPIMAGE_SIGN=0`. El CI de GitHub construye sin firma; esos artefactos van **sin firmar** y no son una release GPG. `appimagetool` y el tarball de Python portable se contrastan con un SHA256 pineado.

```bash
# Verificar un AppImage descargado (sin APPIMAGE_EXTRACT_AND_RUN)
./kps-x86_64.AppImage --appimage-signature

# Importar la clave pública del repo
gpg --import keys/kps-signing-key.asc
# Fingerprint: 5077A813F9AE818752168EA173140C59FF3EBE5D
# Key ID: 73140C59FF3EBE5D
# https://keys.openpgp.org
```

Tras `install.bat` / `install-macos.sh` / `install.sh`, ejecutá el script de build de tu plataforma. En macOS puede hacer falta **Accesibilidad** para `pyautogui`. En Linux el AppImage aún requiere **gdbus** y permisos **uinput** en el host (ver abajo).

### Dependencias Python (pip)

**Linux** (`scripts/requirements.txt`):

* `pynput` (+ `wheel`, `setuptools`)
* Idle D-Bus y uinput son **módulos internos** (`utils/dbus_idle.py`, `utils/uinput_device.py`)

**Windows** (`scripts/requirements-windows.txt`):

* `pyautogui`, `pynput`

**macOS** (`scripts/requirements-macos.txt`):

* `pyautogui`, `pynput`, `pyobjc-framework-Quartz`

Todos los paquetes Python se instalan desde **PyPI** en `.venv` en la raíz del proyecto (`pip install kps-idle` también está publicado; el comando sigue siendo `kps`).

### Linux: permisos uinput (sin sudo)

kps mueve el cursor vía `/dev/uinput`. **No se usa sudo en runtime.**

Con el PPA, `apt install kps-idle` instala la regla udev y crea el grupo; falta unirte:

    sudo usermod -aG uinput "$USER"
    # luego cerrar sesión y volver a entrar

Desde fuentes:

1. Ejecutá `./scripts/install.sh`. `./run` no instala solo ni pide sudo. El script:
   - carga el módulo `uinput` del kernel
   - instala la regla udev en `/etc/udev/rules.d/99-kps-uinput.rules`
   - añade tu usuario al grupo `uinput`
2. **Cerrá sesión y volvé a entrar** (o reiniciá) para que el grupo surta efecto.
3. Verificá acceso:

       ls -l /dev/uinput
       groups

   Deberías ver el grupo `uinput` y permisos `crw-rw----` con grupo `uinput`.

4. Al arrancar, `kps.py` comprueba imports y abre uinput **sin sudo**. Si falla, muestra un mensaje con el paso siguiente.

**Regla udev** (`scripts/udev-rules/99-kps-uinput.rules`):

    SUBSYSTEM=="misc", KERNEL=="uinput", MODE="0660", GROUP="uinput"

## Desarrollo

Instalar en modo editable con dependencias de desarrollo:

    pip install -e ".[dev]"

Tests y lint:

    pytest          # cobertura ≥ 95% en CI Linux (~296 tests)
    pylint kps.py utils/*.py tests/*.py

CI en GitHub corre los mismos checks en cada push/PR a `main`: `lint`, `mypy`, `test-linux` (3.10–3.12), `test-windows` y **`build-appimage`** (artefacto descargable **sin firma**).

Instalar como comando global (tras `pip install .`):

    kps -h

## Estructura del proyecto (install/run)

```
kps/
├── README.md              # Documentación en inglés
├── README-es.md           # Documentación en español
├── CHANGES.md             # Notas de versión (inglés)
├── CHANGES-es.md          # Notas de versión (español)
├── config.example.toml    # Perfiles de ejemplo (work / night)
├── run                    # Linux: install + run
├── run-appimage           # Linux: ejecutar AppImage en dist/
├── run.bat                # Windows: install + run
├── run-macos              # macOS: install + run
├── kps.py                 # Programa principal
├── assets/
│   ├── image_base.png     # Fuente iconos (PNG)
│   ├── image_base.icns    # Fuente iconos (macOS, opcional)
│   └── icons/             # Suite generada (ICO, ICNS, hicolor, tray)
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
│   ├── verify_icons.sh    # Verificar iconos antes de empaquetar
│   ├── requirements*.txt
│   └── udev-rules/
│       └── 99-kps-uinput.rules
├── keys/
│   └── kps-signing-key.asc  # Clave pública GPG (AppImage / commits)
└── utils/                 # Core (cli, runner, inhibit, doctor, tray, …)
```

**v2.3.8** — catálogo en inglés y notas bilingües. **v2.3.7** — lectura de config sin symlink. **v2.3.6** — higiene P2. **v2.3.5** — i18n, primer arranque sin sudo, stonking, CI. **v2.2.1** — rutas de install apt. **v2.2.0** — `--inhibit-only`. **v2.1.0** — perfiles, bandeja, doctor, autostart, docs bilingües.

## Tareas pendientes

El proyecto está **completo en funcionalidad** en v2.3.8. Quedan estos dos ítems, **no viables por ahora** (sin Mac a mano / sin programa de desarrollador Apple):

* **Validación en macOS 12+** — ejecutar `dist/kps.app` (o `./run-macos`): idle Quartz, pyautogui y permiso de **Accesibilidad** (Ajustes → Privacidad).
* **Notarización Apple** del `.app` (`codesign` / `notarytool`; cuenta de desarrollador). El AppImage de Linux ya se firma con GPG en el build.

Si podés hacer la validación en macOS, abrí un [pull request](https://github.com/alanjmrt94/kps/pulls) indicando qué probaste (versión del SO, backend idle, movimiento, Accesibilidad) para que lo marquemos como confirmado.

## Donaciones

Si esta herramienta te sirve, podés apoyar el trabajo acá:

[https://cafecito.app/alanjmrt94](https://cafecito.app/alanjmrt94)

## Releases anteriores

Release v1.1.6:

* Instalación automática de dependencias según SO y versión de Python
* Utilidades de versión
* Corrección de strings y typos
* Mostrar versión de kps
