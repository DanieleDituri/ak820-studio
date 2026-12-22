# AK820 Studio

**English** · [Italiano](README.it.md)

A lightweight, open-source desktop app to control **RGB lighting**, **per-key LEDs**, the **0.85" TFT screen (128×128)**, **rotary knob actions**, and **hardware settings** of the **AJAZZ AK820 Pro** on **Windows, Linux, and macOS** — without the official OEM software.

---

## Features

- **Automatic USB-C & 2.4 GHz Detection:** Works over both wired USB-C (`0C45:8009` / `0C45:800A`) and the 2.4 GHz wireless receiver (`0C45:FDFD`), with live battery level readout and standby detection.
- **20 Built-in RGB Effects:** Live animated virtual keyboard preview, custom color picker & quick swatches, Rainbow mode, brightness (`0–5`), speed (`0–5`), direction, and instant live apply.
- **Per-Key RGB Editor:** Interactive 1:1 81-key layout with drag-to-paint brush, eraser, eyedropper, fill bucket, quick zone selection (`WASD`, `Arrows`, `F1–F12`, `Numbers`, `Modifiers`), and 8 ready-made presets.
- **0.85" TFT Screen Studio (`128×128` RGB565):**
  - Upload **static images (PNG, JPG, WebP, BMP)** and **animated GIFs** (up to 140 frames) with cover/contain/stretch fit, brightness, contrast, speed multiplier, and live 128×128 preview.
  - **7 Built-in Procedural Animations:** Matrix, Plasma, Synthwave, Fire, Equalizer, Radar, and Neon Rings.
  - **Animated Text / Banner** with automatic marquee scrolling.
  - **16×16 Pixel Art Editor** with mirror drawing mode.
  - **1-Click Hardware Clock Sync** from your PC's date & time.
- **Multifunction Rotary Knob Studio:**
  - Windows software remapping (Media, Page Scroll, Zoom, Undo/Redo, Browser Tabs, Timeline, or 21 custom actions independently for Clockwise / Counter-Clockwise / Press).
  - Quick 1-click **"Disable Standby (Knob Always Ready)"** button so turning the knob always responds on the first click.
- **System Tray, Auto-Start, Auto-Updates & Local Profiles:**
  - Bilingual UI (**English / Italiano**) switchable from Settings.
  - **Built-in GitHub Auto-Updater** across Windows, Linux, and macOS: notifies on new releases and supports 1-click self-update (or silent auto-update on startup).
  - Wireless standby timer, hardware debounce level (`1–5`), Gaming locks (`Win` / `Alt+F4` / `Alt+Tab`), `Fn Toggle`, and saved local profiles.
  - Windows **System Tray** icon + optional **Start automatically with Windows** in background mode.

---

## Download & Installation

Pre-built binaries for all platforms are available on the **[Releases](https://github.com/DanieleDituri/ak820-studio/releases)** page.

### Windows (zero console window)
1. **Permanent Installer (`Setup.exe`, recommended):**
   Download **`AK820-Studio-Windows-Setup.exe`** from [Releases](https://github.com/DanieleDituri/ak820-studio/releases). Installs into `%LOCALAPPDATA%\Programs\AK820 Studio` (no admin rights required), adds Start Menu & Desktop shortcuts, Windows *Installed Apps* uninstaller, System Tray support, and optional auto-start with Windows.
   *(From source, you can also run `windows\Install_Windows.bat`.)*
2. **Portable `.exe`:**
   Download **`AK820-Studio-Windows-Portable.exe`** from [Releases](https://github.com/DanieleDituri/ak820-studio/releases) and double-click — no installation, no Python required, no terminal window.
3. **From source (Python 3.10+):**
   ```powershell
   pip install Pillow
   ```
   Double-click **`Launch AK820 Studio.vbs`** (silent launch with no console).

### Linux (native `/dev/hidraw*`, zero C dependencies)
1. **From source (recommended):**
   ```bash
   git clone https://github.com/DanieleDituri/ak820-studio.git
   cd ak820-studio
   chmod +x linux/install-linux.sh linux/launch-linux.sh
   ./linux/install-linux.sh
   ```
   The installer automatically sets up the `udev` rule (`linux/70-ajazz-ak820.rules`) for non-root access, installs Pillow via your system package manager (`apt`/`dnf`/`pacman` or `venv`), and creates an **AK820 Studio** application menu entry. Unplug and replug the keyboard/dongle afterwards.
2. **Portable archive:** Download **`AK820-Studio-Linux-Portable.tar.gz`** from [Releases](https://github.com/DanieleDituri/ak820-studio/releases) and copy `70-ajazz-ak820.rules` to `/etc/udev/rules.d/`.

### macOS (Apple Silicon & Intel)
1. **Pre-built `.app`:** Download **`AK820-Studio-macOS.zip`** from [Releases](https://github.com/DanieleDituri/ak820-studio/releases), extract `AK820 Studio.app`, and move it to `/Applications`.
2. **From source:** Double-click **`macos/Launch AK820 Studio.command`** (auto-creates `.venv` with `Pillow` and `hidapi`), or run **`macos/Build macOS App.command`** to build a native `AK820 Studio.app` bundle.
3. On first launch, grant **Input Monitoring** permission (*System Settings → Privacy & Security → Input Monitoring*).

---

## Persistence & Storage
- **Keyboard onboard flash:** RGB effects, per-key colors, TFT screen images/GIFs, clock, standby timer, debounce, and gaming locks are stored directly inside the keyboard's flash memory and persist across reboots and other PCs.
- **App settings & profiles (`user_state.json`):** Saved beside the `.exe` in portable mode, or in your OS config folder when installed permanently:
  - Windows: `%APPDATA%\AK820 Studio\user_state.json`
  - Linux: `~/.config/ak820-studio/user_state.json`
  - macOS: `~/Library/Application Support/AK820 Studio/user_state.json`

## Wireless (2.4 GHz) vs USB-C Notes
- In **2.4 GHz** mode, if the keyboard enters sleep, press any key to wake it before sending commands (the top status bar indicates standby).
- RGB effects, clock sync, and system settings apply instantly over both USB-C and 2.4 GHz.
- For **long animated GIFs** on the TFT screen (or if your firmware revision restricts wireless screen uploads), plugging in the **USB-C cable** is ~10× faster and completely reliable.
- **Bluetooth** mode does not expose a vendor configuration interface on the stock AK820 Pro firmware.

## License
MIT License — see [LICENSE](LICENSE).
