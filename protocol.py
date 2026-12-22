"""
AJAZZ AK820 Pro HID protocol implementation (USB Wired + 2.4 GHz Dongle).
Cross-verified against official DeviceDriver.exe v1.0.0.5 protocol specs:
- Lighting modes (20 built-in effects + Off + Per-Key Custom 0x80)
- Per-key RGB (81-key AK820 Pro layout, 576-byte table)
- TFT 0.85" 128x128 RGB565 static image & animated GIF upload (up to 140 frames)
- Hardware clock sync
- System settings (sleep timer, debounce response level, Win/Alt+F4/Alt+Tab lock, Fn toggle)
- Battery level query (2.4 GHz)
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import time
from typing import Callable, Optional

from hid_transport import AjazzHidSession, ConnectionMode, HighResTimer

SCREEN_WIDTH = 128
SCREEN_HEIGHT = 128
SCREEN_HEADER_LEN = 256
SCREEN_FRAME_BYTES = SCREEN_WIDTH * SCREEN_HEIGHT * 2  # 32768 bytes
SCREEN_MAX_FRAMES = 140
PER_KEY_BUFFER_LEN = 576  # 144 * 4 bytes

# Verified mode table (0x00..0x13 + 0x80 custom per-key)
LIGHTING_MODES: list[dict] = [
    {"id": 0x00, "key": "off",        "label": "Spento",          "label_en": "Off",          "color": False, "rainbow": False, "brightness": False, "speed": False, "axis": None},
    {"id": 0x01, "key": "static",     "label": "Colore Fisso",    "label_en": "Static",       "color": True,  "rainbow": True,  "brightness": True,  "speed": False, "axis": None},
    {"id": 0x07, "key": "breath",     "label": "Respiro",         "label_en": "Breathing",    "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": None},
    {"id": 0x0B, "key": "rolling",    "label": "Onda Arcobaleno", "label_en": "Wave",         "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": "horizontal"},
    {"id": 0x08, "key": "spectrum",   "label": "Ciclo Spettro",   "label_en": "Spectrum",     "color": False, "rainbow": False, "brightness": True,  "speed": True,  "axis": None},
    {"id": 0x06, "key": "colourful",  "label": "Multicolore",     "label_en": "Colourful",    "color": False, "rainbow": False, "brightness": True,  "speed": True,  "axis": None},
    {"id": 0x02, "key": "single_on",  "label": "Scia Tasto",      "label_en": "Key Trail",    "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": None},
    {"id": 0x03, "key": "single_off", "label": "Spegni al Tocco", "label_en": "Touch Off",    "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": None},
    {"id": 0x0F, "key": "ripples",    "label": "Increspature",    "label_en": "Ripples",      "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": None},
    {"id": 0x0D, "key": "explode",    "label": "Esplosione",      "label_en": "Explode",      "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": None},
    {"id": 0x0E, "key": "launch",     "label": "Lancio",          "label_en": "Launch",       "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": None},
    {"id": 0x04, "key": "glittering", "label": "Scintillio",      "label_en": "Glittering",   "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": None},
    {"id": 0x05, "key": "falling",    "label": "Pioggia",         "label_en": "Rain",         "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": None},
    {"id": 0x09, "key": "outward",    "label": "Espansione",      "label_en": "Outward",      "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": None},
    {"id": 0x0A, "key": "scrolling",  "label": "Scorrimento",     "label_en": "Scrolling",    "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": "vertical"},
    {"id": 0x0C, "key": "rotating",   "label": "Rotazione",       "label_en": "Rotating",     "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": "horizontal"},
    {"id": 0x10, "key": "flowing",    "label": "Flusso",          "label_en": "Flowing",      "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": "horizontal"},
    {"id": 0x11, "key": "pulsating",  "label": "Pulsazione",      "label_en": "Pulsating",    "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": None},
    {"id": 0x12, "key": "tilt",       "label": "Diagonale",       "label_en": "Diagonal",     "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": "horizontal"},
    {"id": 0x13, "key": "shuttle",    "label": "Navetta",         "label_en": "Shuttle",      "color": True,  "rainbow": True,  "brightness": True,  "speed": True,  "axis": None},
]

# Physical 81-key layout of AJAZZ AK820 Pro (640x260 coordinate space + verified light_index)
AK820_KEYS: list[dict] = [
    # Row 0 (14 keys)
    {"name": "Esc",   "idx":   1, "x":  10, "y":  10, "w": 28, "h": 28, "row": 0, "cat": "func"},
    {"name": "F1",    "idx":   2, "x":  56, "y":  10, "w": 28, "h": 28, "row": 0, "cat": "func"},
    {"name": "F2",    "idx":   3, "x":  94, "y":  10, "w": 28, "h": 28, "row": 0, "cat": "func"},
    {"name": "F3",    "idx":   4, "x": 132, "y":  10, "w": 28, "h": 28, "row": 0, "cat": "func"},
    {"name": "F4",    "idx":   5, "x": 170, "y":  10, "w": 28, "h": 28, "row": 0, "cat": "func"},
    {"name": "F5",    "idx":   6, "x": 217, "y":  10, "w": 28, "h": 28, "row": 0, "cat": "func"},
    {"name": "F6",    "idx":   7, "x": 254, "y":  10, "w": 28, "h": 28, "row": 0, "cat": "func"},
    {"name": "F7",    "idx":   8, "x": 292, "y":  10, "w": 28, "h": 28, "row": 0, "cat": "func"},
    {"name": "F8",    "idx":   9, "x": 330, "y":  10, "w": 28, "h": 28, "row": 0, "cat": "func"},
    {"name": "F9",    "idx":  10, "x": 377, "y":  10, "w": 28, "h": 28, "row": 0, "cat": "func"},
    {"name": "F10",   "idx":  11, "x": 415, "y":  10, "w": 28, "h": 28, "row": 0, "cat": "func"},
    {"name": "F11",   "idx":  12, "x": 453, "y":  10, "w": 28, "h": 28, "row": 0, "cat": "func"},
    {"name": "F12",   "idx":  13, "x": 491, "y":  10, "w": 28, "h": 28, "row": 0, "cat": "func"},
    {"name": "Del",   "idx": 119, "x": 538, "y":  10, "w": 28, "h": 28, "row": 0, "cat": "nav"},

    # Row 1 (15 keys)
    {"name": "~`",    "idx":  19, "x":  10, "y":  57, "w": 28, "h": 28, "row": 1, "cat": "num"},
    {"name": "1",     "idx":  20, "x":  47, "y":  57, "w": 28, "h": 28, "row": 1, "cat": "num"},
    {"name": "2",     "idx":  21, "x":  85, "y":  57, "w": 28, "h": 28, "row": 1, "cat": "num"},
    {"name": "3",     "idx":  22, "x": 123, "y":  57, "w": 28, "h": 28, "row": 1, "cat": "num"},
    {"name": "4",     "idx":  23, "x": 161, "y":  57, "w": 28, "h": 28, "row": 1, "cat": "num"},
    {"name": "5",     "idx":  24, "x": 198, "y":  57, "w": 28, "h": 28, "row": 1, "cat": "num"},
    {"name": "6",     "idx":  25, "x": 236, "y":  57, "w": 28, "h": 28, "row": 1, "cat": "num"},
    {"name": "7",     "idx":  26, "x": 274, "y":  57, "w": 28, "h": 28, "row": 1, "cat": "num"},
    {"name": "8",     "idx":  27, "x": 312, "y":  57, "w": 28, "h": 28, "row": 1, "cat": "num"},
    {"name": "9",     "idx":  28, "x": 349, "y":  57, "w": 28, "h": 28, "row": 1, "cat": "num"},
    {"name": "0",     "idx":  29, "x": 387, "y":  57, "w": 28, "h": 28, "row": 1, "cat": "num"},
    {"name": "-_",    "idx":  30, "x": 425, "y":  57, "w": 28, "h": 28, "row": 1, "cat": "num"},
    {"name": "+=",    "idx":  31, "x": 462, "y":  57, "w": 28, "h": 28, "row": 1, "cat": "num"},
    {"name": "Bksp",  "idx": 103, "x": 500, "y":  57, "w": 66, "h": 28, "row": 1, "cat": "mod"},
    {"name": "Home",  "idx": 117, "x": 592, "y":  57, "w": 28, "h": 28, "row": 1, "cat": "nav"},

    # Row 2 (15 keys)
    {"name": "Tab",   "idx":  37, "x":  10, "y":  96, "w": 46, "h": 28, "row": 2, "cat": "mod"},
    {"name": "Q",     "idx":  38, "x":  66, "y":  96, "w": 28, "h": 28, "row": 2, "cat": "letter"},
    {"name": "W",     "idx":  39, "x": 104, "y":  96, "w": 28, "h": 28, "row": 2, "cat": "letter", "wasd": True},
    {"name": "E",     "idx":  40, "x": 142, "y":  96, "w": 28, "h": 28, "row": 2, "cat": "letter"},
    {"name": "R",     "idx":  41, "x": 180, "y":  96, "w": 28, "h": 28, "row": 2, "cat": "letter"},
    {"name": "T",     "idx":  42, "x": 217, "y":  96, "w": 28, "h": 28, "row": 2, "cat": "letter"},
    {"name": "Y",     "idx":  43, "x": 255, "y":  96, "w": 28, "h": 28, "row": 2, "cat": "letter"},
    {"name": "U",     "idx":  44, "x": 293, "y":  96, "w": 28, "h": 28, "row": 2, "cat": "letter"},
    {"name": "I",     "idx":  45, "x": 331, "y":  96, "w": 28, "h": 28, "row": 2, "cat": "letter"},
    {"name": "O",     "idx":  46, "x": 368, "y":  96, "w": 28, "h": 28, "row": 2, "cat": "letter"},
    {"name": "P",     "idx":  47, "x": 406, "y":  96, "w": 28, "h": 28, "row": 2, "cat": "letter"},
    {"name": "[{",    "idx":  48, "x": 444, "y":  96, "w": 28, "h": 28, "row": 2, "cat": "letter"},
    {"name": "]}",    "idx":  49, "x": 481, "y":  96, "w": 28, "h": 28, "row": 2, "cat": "letter"},
    {"name": "\\|",   "idx":  67, "x": 519, "y":  96, "w": 47, "h": 28, "row": 2, "cat": "mod"},
    {"name": "PgUp",  "idx": 118, "x": 592, "y":  96, "w": 28, "h": 28, "row": 2, "cat": "nav"},

    # Row 3 (14 keys)
    {"name": "Caps",  "idx":  55, "x":  10, "y": 133, "w": 55, "h": 28, "row": 3, "cat": "mod"},
    {"name": "A",     "idx":  56, "x":  75, "y": 133, "w": 28, "h": 28, "row": 3, "cat": "letter", "wasd": True},
    {"name": "S",     "idx":  57, "x": 113, "y": 133, "w": 28, "h": 28, "row": 3, "cat": "letter", "wasd": True},
    {"name": "D",     "idx":  58, "x": 151, "y": 133, "w": 28, "h": 28, "row": 3, "cat": "letter", "wasd": True},
    {"name": "F",     "idx":  59, "x": 189, "y": 133, "w": 28, "h": 28, "row": 3, "cat": "letter"},
    {"name": "G",     "idx":  60, "x": 227, "y": 133, "w": 28, "h": 28, "row": 3, "cat": "letter"},
    {"name": "H",     "idx":  61, "x": 265, "y": 133, "w": 28, "h": 28, "row": 3, "cat": "letter"},
    {"name": "J",     "idx":  62, "x": 302, "y": 133, "w": 28, "h": 28, "row": 3, "cat": "letter"},
    {"name": "K",     "idx":  63, "x": 340, "y": 133, "w": 28, "h": 28, "row": 3, "cat": "letter"},
    {"name": "L",     "idx":  64, "x": 377, "y": 133, "w": 28, "h": 28, "row": 3, "cat": "letter"},
    {"name": ";:",    "idx":  65, "x": 415, "y": 133, "w": 28, "h": 28, "row": 3, "cat": "letter"},
    {"name": "'\"",   "idx":  66, "x": 453, "y": 133, "w": 28, "h": 28, "row": 3, "cat": "letter"},
    {"name": "Enter", "idx":  85, "x": 491, "y": 133, "w": 75, "h": 28, "row": 3, "cat": "mod"},
    {"name": "PgDn",  "idx": 121, "x": 592, "y": 133, "w": 28, "h": 28, "row": 3, "cat": "nav"},

    # Row 4 (13 keys)
    {"name": "Shift", "idx":  73, "x":  10, "y": 171, "w": 75, "h": 28, "row": 4, "cat": "mod"},
    {"name": "Z",     "idx":  74, "x":  94, "y": 171, "w": 28, "h": 28, "row": 4, "cat": "letter"},
    {"name": "X",     "idx":  75, "x": 132, "y": 171, "w": 28, "h": 28, "row": 4, "cat": "letter"},
    {"name": "C",     "idx":  76, "x": 170, "y": 171, "w": 28, "h": 28, "row": 4, "cat": "letter"},
    {"name": "V",     "idx":  77, "x": 207, "y": 171, "w": 28, "h": 28, "row": 4, "cat": "letter"},
    {"name": "B",     "idx":  78, "x": 245, "y": 171, "w": 28, "h": 28, "row": 4, "cat": "letter"},
    {"name": "N",     "idx":  79, "x": 283, "y": 171, "w": 28, "h": 28, "row": 4, "cat": "letter"},
    {"name": "M",     "idx":  80, "x": 321, "y": 171, "w": 28, "h": 28, "row": 4, "cat": "letter"},
    {"name": ",<",    "idx":  81, "x": 358, "y": 171, "w": 28, "h": 28, "row": 4, "cat": "letter"},
    {"name": ".>",    "idx":  82, "x": 396, "y": 171, "w": 28, "h": 28, "row": 4, "cat": "letter"},
    {"name": "/?",    "idx":  83, "x": 434, "y": 171, "w": 28, "h": 28, "row": 4, "cat": "letter"},
    {"name": "Shift", "idx":  84, "x": 472, "y": 171, "w": 55, "h": 28, "row": 4, "cat": "mod"},
    {"name": "↑",     "idx": 101, "x": 546, "y": 180, "w": 28, "h": 28, "row": 4, "cat": "arrow"},

    # Row 5 (10 keys)
    {"name": "Ctrl",  "idx":  91, "x":  10, "y": 209, "w": 37, "h": 28, "row": 5, "cat": "mod"},
    {"name": "Win",   "idx":  92, "x":  57, "y": 209, "w": 37, "h": 28, "row": 5, "cat": "mod"},
    {"name": "Alt",   "idx":  93, "x": 104, "y": 209, "w": 37, "h": 28, "row": 5, "cat": "mod"},
    {"name": "Space", "idx":  94, "x": 151, "y": 209, "w": 225, "h": 28, "row": 5, "cat": "mod"},
    {"name": "Alt",   "idx":  95, "x": 387, "y": 209, "w": 28, "h": 28, "row": 5, "cat": "mod"},
    {"name": "Fn",    "idx":  96, "x": 425, "y": 209, "w": 28, "h": 28, "row": 5, "cat": "mod"},
    {"name": "Ctrl",  "idx":  98, "x": 463, "y": 209, "w": 28, "h": 28, "row": 5, "cat": "mod"},
    {"name": "←",     "idx":  99, "x": 509, "y": 218, "w": 28, "h": 28, "row": 5, "cat": "arrow"},
    {"name": "↓",     "idx": 100, "x": 546, "y": 218, "w": 28, "h": 28, "row": 5, "cat": "arrow"},
    {"name": "→",     "idx": 102, "x": 584, "y": 218, "w": 28, "h": 28, "row": 5, "cat": "arrow"},
]


def _clamp(val: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, int(val)))


def _rf_checksum(raw33: bytearray) -> int:
    return sum(raw33[1:32]) & 0xFF


def _usb_control(cmd: int, arg: int = 0, count: int = 0) -> bytes:
    p = bytearray(64)
    p[0] = 0x04
    p[1] = cmd & 0xFF
    p[2] = arg & 0xFF
    p[8] = count & 0xFF
    p[9] = (count >> 8) & 0xFF
    return bytes(p)


def _rf_frame(order: int, data: bytes, chunk_idx: int = 0, length_override: Optional[int] = None) -> bytes:
    raw = bytearray(33)
    raw[0] = 0x00
    raw[1] = order & 0xFF
    raw[2] = (length_override if length_override is not None else len(data)) & 0xFF
    raw[3] = chunk_idx & 0xFF
    raw[4 : 4 + len(data)] = data[:28]
    raw[32] = _rf_checksum(raw)
    return bytes(raw)


def _raise_wireless_wake_error(action: str) -> None:
    raise IOError(
        f"La tastiera non ha risposto ({action}). "
        "Se sei in 2.4 GHz, premi un tasto sulla tastiera per svegliarla dallo standby e riprova."
    )


# ---------------------------------------------------------------------------
# 1. Battery level (2.4 GHz only)
# ---------------------------------------------------------------------------

def query_battery(session: AjazzHidSession) -> Optional[int]:
    if session.mode != ConnectionMode.WIRELESS_24G:
        return None
    session.flush_input()
    frame = _rf_frame(0x20, b"\x00")
    resp = session.send_wireless32_reliable(frame, ack_timeout_ms=120, max_attempts=2)
    if not resp:
        return None
    # Windows ReadFile usually prepends Report ID 0x00 at resp[0]
    pct = resp[4] if (len(resp) >= 5 and resp[0] == 0x00) else (resp[3] if len(resp) >= 4 else 0)
    return pct if 1 <= pct <= 100 else None


# ---------------------------------------------------------------------------
# 2. Built-in RGB Lighting
# ---------------------------------------------------------------------------

def build_lighting_payload(
    mode: int,
    r: int,
    g: int,
    b: int,
    rainbow: bool,
    brightness: int,
    speed: int,
    direction: int,
) -> bytes:
    """
    Verified 64-byte lighting data layout (shared by USB and 2.4G rf_short):
      [0]  = mode (0x00..0x13, 0x80)
      [1..3] = R, G, B
      [8]  = rainbow (0/1)
      [9]  = brightness (0..5)
      [10] = speed (0..5)
      [11] = direction (0=right/down, 1=left/up)
      [14..15] = 0xAA, 0x55
    """
    p = bytearray(64)
    p[0] = mode & 0xFF
    if mode != 0x00:
        p[1] = _clamp(r, 0, 255)
        p[2] = _clamp(g, 0, 255)
        p[3] = _clamp(b, 0, 255)
        p[8] = 1 if rainbow else 0
        p[9] = _clamp(brightness, 0, 5)
        p[10] = 0 if mode in (0x01, 0x80) else _clamp(speed, 0, 5)
        p[11] = _clamp(direction, 0, 3)
    p[14] = 0xAA
    p[15] = 0x55
    return bytes(p)


def set_lighting(
    session: AjazzHidSession,
    mode: int,
    r: int,
    g: int,
    b: int,
    rainbow: bool,
    brightness: int,
    speed: int,
    direction: int,
) -> None:
    payload = build_lighting_payload(mode, r, g, b, rainbow, brightness, speed, direction)
    if session.mode == ConnectionMode.USB_WIRED:
        session.send_usb_feature(_usb_control(0x18, 0, 1), expect_ack=True)
        session.send_usb_feature(_usb_control(0x13, 0, 1), expect_ack=True)
        session.send_usb_feature(payload, expect_ack=False)
        session.send_usb_feature(_usb_control(0x02, 0, 0), expect_ack=True)
        session.send_usb_feature(_usb_control(0xF0, 0, 0), expect_ack=False)
    else:
        session.flush_input()
        frame = _rf_frame(0x05, payload[:16])
        if session.send_wireless32_reliable(frame, ack_timeout_ms=150, max_attempts=3) is None:
            _raise_wireless_wake_error("impostazione RGB")


# ---------------------------------------------------------------------------
# 3. Per-Key RGB (Custom Mode 0x80)
# ---------------------------------------------------------------------------

def build_per_key_buffer(key_colors: dict[int, tuple[int, int, int]]) -> bytes:
    buf = bytearray(PER_KEY_BUFFER_LEN)
    for light_idx, (r, g, b) in key_colors.items():
        if not (1 <= light_idx <= 142):
            continue
        r = _clamp(r, 0, 255)
        g = _clamp(g, 0, 255)
        b = _clamp(b, 0, 255)
        off = light_idx * 4
        buf[off] = 0x00 if (r == 0 and g == 0 and b == 0) else light_idx
        buf[off + 1] = r
        buf[off + 2] = g
        buf[off + 3] = b
    buf[574] = 0xAA
    buf[575] = 0x55
    return bytes(buf)


def set_per_key_lighting(
    session: AjazzHidSession,
    key_colors: dict[int, tuple[int, int, int]],
    brightness: int = 5,
    on_progress: Optional[Callable[[int], None]] = None,
) -> None:
    clamped_b = _clamp(brightness, 1, 5)
    buf576 = build_per_key_buffer(key_colors)

    with HighResTimer():
        if session.mode == ConnectionMode.USB_WIRED:
            mode_payload = build_lighting_payload(0x80, 0, 0, 0, False, clamped_b, 0, 0)
            # 1. Activate Custom 0x80 mode
            session.send_usb_feature(_usb_control(0x18, 0, 1), expect_ack=True)
            session.send_usb_feature(_usb_control(0x13, 0, 1), expect_ack=True)
            session.send_usb_feature(mode_payload, expect_ack=False)
            session.send_usb_feature(_usb_control(0x02, 0, 0), expect_ack=True)
            session.send_usb_feature(_usb_control(0xF0, 0, 0), expect_ack=False)
            if on_progress:
                on_progress(15)

            # 2. Upload 576-byte table (9 x 64 bytes)
            session.send_usb_feature(_usb_control(0x18, 0, 0), expect_ack=True)
            session.send_usb_feature(_usb_control(0x23, 0, 9), expect_ack=True)
            for i in range(9):
                session.send_usb_feature(buf576[i * 64 : (i + 1) * 64], expect_ack=False)
                if on_progress:
                    on_progress(15 + int((i + 1) * 75 / 9))
            session.send_usb_feature(_usb_control(0x02, 0, 0), expect_ack=True)
            session.send_usb_feature(_usb_control(0xF0, 0, 0), expect_ack=True)
            if on_progress:
                on_progress(100)
        else:
            session.flush_input()
            mode_payload = build_lighting_payload(0x80, 0, 0, 0, False, clamped_b, 0, 0)
            mode_frame = _rf_frame(0x05, mode_payload[:16])
            if session.send_wireless32_reliable(mode_frame, ack_timeout_ms=150, max_attempts=3) is None:
                _raise_wireless_wake_error("attivazione modalità tasto-per-tasto")
            if on_progress:
                on_progress(5)

            # 21 packets (20 x 28B + 1 x 16B) with order 0x14
            for block_idx in range(21):
                chunk = buf576[block_idx * 28 : block_idx * 28 + (16 if block_idx == 20 else 28)]
                pkt = _rf_frame(0x14, chunk, chunk_idx=block_idx)
                resp = session.send_wireless32_reliable(pkt, ack_timeout_ms=120, max_attempts=4)
                if resp is None:
                    raise IOError(
                        f"Pacchetto tasto-per-tasto {block_idx + 1}/21 non confermato in 2.4 GHz. "
                        "Alcune revisioni firmware supportano il Per-Key RGB solo via cavo USB-C."
                    )
                if on_progress:
                    on_progress(5 + int((block_idx + 1) * 95 / 21))


# ---------------------------------------------------------------------------
# 4. Clock Sync (TFT screen clock)
# ---------------------------------------------------------------------------

def sync_clock(session: AjazzHidSession, now: Optional[datetime] = None, slot_id: int = 1) -> None:
    dt = now or datetime.now()
    # Windows/Protocol DayOfWeek: Sunday=0 .. Saturday=6
    dow = (dt.weekday() + 1) % 7

    if session.mode == ConnectionMode.USB_WIRED:
        payload = bytearray(64)
        payload[0] = 0x00
        payload[1] = slot_id & 0xFF
        payload[2] = 0x5A
        payload[3] = (dt.year % 2000) & 0xFF
        payload[4] = dt.month
        payload[5] = dt.day
        payload[6] = dt.hour
        payload[7] = dt.minute
        payload[8] = dt.second
        payload[9] = 0x00
        payload[10] = dow
        payload[62] = 0xAA
        payload[63] = 0x55

        session.send_usb_feature(_usb_control(0x18, 0, 1), expect_ack=True)
        session.send_usb_feature(_usb_control(0x28, 0, 1), expect_ack=True)
        session.send_usb_feature(bytes(payload), expect_ack=True)
        session.send_usb_feature(_usb_control(0x02, 0, 0), expect_ack=True)
        time.sleep(0.1)
    else:
        data = bytearray(16)
        data[0] = 0x00
        data[1] = slot_id & 0xFF
        data[2] = 0x5A
        data[3] = (dt.year % 2000) & 0xFF
        data[4] = dt.month
        data[5] = dt.day
        data[6] = dt.hour
        data[7] = dt.minute
        data[8] = dt.second
        data[9] = 0x00
        data[10] = dow
        data[14] = 0xAA
        data[15] = 0x55
        frame = _rf_frame(0x0C, bytes(data))
        session.flush_input()
        if session.send_wireless32_reliable(frame, ack_timeout_ms=150, max_attempts=3) is None:
            _raise_wireless_wake_error("sincronizzazione orologio")


# ---------------------------------------------------------------------------
# 5. System Settings (Sleep, Debounce, Gaming Locks, Fn Toggle)
# ---------------------------------------------------------------------------

def set_system_settings(
    session: AjazzHidSession,
    disable_win: bool = False,
    disable_alt_f4: bool = False,
    disable_alt_tab: bool = False,
    fn_toggle: bool = False,
    sleep_time: int = 2,
    response_level: int = 2,
) -> None:
    """
    Verified v1.1 system packet layout:
      [1]=0x01, [2]=disable_win, [3]=disable_alt_f4, [4]=disable_alt_tab,
      [5]=fn_toggle, [6]=sleep_time(0..3), [8]=response_level(1..5), [62..63]=AA 55
    """
    p = bytearray(64)
    p[1] = 0x01
    p[2] = 1 if disable_win else 0
    p[3] = 1 if disable_alt_f4 else 0
    p[4] = 1 if disable_alt_tab else 0
    p[5] = 1 if fn_toggle else 0
    p[6] = _clamp(sleep_time, 0, 3)
    p[8] = _clamp(response_level, 1, 5)
    p[62] = 0xAA
    p[63] = 0x55

    if session.mode == ConnectionMode.USB_WIRED:
        session.send_usb_feature(_usb_control(0x18, 0, 0), expect_ack=True)
        session.send_usb_feature(_usb_control(0x17, 1, 1), expect_ack=True)
        session.send_usb_feature(bytes(p), expect_ack=False)
        session.send_usb_feature(_usb_control(0x02, 0, 0), expect_ack=True)
    else:
        short_data = bytearray(16)
        short_data[:14] = p[:14]
        short_data[14] = 0xAA
        short_data[15] = 0x55
        frame = _rf_frame(0x07, bytes(short_data))
        session.flush_input()
        if session.send_wireless32_reliable(frame, ack_timeout_ms=150, max_attempts=3) is None:
            _raise_wireless_wake_error("salvataggio impostazioni di sistema")


# ---------------------------------------------------------------------------
# 6. TFT 128x128 Screen Buffer & Upload (USB Wired + 2.4 GHz Dongle)
# ---------------------------------------------------------------------------

def build_screen_buffer(frames_rgb565: list[tuple[bytes, int]]) -> bytes:
    """
    frames_rgb565: list of (32768-byte RGB565 LE frame, delay_ms).
    Returns: 256-byte 0xFF-padded header + concatenated frames.
    """
    if not frames_rgb565:
        raise ValueError("Almeno un fotogramma è richiesto per lo schermino.")

    count = min(len(frames_rgb565), SCREEN_MAX_FRAMES)
    out = bytearray(SCREEN_HEADER_LEN + count * SCREEN_FRAME_BYTES)
    out[:SCREEN_HEADER_LEN] = b"\xFF" * SCREEN_HEADER_LEN
    out[0] = count

    for i in range(count):
        frame_bytes, delay_ms = frames_rgb565[i]
        if len(frame_bytes) != SCREEN_FRAME_BYTES:
            raise ValueError(f"Fotogramma {i} ha dimensione errata ({len(frame_bytes)} byte).")
        out[1 + i] = _clamp(round(delay_ms / 2), 1, 255)
        start = SCREEN_HEADER_LEN + i * SCREEN_FRAME_BYTES
        out[start : start + SCREEN_FRAME_BYTES] = frame_bytes

    return bytes(out)


def upload_screen(
    session: AjazzHidSession,
    screen_buffer: bytes,
    slot_id: int = 1,
    on_progress: Optional[Callable[[int, str], None]] = None,
) -> None:
    """
    Uploads an encoded screen buffer to the AK820 Pro TFT screen.
    - USB Wired: 4096-byte bulk blocks on UsagePage 0xFF68 (~1-3 seconds!)
    - 2.4 GHz: 28-byte packetized transfer (0x7F header + 0x80.. data packets)
    """
    with HighResTimer():
        if session.mode == ConnectionMode.USB_WIRED:
            if not session.has_usb_bulk:
                raise IOError(
                    "Interfaccia dati schermo USB (4097 byte) non trovata. "
                    "Verifica che la tastiera sia in modalità USB cablata."
                )

            chunk_count = (len(screen_buffer) + 4095) // 4096
            padded = screen_buffer + (b"\xFF" * (chunk_count * 4096 - len(screen_buffer)))

            if on_progress:
                on_progress(1, f"Avvio trasferimento USB ({chunk_count} blocchi)...")

            session.send_usb_feature(_usb_control(0x18, 0, 0), expect_ack=True)
            session.send_usb_feature(_usb_control(0x72, slot_id & 0xFF, chunk_count), expect_ack=True)
            session.flush_bulk_input()

            for c in range(chunk_count):
                chunk = padded[c * 4096 : (c + 1) * 4096]
                session.send_usb_bulk_chunk(chunk)
                if on_progress:
                    pct = int((c + 1) * 96 / chunk_count)
                    on_progress(pct, f"Invio blocco {c + 1}/{chunk_count}...")

            time.sleep(0.08)
            # COMMIT only (do NOT send SAVE 0xF0 on screen upload)
            session.send_usb_feature(_usb_control(0x02, 0, 0), expect_ack=True, max_ack_attempts=30)
            time.sleep(0.1)
            if on_progress:
                on_progress(100, "Schermino aggiornato!")
        else:
            packet_count = (len(screen_buffer) + 27) // 28
            padded = screen_buffer + (b"\xFF" * (packet_count * 28 - len(screen_buffer)))

            header = bytearray(33)
            header[0] = 0x00
            header[1] = 0x7F
            header[2] = 0x03
            header[3] = 0x00
            header[4] = slot_id & 0xFF
            header[5] = packet_count & 0xFF
            header[6] = (packet_count >> 8) & 0xFF
            header[7] = (packet_count >> 16) & 0xFF
            header[32] = _rf_checksum(header)

            if on_progress:
                on_progress(1, f"Connessione 2.4 GHz ({packet_count} pacchetti)...")

            session.flush_input()
            if session.send_wireless32_reliable(bytes(header), ack_timeout_ms=250, max_attempts=3) is None:
                raise IOError(
                    "La tastiera non ha accettato l'avvio caricamento schermo via 2.4 GHz. "
                    "Premi un tasto per svegliarla oppure collega il cavo USB-C (consigliato e 10× più veloce per GIF e immagini)."
                )

            ack_mode = True
            for p in range(packet_count):
                pkt = bytearray(33)
                pkt[0] = 0x00
                pkt[1] = 0x80 | ((p >> 16) & 0x7F)
                pkt[2] = p & 0xFF
                pkt[3] = (p >> 8) & 0xFF
                pkt[4:32] = padded[p * 28 : (p + 1) * 28]
                pkt[32] = _rf_checksum(pkt)

                if ack_mode:
                    resp = session.send_wireless32_reliable(
                        bytes(pkt),
                        ack_timeout_ms=150 if p == 0 else 70,
                        max_attempts=2 if p == 0 else 4,
                    )
                    if resp is None:
                        if p == 0:
                            ack_mode = False
                        else:
                            raise IOError(
                                f"Pacchetto {p + 1}/{packet_count} perso in 2.4 GHz. "
                                "Avvicina il ricevitore oppure collega il cavo USB-C."
                            )
                else:
                    session.send_wireless32(bytes(pkt), post_delay_ms=4, verify_ack=False)

                if on_progress and (p % 25 == 0 or p == packet_count - 1):
                    pct = max(2, int((p + 1) * 100 / packet_count))
                    on_progress(pct, f"Trasferimento 2.4 GHz: {p + 1}/{packet_count} pacchetti...")
