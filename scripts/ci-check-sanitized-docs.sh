#!/usr/bin/env bash
# Higiene del árbol público para CI.
# Los patrones se arman en runtime; este archivo no nombra rutas locales.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

fail=0

from_hex() {
  local hex="$1"
  local out=""
  local chunk
  while [[ ${#hex} -ge 2 ]]; do
    chunk="${hex:0:2}"
    hex="${hex:2}"
    out+="\\x${chunk}"
  done
  printf '%b' "$out"
}

NEEDLE_A="$(from_hex 2f686f6d652f)"
NEEDLE_B="$(from_hex 2f55736572732f)"
ALLOW_FIXTURE="$(from_hex 2f686f6d652f75736572282f7c2429)"

collect_files() {
  if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    mapfile -t files < <(git ls-files)
    if [[ "${#files[@]}" -gt 0 ]]; then
      return 0
    fi
  fi
  # Sin commits aún: escanear el árbol público (sin .cursor / dist / build)
  mapfile -t files < <(
    find . -type f \
      ! -path './.git/*' \
      ! -path './.cursor/*' \
      ! -path './dist/*' \
      ! -path './build/*' \
      ! -path './__pycache__/*' \
      ! -path './debian/.debhelper/*' \
      ! -path './debian/*/usr/*' \
      ! -path './debian/*/DEBIAN/*' \
      ! -name '*.pyc' \
      ! -name 'TEMPLATE.md' \
      | sed 's|^\./||'
  )
}

collect_files

if [[ "${#files[@]}" -eq 0 ]]; then
  echo "SKIP: no files to scan"
  exit 0
fi

check_pattern() {
  local label="$1"
  local pattern="$2"
  local hits
  hits="$(rg -n --no-heading -e "$pattern" -- "${files[@]}" 2>/dev/null || true)"
  # Fixture de tests: path genérico, no es una ruta real.
  if [[ "$pattern" == "$NEEDLE_A" && -n "$hits" ]]; then
    hits="$(printf '%s\n' "$hits" | rg -v "$ALLOW_FIXTURE" || true)"
  fi
  if [[ -n "$hits" ]]; then
    echo "FAIL: $label"
    echo "$hits"
    fail=1
  fi
}

check_pattern "local path leak" "$NEEDLE_A"
check_pattern "local path leak" "$NEEDLE_B"

# .cursor no debe versionarse en repo público
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  tracked_cursor="$(git ls-files '.cursor' '.cursor/*' 2>/dev/null || true)"
  if [[ -n "$tracked_cursor" ]]; then
    echo "FAIL: .cursor/ must not be tracked"
    echo "$tracked_cursor"
    fail=1
  fi
fi

if [[ "$fail" -ne 0 ]]; then
  echo "Sanitized-docs check failed"
  exit 1
fi

echo "Sanitized-docs OK"
