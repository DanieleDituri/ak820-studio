"""
Software Rotary Knob Remapper for AJAZZ AK820 Pro.

Why software-based?
On the AK820 Pro stock firmware (0C45:8009 / 0C45:800A / 0C45:FDFD), the physical
rotary encoder is hard-wired to emit standard HID Consumer Control events
(Volume Up / Volume Down / Mute) and is not exposed in the 576-byte remappable
key table. On Windows, this module uses a lightweight WH_KEYBOARD_LL hook (zero
admin rights, <0.1 ms callback via a separate SendInput worker thread) to remap
the knob cleanly while AK820 Studio is running.
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import queue
import sys
import threading
from typing import Optional

KNOB_ACTIONS: list[dict[str, str]] = [
    {"id": "vol_up",     "it": "Volume +",              "en": "Volume Up"},
    {"id": "vol_down",   "it": "Volume −",              "en": "Volume Down"},
    {"id": "vol_mute",   "it": "Muto / Riattiva audio", "en": "Mute / Unmute"},
    {"id": "media_next", "it": "Traccia successiva",    "en": "Next Track"},
    {"id": "media_prev", "it": "Traccia precedente",    "en": "Previous Track"},
    {"id": "media_play", "it": "Play / Pausa",          "en": "Play / Pause"},
    {"id": "scroll_up",  "it": "Scorri pagina su",      "en": "Scroll Up"},
    {"id": "scroll_dn",  "it": "Scorri pagina giù",     "en": "Scroll Down"},
    {"id": "zoom_in",    "it": "Zoom avanti (Ctrl +)",  "en": "Zoom In (Ctrl +)"},
    {"id": "zoom_out",   "it": "Zoom indietro (Ctrl −)","en": "Zoom Out (Ctrl −)"},
    {"id": "zoom_reset", "it": "Reset Zoom (Ctrl 0)",   "en": "Reset Zoom (Ctrl 0)"},
    {"id": "undo",       "it": "Annulla (Ctrl + Z)",    "en": "Undo (Ctrl + Z)"},
    {"id": "redo",       "it": "Ripeti (Ctrl + Y)",     "en": "Redo (Ctrl + Y)"},
    {"id": "save",       "it": "Salva (Ctrl + S)",      "en": "Save (Ctrl + S)"},
    {"id": "tab_next",   "it": "Scheda successiva",     "en": "Next Tab (Ctrl+Tab)"},
    {"id": "tab_prev",   "it": "Scheda precedente",     "en": "Prev Tab (Ctrl+Shift+Tab)"},
    {"id": "tab_close",  "it": "Chiudi scheda (Ctrl+W)","en": "Close Tab (Ctrl+W)"},
    {"id": "arrow_right","it": "Freccia Destra →",      "en": "Right Arrow →"},
    {"id": "arrow_left", "it": "Freccia Sinistra ←",    "en": "Left Arrow ←"},
    {"id": "space",      "it": "Spazio",                "en": "Space"},
    {"id": "none",       "it": "Nessuna azione",        "en": "Disabled (No Action)"},
]

KNOB_PRESETS: dict[str, dict[str, str]] = {
    "default": {"cw": "vol_up",     "ccw": "vol_down",   "press": "vol_mute"},
    "media":   {"cw": "media_next", "ccw": "media_prev", "press": "media_play"},
    "scroll":  {"cw": "scroll_dn",  "ccw": "scroll_up",  "press": "media_play"},
    "zoom":    {"cw": "zoom_in",    "ccw": "zoom_out",   "press": "zoom_reset"},
    "edit":    {"cw": "redo",       "ccw": "undo",       "press": "save"},
    "tabs":    {"cw": "tab_next",   "ccw": "tab_prev",   "press": "tab_close"},
    "timeline":{"cw": "arrow_right","ccw": "arrow_left", "press": "space"},
}


if sys.platform == "win32":
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32

    WH_KEYBOARD_LL = 13
    WM_KEYDOWN = 0x0100
    WM_KEYUP = 0x0101
    WM_SYSKEYDOWN = 0x0104
    WM_SYSKEYUP = 0x0105
    WM_QUIT = 0x0012
    LLKHF_INJECTED = 0x10

    VK_VOLUME_MUTE = 0xAD
    VK_VOLUME_DOWN = 0xAE
    VK_VOLUME_UP = 0xAF

    VK_CONTROL = 0x11
    VK_SHIFT = 0x10
    VK_TAB = 0x09
    VK_SPACE = 0x20
    VK_LEFT = 0x25
    VK_RIGHT = 0x27
    VK_MEDIA_NEXT_TRACK = 0xB0
    VK_MEDIA_PREV_TRACK = 0xB1
    VK_MEDIA_PLAY_PAUSE = 0xB3
    VK_OEM_PLUS = 0xBB
    VK_OEM_MINUS = 0xBD

    INPUT_MOUSE = 0
    INPUT_KEYBOARD = 1
    KEYEVENTF_KEYUP = 0x0002
    MOUSEEVENTF_WHEEL = 0x0800
    WHEEL_DELTA = 120

    ULONG_PTR = ctypes.c_size_t
    LRESULT = ctypes.c_ssize_t

    class KBDLLHOOKSTRUCT(ctypes.Structure):
        _fields_ = [
            ("vkCode", wintypes.DWORD),
            ("scanCode", wintypes.DWORD),
            ("flags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ULONG_PTR),
        ]

    class MOUSEINPUT(ctypes.Structure):
        _fields_ = [
            ("dx", wintypes.LONG),
            ("dy", wintypes.LONG),
            ("mouseData", wintypes.DWORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ULONG_PTR),
        ]

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [
            ("wVk", wintypes.WORD),
            ("wScan", wintypes.WORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ULONG_PTR),
        ]

    class HARDWAREINPUT(ctypes.Structure):
        _fields_ = [
            ("uMsg", wintypes.DWORD),
            ("wParamL", wintypes.WORD),
            ("wParamH", wintypes.WORD),
        ]

    class _INPUT_UNION(ctypes.Union):
        _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT), ("hi", HARDWAREINPUT)]

    class INPUT(ctypes.Structure):
        _fields_ = [("type", wintypes.DWORD), ("u", _INPUT_UNION)]

    HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)

    user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wintypes.HINSTANCE, wintypes.DWORD]
    user32.SetWindowsHookExW.restype = ctypes.c_void_p
    user32.UnhookWindowsHookEx.argtypes = [ctypes.c_void_p]
    user32.UnhookWindowsHookEx.restype = wintypes.BOOL
    user32.CallNextHookEx.argtypes = [ctypes.c_void_p, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]
    user32.CallNextHookEx.restype = LRESULT
    user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
    user32.GetMessageW.restype = wintypes.BOOL
    user32.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.PostThreadMessageW.restype = wintypes.BOOL
    user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
    user32.SendInput.restype = wintypes.UINT
    kernel32.GetCurrentThreadId.restype = wintypes.DWORD

    def _send_inputs(items: list[INPUT]) -> None:
        if not items:
            return
        arr = (INPUT * len(items))(*items)
        user32.SendInput(len(items), arr, ctypes.sizeof(INPUT))

    def _key_input(vk: int, up: bool = False) -> INPUT:
        inp = INPUT()
        inp.type = INPUT_KEYBOARD
        inp.u.ki.wVk = vk
        inp.u.ki.dwFlags = KEYEVENTF_KEYUP if up else 0
        return inp

    def _send_combo(mods: list[int], vk: int) -> None:
        seq = [_key_input(m, False) for m in mods]
        seq.append(_key_input(vk, False))
        seq.append(_key_input(vk, True))
        seq.extend(_key_input(m, True) for m in reversed(mods))
        _send_inputs(seq)

    def _send_wheel(delta: int) -> None:
        inp = INPUT()
        inp.type = INPUT_MOUSE
        inp.u.mi.mouseData = ctypes.c_uint32(delta).value
        inp.u.mi.dwFlags = MOUSEEVENTF_WHEEL
        _send_inputs([inp])

    def _execute_action(action_id: str) -> None:
        if action_id == "none":
            return
        elif action_id == "vol_up":
            _send_combo([], VK_VOLUME_UP)
        elif action_id == "vol_down":
            _send_combo([], VK_VOLUME_DOWN)
        elif action_id == "vol_mute":
            _send_combo([], VK_VOLUME_MUTE)
        elif action_id == "media_next":
            _send_combo([], VK_MEDIA_NEXT_TRACK)
        elif action_id == "media_prev":
            _send_combo([], VK_MEDIA_PREV_TRACK)
        elif action_id == "media_play":
            _send_combo([], VK_MEDIA_PLAY_PAUSE)
        elif action_id == "scroll_up":
            _send_wheel(WHEEL_DELTA * 2)
        elif action_id == "scroll_dn":
            _send_wheel(-WHEEL_DELTA * 2)
        elif action_id == "zoom_in":
            _send_combo([VK_CONTROL], VK_OEM_PLUS)
        elif action_id == "zoom_out":
            _send_combo([VK_CONTROL], VK_OEM_MINUS)
        elif action_id == "zoom_reset":
            _send_combo([VK_CONTROL], ord("0"))
        elif action_id == "undo":
            _send_combo([VK_CONTROL], ord("Z"))
        elif action_id == "redo":
            _send_combo([VK_CONTROL], ord("Y"))
        elif action_id == "save":
            _send_combo([VK_CONTROL], ord("S"))
        elif action_id == "tab_next":
            _send_combo([VK_CONTROL], VK_TAB)
        elif action_id == "tab_prev":
            _send_combo([VK_CONTROL, VK_SHIFT], VK_TAB)
        elif action_id == "tab_close":
            _send_combo([VK_CONTROL], ord("W"))
        elif action_id == "arrow_right":
            _send_combo([], VK_RIGHT)
        elif action_id == "arrow_left":
            _send_combo([], VK_LEFT)
        elif action_id == "space":
            _send_combo([], VK_SPACE)


class KnobRemapper:
    """Manages optional Windows software remapping of the AK820 Pro rotary knob."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._enabled = False
        self._preset = "default"
        self._cw = "vol_up"
        self._ccw = "vol_down"
        self._press = "vol_mute"
        self._hook_thread: Optional[threading.Thread] = None
        self._hook_tid: Optional[int] = None
        self._hook_handle: Optional[int] = None
        self._hook_proc_ref = None
        self._action_queue: queue.Queue[Optional[str]] = queue.Queue()
        self._worker_thread: Optional[threading.Thread] = None

    @property
    def supported(self) -> bool:
        return sys.platform == "win32"

    def get_config(self) -> dict:
        with self._lock:
            return {
                "supported": self.supported,
                "enabled": self._enabled,
                "preset": self._preset,
                "cw": self._cw,
                "ccw": self._ccw,
                "press": self._press,
            }

    def configure(self, enabled: bool, preset: str, cw: str, ccw: str, press: str) -> dict:
        with self._lock:
            self._preset = preset or "custom"
            self._cw = cw or "vol_up"
            self._ccw = ccw or "vol_down"
            self._press = press or "vol_mute"
            is_default_mapping = (
                self._cw == "vol_up" and self._ccw == "vol_down" and self._press == "vol_mute"
            )
            should_run = bool(enabled) and not is_default_mapping and self.supported
            self._enabled = bool(enabled) and not is_default_mapping

            if should_run:
                self._start_locked()
            else:
                self._stop_locked()

            return {
                "supported": self.supported,
                "enabled": self._enabled,
                "preset": self._preset,
                "cw": self._cw,
                "ccw": self._ccw,
                "press": self._press,
            }

    def stop(self) -> None:
        with self._lock:
            self._enabled = False
            self._stop_locked()

    def _start_locked(self) -> None:
        if not self.supported:
            return
        if self._hook_thread and self._hook_thread.is_alive():
            return

        self._action_queue = queue.Queue()
        self._worker_thread = threading.Thread(target=self._dispatch_worker, daemon=True)
        self._worker_thread.start()

        ready = threading.Event()
        self._hook_thread = threading.Thread(target=self._hook_loop, args=(ready,), daemon=True)
        self._hook_thread.start()
        ready.wait(timeout=2.0)

    def _stop_locked(self) -> None:
        if self.supported and self._hook_tid:
            user32.PostThreadMessageW(self._hook_tid, WM_QUIT, 0, 0)
        if self._hook_thread and self._hook_thread.is_alive():
            self._hook_thread.join(timeout=1.5)
        self._hook_thread = None
        self._hook_tid = None
        self._hook_handle = None
        self._hook_proc_ref = None
        if self._worker_thread and self._worker_thread.is_alive():
            self._action_queue.put(None)
            self._worker_thread.join(timeout=1.0)
        self._worker_thread = None

    def _dispatch_worker(self) -> None:
        while True:
            act = self._action_queue.get()
            if act is None:
                break
            try:
                _execute_action(act)
            except Exception:
                pass

    def _hook_loop(self, ready: threading.Event) -> None:
        self._hook_tid = int(kernel32.GetCurrentThreadId())

        def low_level_cb(nCode: int, wParam: int, lParam: int) -> int:
            if nCode == 0 and self._enabled:
                kb = ctypes.cast(lParam, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
                if not (kb.flags & LLKHF_INJECTED):
                    vk = kb.vkCode
                    if vk in (VK_VOLUME_UP, VK_VOLUME_DOWN, VK_VOLUME_MUTE):
                        if wParam in (WM_KEYDOWN, WM_SYSKEYDOWN):
                            if vk == VK_VOLUME_UP:
                                self._action_queue.put(self._cw)
                            elif vk == VK_VOLUME_DOWN:
                                self._action_queue.put(self._ccw)
                            elif vk == VK_VOLUME_MUTE:
                                self._action_queue.put(self._press)
                            return 1  # Suppress original volume event
                        elif wParam in (WM_KEYUP, WM_SYSKEYUP):
                            return 1
            return user32.CallNextHookEx(self._hook_handle, nCode, wParam, lParam)

        self._hook_proc_ref = HOOKPROC(low_level_cb)
        self._hook_handle = user32.SetWindowsHookExW(WH_KEYBOARD_LL, self._hook_proc_ref, None, 0)
        ready.set()
        if not self._hook_handle:
            return

        msg = wintypes.MSG()
        try:
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                pass
        finally:
            if self._hook_handle:
                user32.UnhookWindowsHookEx(self._hook_handle)
                self._hook_handle = None


KNOB_REMAPPER = KnobRemapper()
