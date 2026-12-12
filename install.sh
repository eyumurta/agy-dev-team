#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON_BIN="python"
else
  echo "HATA: Python 3.9+ bulunamadi. Lutfen Python kurun ve tekrar deneyin." >&2
  exit 1
fi

exec "$PYTHON_BIN" "$SCRIPT_DIR/install.py" "$@"
