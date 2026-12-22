#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
APP_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$APP_DIR"

if [ ! -d "$APP_DIR/.venv" ]; then
  echo "Prima configurazione AK820 Studio per macOS..."
  python3 -m venv "$APP_DIR/.venv"
  "$APP_DIR/.venv/bin/pip" install --upgrade pip
  "$APP_DIR/.venv/bin/pip" install Pillow hidapi
fi

exec "$APP_DIR/.venv/bin/python" "$APP_DIR/app.py" "$@"
