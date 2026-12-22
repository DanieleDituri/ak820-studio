"""
Local HTTP REST API + static file server for AK820 Studio.
Pure Python stdlib (http.server) + Pillow + Win32 HID backend.
"""

from __future__ import annotations

import base64
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
import sys
import threading
import traceback
from typing import Any, Optional
from urllib.parse import urlparse

from hid_transport import ConnectionMode, enumerate_ajazz_devices, open_ajazz_session
from knob_hook import KNOB_ACTIONS, KNOB_PRESETS, KNOB_REMAPPER
import protocol
import screen_gen
from tray_win32 import is_autostart_enabled, set_autostart
import updater
from version import APP_VERSION, RELEASES_PAGE_URL


def _resolve_static_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "static"  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent / "static"


def _is_permanent_install() -> bool:
    if sys.platform != "win32":
        return False
    base = str(Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent).lower()
    return ("\\appdata\\local\\programs\\ak820 studio" in base) or ("\\program files" in base)


def _resolve_state_file() -> Path:
    # Permanent installs store user_state.json in AppData so upgrades never wipe profiles.
    # Portable runs keep user_state.json next to the executable if writable.
    if not _is_permanent_install():
        base = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
        candidate = base / "user_state.json"
        try:
            base.mkdir(parents=True, exist_ok=True)
            test_file = base / ".ak820_write_test"
            test_file.write_text("ok", encoding="utf-8")
            test_file.unlink(missing_ok=True)
            return candidate
        except OSError:
            pass

    if sys.platform == "win32":
        cfg = Path(os.environ.get("APPDATA", Path.home())) / "AK820 Studio"
    elif sys.platform == "darwin":
        cfg = Path.home() / "Library" / "Application Support" / "AK820 Studio"
    else:
        cfg = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "ak820-studio"
    cfg.mkdir(parents=True, exist_ok=True)
    return cfg / "user_state.json"


STATIC_DIR = _resolve_static_dir()
STATE_FILE = _resolve_state_file()

_HID_LOCK = threading.Lock()

# Shared progress tracker for long-running uploads (TFT screen / Per-Key)
_TASK_LOCK = threading.Lock()
_TASK_STATE: dict[str, Any] = {
    "running": False,
    "kind": None,
    "percent": 0,
    "message": "",
    "error": None,
    "done": False,
}

# Cache last prepared TFT frames in memory so Preview -> Upload is instant & exact
_PREVIEW_LOCK = threading.Lock()
_LAST_FRAMES: list[tuple[Any, int]] = []
_LAST_PREVIEW_URL: str = ""

# Update cache + shutdown hook registered by app.py
_UPDATE_LOCK = threading.Lock()
_UPDATE_CACHE: Optional[dict[str, Any]] = None
_ON_RESTART_REQUEST: Optional[Any] = None


def set_restart_callback(cb: Any) -> None:
    global _ON_RESTART_REQUEST
    _ON_RESTART_REQUEST = cb


def get_cached_update() -> Optional[dict[str, Any]]:
    with _UPDATE_LOCK:
        return dict(_UPDATE_CACHE) if _UPDATE_CACHE else None


def check_updates_now(auto_install_if_enabled: bool = False) -> dict[str, Any]:
    global _UPDATE_CACHE
    info = updater.check_for_updates()
    with _UPDATE_LOCK:
        _UPDATE_CACHE = info
    if auto_install_if_enabled and info.get("update_available") and info.get("can_self_update"):
        st = _load_state()
        if st.get("auto_install_updates", False):
            _start_self_update_thread(info)
    return info


def _start_self_update_thread(info: dict[str, Any]) -> None:
    def worker() -> None:
        try:
            _set_task(
                running=True,
                kind="update",
                percent=2,
                message="Preparazione aggiornamento...",
                error=None,
                done=False,
            )

            def trigger_exit() -> None:
                def delayed() -> None:
                    import time

                    time.sleep(1.0)
                    if _ON_RESTART_REQUEST:
                        _ON_RESTART_REQUEST()
                    else:
                        os._exit(0)

                threading.Thread(target=delayed, daemon=True).start()

            updater.apply_update(
                info,
                on_progress=lambda pct, msg: _set_task(percent=pct, message=msg),
                on_request_restart=trigger_exit,
            )
            _set_task(
                running=False,
                percent=100,
                message="Aggiornamento scaricato! Riavvio in corso...",
                done=True,
                error=None,
            )
        except Exception as exc:
            _set_task(running=False, error=str(exc), message=str(exc), done=True)

    threading.Thread(target=worker, daemon=True).start()


def _set_task(**kwargs: Any) -> None:
    with _TASK_LOCK:
        _TASK_STATE.update(kwargs)


def _get_task() -> dict[str, Any]:
    with _TASK_LOCK:
        return dict(_TASK_STATE)


def _load_state() -> dict[str, Any]:
    defaults: dict[str, Any] = {
        "language": "it",
        "keep_in_tray": False,
        "auto_check_updates": True,
        "auto_install_updates": False,
        "lighting": {
            "mode": 0x0B,
            "color": "#00E5FF",
            "rainbow": True,
            "brightness": 5,
            "speed": 3,
            "direction": 0,
        },
        "per_key": {
            "brightness": 5,
            "colors": {},
        },
        "knob": {
            "enabled": False,
            "preset": "default",
            "cw": "vol_up",
            "ccw": "vol_down",
            "press": "vol_mute",
        },
        "system": {
            "disable_win": False,
            "disable_alt_f4": False,
            "disable_alt_tab": False,
            "fn_toggle": False,
            "sleep_time": 2,
            "response_level": 2,
        },
        "profiles": [],
    }
    if STATE_FILE.exists():
        try:
            loaded = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                defaults.update(loaded)
        except Exception:
            pass
    return defaults


def _save_state(state: dict[str, Any]) -> None:
    try:
        STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    s = (hex_color or "#FFFFFF").strip().lstrip("#")
    if len(s) == 6:
        try:
            return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
        except ValueError:
            pass
    return 255, 255, 255


def _get_device_status(query_batt: bool = True) -> dict[str, Any]:
    devices, bt_seen = enumerate_ajazz_devices()
    usb_ctrl = next((d for d in devices if d.is_usb_control), None)
    usb_bulk = next((d for d in devices if d.is_usb_screen_bulk), None)
    wireless = next((d for d in devices if d.is_wireless_vendor), None)

    connected = usb_ctrl is not None or wireless is not None
    mode = None
    vid_pid = None
    product = None
    has_screen_usb = False
    battery = None
    awake = None

    if usb_ctrl is not None:
        mode = ConnectionMode.USB_WIRED.value
        vid_pid = f"{usb_ctrl.vid:04X}:{usb_ctrl.pid:04X}"
        product = usb_ctrl.product or "AJAZZ AK820 Pro (USB)"
        has_screen_usb = usb_bulk is not None
        awake = True
    elif wireless is not None:
        mode = ConnectionMode.WIRELESS_24G.value
        vid_pid = f"{wireless.vid:04X}:{wireless.pid:04X}"
        product = wireless.product or "AJAZZ AK820 Pro (2.4 GHz)"
        if query_batt and _HID_LOCK.acquire(blocking=False):
            try:
                with open_ajazz_session(ConnectionMode.WIRELESS_24G) as sess:
                    battery = protocol.query_battery(sess)
                    awake = battery is not None
            except Exception:
                awake = False
            finally:
                _HID_LOCK.release()

    return {
        "connected": connected,
        "mode": mode,
        "vid_pid": vid_pid,
        "product": product,
        "has_screen_usb": has_screen_usb,
        "bluetooth_only": (not connected) and bt_seen,
        "battery": battery,
        "awake": awake,
    }


def _start_screen_upload_thread(frames: list[tuple[Any, int]], slot_id: int) -> None:
    def worker() -> None:
        try:
            _set_task(running=True, kind="screen", percent=2, message="Codifica RGB565 in corso...", error=None, done=False)
            rgb565_frames = screen_gen.frames_to_rgb565_list(frames)
            buf = protocol.build_screen_buffer(rgb565_frames)

            with _HID_LOCK:
                with open_ajazz_session() as sess:
                    protocol.upload_screen(
                        sess,
                        buf,
                        slot_id=slot_id,
                        on_progress=lambda pct, msg: _set_task(percent=pct, message=msg),
                    )
            _set_task(running=False, percent=100, message="Schermino aggiornato con successo!", done=True, error=None)
        except Exception as exc:
            _set_task(running=False, error=str(exc), message=str(exc), done=True)

    threading.Thread(target=worker, daemon=True).start()


def _start_per_key_upload_thread(key_colors: dict[int, tuple[int, int, int]], brightness: int) -> None:
    def worker() -> None:
        try:
            _set_task(running=True, kind="per_key", percent=2, message="Invio mappa colori tasto-per-tasto...", error=None, done=False)
            with _HID_LOCK:
                with open_ajazz_session() as sess:
                    protocol.set_per_key_lighting(
                        sess,
                        key_colors,
                        brightness=brightness,
                        on_progress=lambda pct: _set_task(percent=pct, message=f"Invio colori tasti... {pct}%"),
                    )
            _set_task(running=False, percent=100, message="Colori tasto-per-tasto applicati!", done=True, error=None)
        except Exception as exc:
            _set_task(running=False, error=str(exc), message=str(exc), done=True)

    threading.Thread(target=worker, daemon=True).start()


class AK820Handler(BaseHTTPRequestHandler):
    server_version = "AK820Studio/1.0"

    def log_message(self, format: str, *args: Any) -> None:
        # Keep console quiet unless AK820_DEBUG=1
        if os.environ.get("AK820_DEBUG"):
            super().log_message(format, *args)

    def _send_json(self, obj: Any, status: int = 200) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length <= 0:
            return {}
        if length > 25 * 1024 * 1024:
            raise ValueError("File troppo grande (limite 25 MB).")
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/meta":
            st = _load_state()
            self._send_json(
                {
                    "version": APP_VERSION,
                    "releases_url": RELEASES_PAGE_URL,
                    "install_kind": updater.detect_install_kind(),
                    "update_info": get_cached_update(),
                    "modes": protocol.LIGHTING_MODES,
                    "keys": protocol.AK820_KEYS,
                    "knob_actions": KNOB_ACTIONS,
                    "knob_presets": KNOB_PRESETS,
                    "knob_status": KNOB_REMAPPER.get_config(),
                    "platform": sys.platform,
                    "autostart": is_autostart_enabled(),
                    "is_installed": _is_permanent_install(),
                    "state_path": str(STATE_FILE),
                    "state": st,
                    "screen": {
                        "width": protocol.SCREEN_WIDTH,
                        "height": protocol.SCREEN_HEIGHT,
                        "max_frames": protocol.SCREEN_MAX_FRAMES,
                    },
                }
            )
            return

        if path == "/api/update/check":
            try:
                info = check_updates_now(auto_install_if_enabled=False)
                self._send_json(info)
            except Exception as exc:
                self._send_json(
                    {
                        "ok": False,
                        "current_version": APP_VERSION,
                        "update_available": False,
                        "error": str(exc),
                    },
                    status=200,
                )
            return

        if path == "/api/status":
            query_batt = "nobatt" not in (parsed.query or "")
            self._send_json(_get_device_status(query_batt=query_batt))
            return

        if path == "/api/task":
            self._send_json(_get_task())
            return

        # Serve static frontend files
        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        file_path = (STATIC_DIR / rel).resolve()
        if not str(file_path).startswith(str(STATIC_DIR.resolve())) or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File non trovato")
            return

        ctype, _ = mimetypes.guess_type(str(file_path))
        if not ctype:
            ctype = "application/octet-stream"
        data = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{ctype}; charset=utf-8" if ctype.startswith("text/") or "javascript" in ctype else ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        global _LAST_FRAMES, _LAST_PREVIEW_URL

        try:
            body = self._read_json()

            if path == "/api/lighting":
                mode = int(body.get("mode", 1))
                color_hex = str(body.get("color", "#00E5FF"))
                r, g, b = _hex_to_rgb(color_hex)
                rainbow = bool(body.get("rainbow", False))
                brightness = int(body.get("brightness", 5))
                speed = int(body.get("speed", 3))
                direction = int(body.get("direction", 0))

                with _HID_LOCK:
                    with open_ajazz_session() as sess:
                        protocol.set_lighting(sess, mode, r, g, b, rainbow, brightness, speed, direction)

                st = _load_state()
                st["lighting"] = {
                    "mode": mode,
                    "color": color_hex,
                    "rainbow": rainbow,
                    "brightness": brightness,
                    "speed": speed,
                    "direction": direction,
                }
                _save_state(st)
                self._send_json({"ok": True, "message": "Illuminazione RGB aggiornata!"})
                return

            if path == "/api/per-key":
                if _get_task().get("running"):
                    self._send_json({"ok": False, "error": "Un trasferimento è già in corso. Attendi il completamento."}, status=409)
                    return

                brightness = int(body.get("brightness", 5))
                colors_map: dict[str, str] = body.get("colors", {})
                parsed_colors: dict[int, tuple[int, int, int]] = {}
                for k_str, hex_val in colors_map.items():
                    try:
                        parsed_colors[int(k_str)] = _hex_to_rgb(hex_val)
                    except ValueError:
                        continue

                st = _load_state()
                st["per_key"] = {"brightness": brightness, "colors": colors_map}
                _save_state(st)

                _start_per_key_upload_thread(parsed_colors, brightness)
                self._send_json({"ok": True, "started": True})
                return

            if path == "/api/clock/sync":
                with _HID_LOCK:
                    with open_ajazz_session() as sess:
                        protocol.sync_clock(sess, datetime.now(), slot_id=1)
                now_str = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                self._send_json({"ok": True, "message": f"Orologio sincronizzato ({now_str})!"})
                return

            if path == "/api/system":
                disable_win = bool(body.get("disable_win", False))
                disable_alt_f4 = bool(body.get("disable_alt_f4", False))
                disable_alt_tab = bool(body.get("disable_alt_tab", False))
                fn_toggle = bool(body.get("fn_toggle", False))
                sleep_time = int(body.get("sleep_time", 2))
                response_level = int(body.get("response_level", 2))

                with _HID_LOCK:
                    with open_ajazz_session() as sess:
                        protocol.set_system_settings(
                            sess,
                            disable_win=disable_win,
                            disable_alt_f4=disable_alt_f4,
                            disable_alt_tab=disable_alt_tab,
                            fn_toggle=fn_toggle,
                            sleep_time=sleep_time,
                            response_level=response_level,
                        )

                st = _load_state()
                st["system"] = {
                    "disable_win": disable_win,
                    "disable_alt_f4": disable_alt_f4,
                    "disable_alt_tab": disable_alt_tab,
                    "fn_toggle": fn_toggle,
                    "sleep_time": sleep_time,
                    "response_level": response_level,
                }
                _save_state(st)
                self._send_json({"ok": True, "message": "Impostazioni tastiera salvate!"})
                return

            if path == "/api/screen/preview-media":
                data_b64 = str(body.get("data_base64", ""))
                if "," in data_b64:
                    data_b64 = data_b64.split(",", 1)[1]
                raw = base64.b64decode(data_b64)
                frames = screen_gen.decode_uploaded_media(
                    raw,
                    fit_mode=str(body.get("fit_mode", "cover")),
                    bg_hex=str(body.get("bg_hex", "#000000")),
                    brightness=float(body.get("brightness", 1.0)),
                    contrast=float(body.get("contrast", 1.0)),
                    sharpness=float(body.get("sharpness", 1.0)),
                    speed_mult=float(body.get("speed_mult", 1.0)),
                    max_frames=int(body.get("max_frames", 45)),
                )
                preview_url = screen_gen.frames_to_preview_data_url(frames)
                with _PREVIEW_LOCK:
                    _LAST_FRAMES = frames
                    _LAST_PREVIEW_URL = preview_url
                est_kb = round((256 + len(frames) * 32768) / 1024, 1)
                self._send_json(
                    {
                        "ok": True,
                        "preview": preview_url,
                        "frame_count": len(frames),
                        "size_kb": est_kb,
                    }
                )
                return

            if path == "/api/screen/preview-procedural":
                frames = screen_gen.generate_procedural(
                    kind=str(body.get("kind", "matrix")),
                    primary_hex=str(body.get("primary_hex", "#00E5FF")),
                    secondary_hex=str(body.get("secondary_hex", "#FF00AA")),
                    bg_hex=str(body.get("bg_hex", "#05070D")),
                    frame_count=int(body.get("frame_count", 24)),
                    fps=int(body.get("fps", 12)),
                    text=str(body.get("text", "AK820 PRO")),
                    subtext=str(body.get("subtext", "")),
                )
                preview_url = screen_gen.frames_to_preview_data_url(frames)
                with _PREVIEW_LOCK:
                    _LAST_FRAMES = frames
                    _LAST_PREVIEW_URL = preview_url
                est_kb = round((256 + len(frames) * 32768) / 1024, 1)
                self._send_json(
                    {
                        "ok": True,
                        "preview": preview_url,
                        "frame_count": len(frames),
                        "size_kb": est_kb,
                    }
                )
                return

            if path == "/api/screen/preview-pixel":
                grid = body.get("grid", [])
                frames = screen_gen.decode_pixel_grid(grid)
                preview_url = screen_gen.frames_to_preview_data_url(frames)
                with _PREVIEW_LOCK:
                    _LAST_FRAMES = frames
                    _LAST_PREVIEW_URL = preview_url
                self._send_json(
                    {
                        "ok": True,
                        "preview": preview_url,
                        "frame_count": 1,
                        "size_kb": 32.3,
                    }
                )
                return

            if path == "/api/screen/upload":
                if _get_task().get("running"):
                    self._send_json({"ok": False, "error": "Un caricamento è già in corso."}, status=409)
                    return

                with _PREVIEW_LOCK:
                    frames = list(_LAST_FRAMES)
                if not frames:
                    self._send_json(
                        {"ok": False, "error": "Carica prima un'immagine/GIF o genera un'animazione nell'anteprima."},
                        status=400,
                    )
                    return

                slot_id = max(1, min(int(body.get("slot_id", 1)), 10))
                _start_screen_upload_thread(frames, slot_id)
                self._send_json({"ok": True, "started": True, "frame_count": len(frames)})
                return

            if path == "/api/profiles/save":
                name = str(body.get("name", "")).strip()[:40]
                if not name:
                    self._send_json({"ok": False, "error": "Inserisci un nome per il profilo."}, status=400)
                    return
                st = _load_state()
                profiles = [p for p in st.get("profiles", []) if p.get("name") != name]
                profiles.insert(
                    0,
                    {
                        "name": name,
                        "saved_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
                        "lighting": body.get("lighting", st.get("lighting")),
                        "per_key": body.get("per_key", st.get("per_key")),
                        "system": body.get("system", st.get("system")),
                    },
                )
                st["profiles"] = profiles[:25]
                _save_state(st)
                self._send_json({"ok": True, "profiles": st["profiles"]})
                return

            if path == "/api/profiles/delete":
                name = str(body.get("name", "")).strip()
                st = _load_state()
                st["profiles"] = [p for p in st.get("profiles", []) if p.get("name") != name]
                _save_state(st)
                self._send_json({"ok": True, "profiles": st["profiles"]})
                return

            if path == "/api/knob":
                enabled = bool(body.get("enabled", False))
                preset = str(body.get("preset", "custom"))
                cw = str(body.get("cw", "vol_up"))
                ccw = str(body.get("ccw", "vol_down"))
                press = str(body.get("press", "vol_mute"))
                cfg = KNOB_REMAPPER.configure(enabled=enabled, preset=preset, cw=cw, ccw=ccw, press=press)
                st = _load_state()
                st["knob"] = {
                    "enabled": cfg["enabled"],
                    "preset": cfg["preset"],
                    "cw": cfg["cw"],
                    "ccw": cfg["ccw"],
                    "press": cfg["press"],
                }
                _save_state(st)
                self._send_json({"ok": True, "knob": cfg})
                return

            if path == "/api/preferences":
                st = _load_state()
                if "language" in body:
                    lang = str(body.get("language", "it")).lower()
                    st["language"] = lang if lang in ("it", "en") else "it"
                if "keep_in_tray" in body:
                    st["keep_in_tray"] = bool(body.get("keep_in_tray", False))
                if "auto_check_updates" in body:
                    st["auto_check_updates"] = bool(body.get("auto_check_updates", True))
                if "auto_install_updates" in body:
                    st["auto_install_updates"] = bool(body.get("auto_install_updates", False))
                autostart_val = is_autostart_enabled()
                if "autostart" in body and sys.platform == "win32":
                    autostart_val = set_autostart(bool(body.get("autostart", False)))
                _save_state(st)
                self._send_json(
                    {
                        "ok": True,
                        "language": st["language"],
                        "keep_in_tray": st.get("keep_in_tray", False),
                        "auto_check_updates": st.get("auto_check_updates", True),
                        "auto_install_updates": st.get("auto_install_updates", False),
                        "autostart": autostart_val,
                    }
                )
                return

            if path == "/api/update/install":
                if _get_task().get("running"):
                    self._send_json({"ok": False, "error": "Un'operazione è già in corso."}, status=409)
                    return
                info = get_cached_update()
                if not info or not info.get("update_available"):
                    info = check_updates_now(auto_install_if_enabled=False)
                if not info.get("update_available"):
                    self._send_json({"ok": False, "error": "Hai già l'ultima versione installata."}, status=400)
                    return
                if not info.get("can_self_update"):
                    self._send_json(
                        {
                            "ok": False,
                            "error": "Auto-aggiornamento non disponibile per questa installazione. Scarica la release da GitHub.",
                            "release_url": info.get("release_url"),
                        },
                        status=400,
                    )
                    return
                _start_self_update_thread(info)
                self._send_json({"ok": True, "started": True, "version": info.get("latest_version")})
                return

            self._send_json({"ok": False, "error": "Endpoint non trovato."}, status=404)

        except Exception as exc:
            if os.environ.get("AK820_DEBUG"):
                traceback.print_exc()
            self._send_json({"ok": False, "error": str(exc)}, status=500)


def create_server(host: str = "127.0.0.1", port: int = 0) -> ThreadingHTTPServer:
    # Restore saved software knob remapping if enabled
    try:
        st = _load_state()
        kb = st.get("knob") or {}
        if kb.get("enabled"):
            KNOB_REMAPPER.configure(
                enabled=True,
                preset=str(kb.get("preset", "custom")),
                cw=str(kb.get("cw", "vol_up")),
                ccw=str(kb.get("ccw", "vol_down")),
                press=str(kb.get("press", "vol_mute")),
            )
    except Exception:
        pass
    return ThreadingHTTPServer((host, port), AK820Handler)
