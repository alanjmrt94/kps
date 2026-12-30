# Makefile para empaquetado Debian / PPA de kps-idle

PACKAGE_NAME = kps-idle
VERSION = 2.3.7
DEB_VERSION = 1
FULL_VERSION = $(VERSION)-$(DEB_VERSION)

# PPA / firma. Opcional: export SHARED_KEYS=/ruta/a/_shared-keys
SHARED_KEYS ?=
DEBSIGN_KEYID ?= 5077A813F9AE818752168EA173140C59FF3EBE5D
LAUNCHPAD_PPA ?= ppa:alanjmrt94/ubuntu-tools

DIST_DIR = dist
PARENT_DIR = ..

# Series publicables en Launchpad (sin focal: requiere Python >= 3.10).
PPA_SERIES ?= jammy noble resolute stonking

.PHONY: all clean clean-build gather-dist load-ppa-env \
	deb deb-src sign upload ppa-release ppa-series ppa-series-upload

all:
	@echo "Targets: deb deb-src sign upload ppa-series ppa-series-upload"
	@echo "Version: $(FULL_VERSION)  PPA: $(LAUNCHPAD_PPA)"

# Mueve artefactos de dpkg-buildpackage (padre) a dist/
gather-dist:
	@mkdir -p $(DIST_DIR)
	@moved=0; \
	for f in $(PARENT_DIR)/$(PACKAGE_NAME)_$(VERSION)* \
		$(PARENT_DIR)/$(PACKAGE_NAME)-dbgsym_$(VERSION)*; do \
		[ -e "$$f" ] || continue; \
		mv -f "$$f" $(DIST_DIR)/; \
		moved=1; \
	done; \
	if [ "$$moved" -eq 0 ]; then \
		echo "No se encontraron artefactos en $(PARENT_DIR)/$(PACKAGE_NAME)_$(VERSION)*"; \
		exit 1; \
	fi; \
	echo "Artefactos en $(DIST_DIR)/:"; \
	ls -1 $(DIST_DIR)/$(PACKAGE_NAME)_$(VERSION)* 2>/dev/null || true

clean-build:
	# No borrar build/ entero: ahí viven AppImage/PyInstaller (pueden ser root).
	rm -rf .pybuild build/lib build/bdist.*
	rm -f *.deb
	rm -f $(PACKAGE_NAME)_*.deb
	rm -f $(PACKAGE_NAME)_*.tar.gz
	rm -f $(PACKAGE_NAME)_*.tar.xz
	rm -f $(PACKAGE_NAME)_*.dsc
	rm -f $(PACKAGE_NAME)_*.changes
	rm -f $(PACKAGE_NAME)_*.build
	rm -f $(PACKAGE_NAME)_*.buildinfo
	rm -f $(PACKAGE_NAME)_*.upload
	rm -f $(PACKAGE_NAME)_*.ddeb
	rm -f $(PARENT_DIR)/$(PACKAGE_NAME)_$(VERSION)*.tar.*
	rm -f $(PARENT_DIR)/$(PACKAGE_NAME)_$(VERSION)*.dsc
	rm -f $(PARENT_DIR)/$(PACKAGE_NAME)_$(VERSION)*.changes
	rm -f $(PARENT_DIR)/$(PACKAGE_NAME)_$(VERSION)*.buildinfo
	rm -f $(PARENT_DIR)/$(PACKAGE_NAME)_$(VERSION)*.upload
	rm -f $(PARENT_DIR)/$(PACKAGE_NAME)_$(VERSION)*.deb
	rm -f $(PARENT_DIR)/$(PACKAGE_NAME)_$(VERSION)*.ddeb
	dh_clean 2>/dev/null || true

clean: clean-build
	rm -rf $(DIST_DIR)

load-ppa-env:
	@if [ -n "$(SHARED_KEYS)" ] && [ -f "$(SHARED_KEYS)/launchpad/ubuntu-tools.env" ]; then \
		echo "Usando $(SHARED_KEYS)/launchpad/ubuntu-tools.env"; \
	else \
		echo "Aviso: SHARED_KEYS no apunta a ubuntu-tools.env; usando defaults del Makefile"; \
	fi

deb: clean-build load-ppa-env
	@echo "Construyendo paquete binario $(FULL_VERSION)..."
	dpkg-buildpackage -b -us -uc
	@$(MAKE) gather-dist

deb-src: clean-build load-ppa-env
	@echo "Preparando paquete fuente para $(LAUNCHPAD_PPA)..."
	dpkg-buildpackage -S -us -uc
	@$(MAKE) gather-dist

sign: load-ppa-env
	@key="$(DEBSIGN_KEYID)"; \
	if [ -n "$(SHARED_KEYS)" ] && [ -f "$(SHARED_KEYS)/launchpad/ubuntu-tools.env" ]; then \
		set -a; . "$(SHARED_KEYS)/launchpad/ubuntu-tools.env"; set +a; \
		key="$$DEBSIGN_KEYID"; \
	fi; \
	changes="$(DIST_DIR)/$(PACKAGE_NAME)_$(FULL_VERSION)_source.changes"; \
	if [ ! -f "$$changes" ]; then \
		changes="$(DIST_DIR)/$(PACKAGE_NAME)_$(FULL_VERSION)_amd64.changes"; \
	fi; \
	if [ ! -f "$$changes" ]; then \
		echo "No existe .changes en $(DIST_DIR)/ — ejecutá 'make deb-src' o 'make deb' primero."; \
		exit 1; \
	fi; \
	echo "Firmando $$changes con $$key ..."; \
	debsign -k "$$key" "$$changes"

upload: load-ppa-env
	@ppa="$(LAUNCHPAD_PPA)"; \
	if [ -n "$(SHARED_KEYS)" ] && [ -f "$(SHARED_KEYS)/launchpad/ubuntu-tools.env" ]; then \
		set -a; . "$(SHARED_KEYS)/launchpad/ubuntu-tools.env"; set +a; \
		ppa="$$LAUNCHPAD_PPA"; \
	fi; \
	changes="$(DIST_DIR)/$(PACKAGE_NAME)_$(FULL_VERSION)_source.changes"; \
	if [ ! -f "$$changes" ]; then \
		echo "No existe $$changes — ejecutá 'make deb-src' y 'make sign' primero."; \
		exit 1; \
	fi; \
	echo "Subiendo a $$ppa ..."; \
	dput "$$ppa" "$$changes"

ppa-release: deb-src sign upload

ppa-series:
	@test -f scripts/ppa-release-series.sh || { \
		echo "Falta scripts/ppa-release-series.sh"; \
		exit 1; \
	}
	@chmod +x scripts/ppa-release-series.sh
	SERIES="$(PPA_SERIES)" VERSION="$(VERSION)" DEB_VERSION="$(DEB_VERSION)" \
		SHARED_KEYS="$(SHARED_KEYS)" ./scripts/ppa-release-series.sh

ppa-series-upload:
	@test -f scripts/ppa-release-series.sh || { \
		echo "Falta scripts/ppa-release-series.sh"; \
		exit 1; \
	}
	@chmod +x scripts/ppa-release-series.sh
	SERIES="$(PPA_SERIES)" VERSION="$(VERSION)" DEB_VERSION="$(DEB_VERSION)" \
		SHARED_KEYS="$(SHARED_KEYS)" UPLOAD=1 ./scripts/ppa-release-series.sh
