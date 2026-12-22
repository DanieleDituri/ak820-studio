#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
APP_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
BUNDLE="$APP_DIR/AK820 Studio.app"

echo "=== Creazione bundle macOS: AK820 Studio.app ==="

if [ ! -d "$APP_DIR/.venv" ]; then
  python3 -m venv "$APP_DIR/.venv"
  "$APP_DIR/.venv/bin/pip" install --upgrade pip
  "$APP_DIR/.venv/bin/pip" install Pillow hidapi
fi

rm -rf "$BUNDLE"
mkdir -p "$BUNDLE/Contents/MacOS" "$BUNDLE/Contents/Resources"

cat > "$BUNDLE/Contents/Info.plist" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleName</key>
  <string>AK820 Studio</string>
  <key>CFBundleDisplayName</key>
  <string>AK820 Studio</string>
  <key>CFBundleIdentifier</key>
  <string>io.github.danieledituri.ak820studio</string>
  <key>CFBundleVersion</key>
  <string>1.0.0</string>
  <key>CFBundlePackageType</key>
  <string>APPL</string>
  <key>CFBundleExecutable</key>
  <string>AK820Studio</string>
  <key>CFBundleIconFile</key>
  <string>icon.icns</string>
  <key>LSUIElement</key>
  <false/>
</dict>
</plist>
EOF

cat > "$BUNDLE/Contents/MacOS/AK820Studio" <<EOF
#!/usr/bin/env bash
cd "$APP_DIR"
exec "$APP_DIR/.venv/bin/python" "$APP_DIR/app.py"
EOF
chmod +x "$BUNDLE/Contents/MacOS/AK820Studio"

# Convert assets/icon.png to icon.icns if sips + iconutil are available on macOS
if command -v sips >/dev/null 2>&1 && command -v iconutil >/dev/null 2>&1; then
  ICONSET="/tmp/ak820.iconset"
  rm -rf "$ICONSET" && mkdir -p "$ICONSET"
  for sz in 16 32 128 256 512; do
    sips -z $sz $sz "$APP_DIR/assets/icon.png" --out "$ICONSET/icon_${sz}x${sz}.png" >/dev/null
    sz2=$((sz * 2))
    if [ $sz2 -le 512 ]; then
      sips -z $sz2 $sz2 "$APP_DIR/assets/icon.png" --out "$ICONSET/icon_${sz}x${sz}@2x.png" >/dev/null
    fi
  done
  iconutil -c icns "$ICONSET" -o "$BUNDLE/Contents/Resources/icon.icns" || true
  rm -rf "$ICONSET"
fi

echo ""
echo "Fatto! Ora puoi trascinare 'AK820 Studio.app' in Applicazioni o aprirla con doppio clic."
echo "Nota macOS: alla prima apertura concedi 'Monitoraggio input' in Impostazioni di Sistema -> Privacy e Sicurezza."
