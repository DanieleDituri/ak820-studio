#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$APP_DIR"

if [ -x "$APP_DIR/.venv/bin/python" ]; then
  exec "$APP_DIR/.venv/bin/python" "$APP_DIR/app.py" "$@"
fi

if ! python3 -c "import PIL" >/dev/null 2>&1; then
  echo "Pillow non trovato. Esegui prima './linux/install-linux.sh' (oppure: sudo apt install python3-pil)." >&2
  exit 1
fi

exec python3 "$APP_DIR/app.py" "$@"
