"""
Cross-platform GitHub Release update checker & self-updater for AK820 Studio.
Supports:
- Windows Permanent Install (Inno Setup silent upgrade)
- Windows Portable EXE (atomic swap + relaunch with zero console window)
- Linux Portable Binary (tar.gz extract + atomic os.replace + relaunch)
- macOS .app Bundle (zip extract + detached swap + `open -a` relaunch)
- Source Git Checkout on any OS (`git pull --ff-only` + relaunch)
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from typing import Any, Callable, Optional

from version import APP_VERSION, GITHUB_REPO, RELEASES_API_URL, RELEASES_PAGE_URL

HTTP_HEADERS = {
    "User-Agent": f"AK820-Studio/{APP_VERSION}",
    "Accept": "application/vnd.github+json",
}


def parse_version(tag: str) -> tuple[int, ...]:
    cleaned = (tag or "").strip().lstrip("vV")
    nums = [int(x) for x in re.findall(r"\d+", cleaned)]
    return tuple(nums) if nums else (0,)


def is_newer_version(latest_tag: str, current: str = APP_VERSION) -> bool:
    a = parse_version(latest_tag)
    b = parse_version(current)
    max_len = max(len(a), len(b))
    a_pad = a + (0,) * (max_len - len(a))
    b_pad = b + (0,) * (max_len - len(b))
    return a_pad > b_pad


def detect_install_kind() -> str:
    """Return one of: win_installed, win_portable, linux_portable, macos_app, source_git, source."""
    if getattr(sys, "frozen", False):
        exe = Path(sys.executable).resolve()
        if sys.platform == "win32":
            low = str(exe.parent).lower()
            if "\\appdata\\local\\programs\\ak820 studio" in low or "\\program files" in low:
                return "win_installed"
            return "win_portable"
        if sys.platform == "darwin":
            return "macos_app"
        return "linux_portable"

    app_dir = Path(__file__).resolve().parent
    if (app_dir / ".git").exists():
        return "source_git"
    return "source"


def _select_asset(assets: list[dict[str, Any]], kind: str) -> Optional[dict[str, Any]]:
    by_name = {str(a.get("name", "")): a for a in assets}
    if kind == "win_installed":
        return by_name.get("AK820-Studio-Windows-Setup.exe") or by_name.get("AK820-Studio-Windows-Portable.exe")
    if kind == "win_portable":
        return by_name.get("AK820-Studio-Windows-Portable.exe")
    if kind == "linux_portable":
        return by_name.get("AK820-Studio-Linux-Portable.tar.gz")
    if kind == "macos_app":
        return by_name.get("AK820-Studio-macOS.zip")
    return None


def check_for_updates(timeout_sec: float = 8.0) -> dict[str, Any]:
    """Query GitHub latest release API and compare with APP_VERSION."""
    kind = detect_install_kind()
    req = urllib.request.Request(RELEASES_API_URL, headers=HTTP_HEADERS)
    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    latest_tag = str(data.get("tag_name") or "").strip()
    latest_ver = latest_tag.lstrip("vV") or APP_VERSION
    assets = data.get("assets") or []
    chosen = _select_asset(assets, kind)
    update_avail = is_newer_version(latest_tag, APP_VERSION)
    can_self_update = bool(chosen) or kind == "source_git"

    return {
        "ok": True,
        "current_version": APP_VERSION,
        "latest_version": latest_ver,
        "latest_tag": latest_tag,
        "update_available": update_avail,
        "release_url": str(data.get("html_url") or RELEASES_PAGE_URL),
        "release_notes": str(data.get("body") or "").strip()[:1200],
        "published_at": str(data.get("published_at") or ""),
        "install_kind": kind,
        "can_self_update": can_self_update,
        "asset_name": chosen.get("name") if chosen else None,
        "asset_url": chosen.get("browser_download_url") if chosen else None,
        "asset_size": int(chosen.get("size") or 0) if chosen else 0,
    }


def _download_with_progress(
    url: str,
    dest: Path,
    on_progress: Optional[Callable[[int, str], None]] = None,
) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": f"AK820-Studio/{APP_VERSION}"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        total = int(resp.headers.get("Content-Length") or 0)
        done = 0
        with open(dest, "wb") as f:
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                f.write(chunk)
                done += len(chunk)
                if on_progress and total > 0:
                    pct = min(88, max(5, int(done * 85 / total)))
                    mb_done = done / (1024 * 1024)
                    mb_tot = total / (1024 * 1024)
                    on_progress(pct, f"Download... {mb_done:.1f} / {mb_tot:.1f} MB")


def _find_macos_app_bundle() -> Optional[Path]:
    cur = Path(sys.executable).resolve()
    for p in [cur, *cur.parents]:
        if p.name.endswith(".app"):
            return p
    return None


def apply_update(
    info: dict[str, Any],
    on_progress: Optional[Callable[[int, str], None]] = None,
    on_request_restart: Optional[Callable[[], None]] = None,
) -> dict[str, Any]:
    """
    Download and install the update for the current platform/install mode.
    Calls `on_request_restart()` right after scheduling the replacement & relaunch.
    """
    kind = info.get("install_kind") or detect_install_kind()
    asset_url = info.get("asset_url")
    asset_name = str(info.get("asset_name") or "")

    # 1. Source Git repository (works identically on Windows, Linux, and macOS)
    if kind == "source_git":
        app_dir = Path(__file__).resolve().parent
        if on_progress:
            on_progress(25, "Aggiornamento sorgenti via git pull...")
        proc = subprocess.run(
            ["git", "-C", str(app_dir), "pull", "--ff-only", "origin", "main"],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"git pull non riuscito (hai modifiche locali non committate?): {(proc.stderr or proc.stdout).strip()}"
            )
        if on_progress:
            on_progress(100, "Sorgenti aggiornati! Riavvio in corso...")
        _schedule_source_relaunch(app_dir)
        if on_request_restart:
            on_request_restart()
        return {"restarting": True, "method": "git_pull"}

    if not asset_url:
        raise RuntimeError(
            "Nessun pacchetto precompilato trovato per questa piattaforma nella release. Scaricalo manualmente da GitHub."
        )

    work_dir = Path(tempfile.mkdtemp(prefix="ak820_update_"))
    dl_path = work_dir / (asset_name or "update.bin")

    if on_progress:
        on_progress(4, f"Avvio download {asset_name}...")
    _download_with_progress(asset_url, dl_path, on_progress=on_progress)

    # 2. Windows Permanent Install via Inno Setup silent installer
    if kind == "win_installed" and asset_name.lower().endswith("setup.exe"):
        if dl_path.read_bytes()[:2] != b"MZ":
            raise RuntimeError("File Setup scaricato non valido.")
        if on_progress:
            on_progress(95, "Avvio installazione silenziosa aggiornamento...")
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) | getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
        subprocess.Popen(
            [str(dl_path), "/VERYSILENT", "/NORESTART", "/CLOSEAPPLICATIONS", "/RESTARTAPPLICATIONS"],
            creationflags=flags,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if on_progress:
            on_progress(100, "Aggiornamento avviato! L'app si riavvierà automaticamente.")
        if on_request_restart:
            on_request_restart()
        return {"restarting": True, "method": "win_inno_silent"}

    # 3. Windows Portable EXE (or permanent fallback using portable EXE)
    if kind in ("win_portable", "win_installed") and sys.platform == "win32":
        if dl_path.stat().st_size < 1_000_000 or dl_path.read_bytes()[:2] != b"MZ":
            raise RuntimeError("Eseguibile scaricato non valido o incompleto.")
        target_exe = Path(sys.executable).resolve()
        staged = target_exe.with_suffix(".exe.new")
        shutil.copy2(dl_path, staged)

        if on_progress:
            on_progress(95, "Sostituzione eseguibile e riavvio...")

        pid = os.getpid()
        ps_script = work_dir / "swap_relaunch.ps1"
        ps_script.write_text(
            f"$pidToWait = {pid}\n"
            "for ($i = 0; $i -lt 80; $i++) {\n"
            "  if (-not (Get-Process -Id $pidToWait -ErrorAction SilentlyContinue)) { break }\n"
            "  Start-Sleep -Milliseconds 250\n"
            "}\n"
            f"$src = '{str(staged).replace(chr(39), chr(39)*2)}'\n"
            f"$dst = '{str(target_exe).replace(chr(39), chr(39)*2)}'\n"
            "for ($j = 0; $j -lt 20; $j++) {\n"
            "  try { Move-Item -LiteralPath $src -Destination $dst -Force; break } catch { Start-Sleep -Milliseconds 300 }\n"
            "}\n"
            "Start-Process -FilePath $dst\n",
            encoding="utf-8",
        )
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) | getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
        subprocess.Popen(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File", str(ps_script)],
            creationflags=flags,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if on_progress:
            on_progress(100, "Aggiornamento pronto! Riavvio...")
        if on_request_restart:
            on_request_restart()
        return {"restarting": True, "method": "win_portable_swap"}

    # 4. Linux Portable Binary
    if kind == "linux_portable":
        if on_progress:
            on_progress(90, "Estrazione binario Linux...")
        extract_dir = work_dir / "extracted"
        extract_dir.mkdir(exist_ok=True)
        with tarfile.open(dl_path, "r:gz") as tf:
            tf.extractall(extract_dir)
        new_bin = next(extract_dir.rglob("ak820-studio-linux"), None)
        if not new_bin or new_bin.read_bytes()[:4] != b"\x7fELF":
            raise RuntimeError("Binario ELF non trovato nell'archivio Linux.")

        target_bin = Path(sys.executable).resolve()
        staged = target_bin.with_name(target_bin.name + ".new")
        shutil.copy2(new_bin, staged)
        os.chmod(staged, 0o755)
        os.replace(staged, target_bin)  # Atomic on POSIX even while running!

        if on_progress:
            on_progress(100, "Aggiornamento completato! Riavvio...")
        subprocess.Popen(
            [str(target_bin)],
            start_new_session=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if on_request_restart:
            on_request_restart()
        return {"restarting": True, "method": "linux_atomic_replace"}

    # 5. macOS .app Bundle
    if kind == "macos_app":
        if on_progress:
            on_progress(90, "Estrazione AK820 Studio.app...")
        extract_dir = work_dir / "extracted"
        extract_dir.mkdir(exist_ok=True)
        with zipfile.ZipFile(dl_path, "r") as zf:
            zf.extractall(extract_dir)
        new_app = next(extract_dir.rglob("AK820 Studio.app"), None)
        current_app = _find_macos_app_bundle()
        if not new_app or not current_app:
            raise RuntimeError("Impossibile individuare il bundle AK820 Studio.app per la sostituzione automatica.")

        pid = os.getpid()
        sh_script = work_dir / "swap_macos.sh"
        sh_script.write_text(
            "#!/bin/sh\n"
            f"while kill -0 {pid} 2>/dev/null; do sleep 0.25; done\n"
            f'rm -rf "{current_app}"\n'
            f'mv "{new_app}" "{current_app}"\n'
            f'xattr -dr com.apple.quarantine "{current_app}" 2>/dev/null || true\n'
            f'open -a "{current_app}"\n',
            encoding="utf-8",
        )
        os.chmod(sh_script, 0o755)
        subprocess.Popen(
            ["/bin/sh", str(sh_script)],
            start_new_session=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if on_progress:
            on_progress(100, "Aggiornamento pronto! Riavvio...")
        if on_request_restart:
            on_request_restart()
        return {"restarting": True, "method": "macos_app_swap"}

    raise RuntimeError(f"Modalità di installazione non supportata per auto-aggiornamento: {kind}")


def _schedule_source_relaunch(app_dir: Path) -> None:
    app_py = app_dir / "app.py"
    if sys.platform == "win32":
        py = Path(sys.executable)
        pyw = py.with_name("pythonw.exe")
        interp = pyw if pyw.is_file() else py
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) | getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
        subprocess.Popen(
            [str(interp), str(app_py)],
            cwd=str(app_dir),
            creationflags=flags,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        subprocess.Popen(
            [sys.executable, str(app_py)],
            cwd=str(app_dir),
            start_new_session=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
