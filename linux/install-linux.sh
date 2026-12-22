#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "=== Installazione AK820 Studio per Linux ==="

# 1. Regola udev (per accedere a /dev/hidraw senza sudo)
echo "[1/3] Installazione regola udev (/etc/udev/rules.d/70-ajazz-ak820.rules)..."
sudo cp "$SCRIPT_DIR/70-ajazz-ak820.rules" /etc/udev/rules.d/70-ajazz-ak820.rules
sudo udevadm control --reload-rules
sudo udevadm trigger

# 2. Verifica / installazione Pillow (senza richiedere python3-venv su Debian/Ubuntu)
echo "[2/3] Verifica Python e Pillow..."
if ! python3 -c "import PIL" >/dev/null 2>&1; then
  if command -v apt-get >/dev/null 2>&1; then
    echo "Installazione python3-pil tramite apt..."
    sudo apt-get update -qq && sudo apt-get install -y python3-pil
  elif command -v dnf >/dev/null 2>&1; then
    echo "Installazione python3-pillow tramite dnf..."
    sudo dnf install -y python3-pillow
  elif command -v pacman >/dev/null 2>&1; then
    echo "Installazione python-pillow tramite pacman..."
    sudo pacman -S --noconfirm --needed python-pillow
  else
    if [ ! -d "$APP_DIR/.venv" ]; then
      python3 -m venv "$APP_DIR/.venv"
    fi
    "$APP_DIR/.venv/bin/pip" install --upgrade pip >/dev/null
    "$APP_DIR/.venv/bin/pip" install Pillow
  fi
fi

chmod +x "$SCRIPT_DIR/avvia-linux.sh"

# 3. Voce nel menu applicazioni (.desktop)
echo "[3/3] Creazione collegamento nel menu applicazioni..."
DESKTOP_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
mkdir -p "$DESKTOP_DIR"
cat > "$DESKTOP_DIR/ak820-studio.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=AK820 Studio
Comment=Gestione RGB e Schermino TFT per AJAZZ AK820 Pro
Exec="$SCRIPT_DIR/avvia-linux.sh"
Icon=$APP_DIR/assets/icon.png
Terminal=false
Categories=Utility;HardwareSettings;
EOF

echo ""
echo "Installazione completata!"
echo "Scollega e ricollega la tastiera (o il dongle 2.4 GHz), poi apri 'AK820 Studio' dal menu applicazioni o esegui:"
echo "  $SCRIPT_DIR/avvia-linux.sh"
