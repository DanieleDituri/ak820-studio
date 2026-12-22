"""
AK820 Studio — Launcher desktop multipiattaforma (Windows, Linux, macOS) per AJAZZ AK820 Pro.
Avvia il server locale e apre l'interfaccia in finestra app dedicata (Edge/Chrome/Chromium/Brave)
senza mostrare alcun terminale su Windows.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser

from knob_hook import KNOB_REMAPPER
from server import create_server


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

    # Linux / BSD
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
    parser.add_argument("--no-browser", action="store_true", help="Non aprire automaticamente la finestra")
    args = parser.parse_args()

    srv = create_server("127.0.0.1", args.port)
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
        try:
            proc.wait()
        except KeyboardInterrupt:
            pass
        finally:
            KNOB_REMAPPER.stop()
            srv.shutdown()
    else:
        webbrowser.open(url)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            KNOB_REMAPPER.stop()
            srv.shutdown()


if __name__ == "__main__":
    main()
