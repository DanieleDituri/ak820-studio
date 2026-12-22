"""
AK820 Studio — Launcher desktop multipiattaforma (Windows, Linux, macOS) per AJAZZ AK820 Pro.
Avvia il server locale, gestisce la System Tray su Windows (incluso avvio silenzioso --background)
e apre l'interfaccia in finestra app dedicata (Edge/Chrome/Chromium/Brave) senza alcun terminale.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser

from hid_transport import open_ajazz_session
from knob_hook import KNOB_REMAPPER
import protocol
import server
from tray_win32 import WindowsTrayIcon


def _resolve_icon_path() -> Path | None:
    candidates = []
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        candidates.append(Path(sys._MEIPASS) / "assets" / "icon.ico")  # type: ignore[attr-defined]
        candidates.append(Path(sys.executable).resolve().parent / "assets" / "icon.ico")
    base = Path(__file__).resolve().parent
    candidates.append(base / "assets" / "icon.ico")
    for p in candidates:
        if p.is_file():
            return p
    return None


def find_chromium_app_browser() -> str | None:
    """Find a Chromium-based browser supporting --app=URL on Windows, Linux, or macOS."""
    if sys.platform == "win32":
        candidates = [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            str(Path.home() / r"AppData\Local\Google\Chrome\Application\chrome.exe"),
            str(Path.home() / r"AppData\Local\BraveSoftware\Brave-Browser\Application\brave.exe"),
            r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
        ]
        for path in candidates:
            if os.path.isfile(path):
                return path
        for cmd in ("msedge", "chrome", "brave"):
            found = shutil.which(cmd)
            if found:
                return found
        return None

    if sys.platform == "darwin":
        candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
            str(Path.home() / "Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
            str(Path.home() / "Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
        ]
        for path in candidates:
            if os.path.isfile(path):
                return path
        return None

    for cmd in (
        "google-chrome",
        "google-chrome-stable",
        "chromium",
        "chromium-browser",
        "brave-browser",
        "microsoft-edge",
        "microsoft-edge-stable",
    ):
        found = shutil.which(cmd)
        if found:
            return found
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="AK820 Studio — Gestione RGB e Schermino per AJAZZ AK820 Pro")
    parser.add_argument("--port", type=int, default=0, help="Porta HTTP locale (0 = automatica)")
    parser.add_argument("--no-browser", action="store_true", help="Avvia solo il server senza aprire finestra")
    parser.add_argument("--background", action="store_true", help="Avvia in background nella System Tray (Windows)")
    args = parser.parse_args()

    srv = server.create_server("127.0.0.1", args.port)
    port = srv.server_address[1]
    url = f"http://127.0.0.1:{port}"
    if sys.stdout:
        print(f"AK820 Studio attivo su {url}", flush=True)

    server_thread = threading.Thread(target=srv.serve_forever, daemon=True)
    server_thread.start()

    if args.no_browser:
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            KNOB_REMAPPER.stop()
            srv.shutdown()
        return

    browser = find_chromium_app_browser()
    stop_event = threading.Event()
    win_lock = threading.Lock()
    active_proc: list[subprocess.Popen | None] = [None]

    def open_ui_window() -> subprocess.Popen | None:
        with win_lock:
            existing = active_proc[0]
            if existing is not None and existing.poll() is None:
                return existing
            if browser:
                profile_dir = Path(tempfile.gettempdir()) / "ak820-studio-app-profile"
                profile_dir.mkdir(parents=True, exist_ok=True)
                popen_kwargs: dict = {
                    "stdout": subprocess.DEVNULL,
                    "stderr": subprocess.DEVNULL,
                }
                if sys.platform == "win32":
                    popen_kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
                proc = subprocess.Popen(
                    [
                        browser,
                        f"--app={url}",
                        "--window-size=1260,840",
                        f"--user-data-dir={profile_dir}",
                        "--no-first-run",
                        "--no-default-browser-check",
                    ],
                    **popen_kwargs,
                )
                active_proc[0] = proc
                return proc
            webbrowser.open(url)
            return None

    def sync_clock_from_tray() -> None:
        try:
            with server._HID_LOCK:
                with open_ajazz_session() as sess:
                    protocol.sync_clock(sess, datetime.now(), slot_id=1)
        except Exception:
            pass

    def should_stay_in_tray() -> bool:
        if sys.platform != "win32":
            return False
        st = server._load_state()
        return bool(st.get("keep_in_tray", False)) or bool(KNOB_REMAPPER.get_config().get("enabled", False))

    def request_exit() -> None:
        stop_event.set()
        with win_lock:
            p = active_proc[0]
        if p is not None and p.poll() is None:
            try:
                p.terminate()
            except Exception:
                pass

    server.set_restart_callback(request_exit)

    # Background update check on startup (if enabled)
    def bg_update_check() -> None:
        try:
            st = server._load_state()
            if st.get("auto_check_updates", True):
                server.check_updates_now(auto_install_if_enabled=True)
        except Exception:
            pass

    threading.Thread(target=bg_update_check, daemon=True).start()

    tray: WindowsTrayIcon | None = None
    if sys.platform == "win32":
        tray = WindowsTrayIcon(
            icon_path=_resolve_icon_path(),
            on_open=open_ui_window,
            on_sync_clock=sync_clock_from_tray,
            on_exit=request_exit,
            get_lang=lambda: str(server._load_state().get("language", "it")),
        )
        tray.start()

    try:
        if args.background and sys.platform == "win32":
            while not stop_event.is_set():
                stop_event.wait(0.5)
        else:
            proc = open_ui_window()
            if proc is not None:
                while not stop_event.is_set():
                    if proc.poll() is not None:
                        if should_stay_in_tray():
                            # Wait in tray until user either re-opens window or chooses Exit
                            with win_lock:
                                active_proc[0] = None
                            while not stop_event.is_set():
                                with win_lock:
                                    reopened = active_proc[0]
                                if reopened is not None and reopened.poll() is None:
                                    proc = reopened
                                    break
                                stop_event.wait(0.4)
                        else:
                            break
                    else:
                        stop_event.wait(0.3)
            else:
                while not stop_event.is_set():
                    stop_event.wait(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        if tray:
            tray.stop()
        KNOB_REMAPPER.stop()
        srv.shutdown()


if __name__ == "__main__":
    main()
