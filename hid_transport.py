"""
Cross-platform HID transport router for AJAZZ AK820 Pro:
- Windows: native Win32 ctypes (hid.dll / setupapi.dll / kernel32.dll) — zero dependencies
- Linux:   native /dev/hidraw* + ioctl — zero dependencies
- macOS:   hidapi (`pip install hidapi`)
"""

from __future__ import annotations

import sys
from typing import Any

from hid_common import (
    AJAZZ_VID,
    BLUETOOTH_PID,
    ConnectionMode,
    HidDeviceInfo,
    USB_WIRED_PIDS,
    WIRELESS_24G_PID,
)

if sys.platform == "win32":
    from hid_win32 import (
        HighResTimer,
        Win32HidSession as AjazzHidSession,
        enumerate_ajazz_devices,
        open_ajazz_session,
    )
elif sys.platform.startswith("linux"):
    from hid_linux import (
        HighResTimer,
        LinuxHidSession as AjazzHidSession,
        enumerate_ajazz_devices,
        open_ajazz_session,
    )
elif sys.platform == "darwin":
    from hid_hidapi import (
        HighResTimer,
        HidapiSession as AjazzHidSession,
        enumerate_ajazz_devices,
        open_ajazz_session,
    )
else:
    from hid_hidapi import (
        HighResTimer,
        HidapiSession as AjazzHidSession,
        enumerate_ajazz_devices,
        open_ajazz_session,
    )

__all__ = [
    "AJAZZ_VID",
    "USB_WIRED_PIDS",
    "WIRELESS_24G_PID",
    "BLUETOOTH_PID",
    "ConnectionMode",
    "HidDeviceInfo",
    "HighResTimer",
    "AjazzHidSession",
    "enumerate_ajazz_devices",
    "open_ajazz_session",
]
