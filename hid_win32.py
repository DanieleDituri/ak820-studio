"""
Windows native Win32 HID backend for AJAZZ AK820 Pro.
Uses pure ctypes (hid.dll, setupapi.dll, kernel32.dll, winmm.dll) — zero dependencies.
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import time
from typing import Optional

from hid_common import (
    AJAZZ_VID,
    BLUETOOTH_PID,
    ConnectionMode,
    HidDeviceInfo,
    USB_WIRED_PIDS,
    WIRELESS_24G_PID,
)

setupapi = ctypes.windll.setupapi
hid = ctypes.windll.hid
kernel32 = ctypes.windll.kernel32
winmm = ctypes.windll.winmm

DIGCF_PRESENT = 0x00000002
DIGCF_DEVICEINTERFACE = 0x00000010
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002
OPEN_EXISTING = 3
FILE_FLAG_OVERLAPPED = 0x40000000
IOCTL_HID_GET_FEATURE = 0x000B0192
ERROR_IO_PENDING = 997
WAIT_OBJECT_0 = 0


class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


class SP_DEVICE_INTERFACE_DATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("InterfaceClassGuid", GUID),
        ("Flags", wintypes.DWORD),
        ("Reserved", ctypes.c_void_p),
    ]


class HIDD_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("Size", wintypes.ULONG),
        ("VendorID", wintypes.USHORT),
        ("ProductID", wintypes.USHORT),
        ("VersionNumber", wintypes.USHORT),
    ]


class HIDP_CAPS(ctypes.Structure):
    _fields_ = [
        ("Usage", wintypes.USHORT),
        ("UsagePage", wintypes.USHORT),
        ("InputReportByteLength", wintypes.USHORT),
        ("OutputReportByteLength", wintypes.USHORT),
        ("FeatureReportByteLength", wintypes.USHORT),
        ("Reserved", wintypes.USHORT * 17),
        ("NumberLinkCollectionNodes", wintypes.USHORT),
        ("NumberInputButtonCaps", wintypes.USHORT),
        ("NumberInputValueCaps", wintypes.USHORT),
        ("NumberInputDataIndices", wintypes.USHORT),
        ("NumberOutputButtonCaps", wintypes.USHORT),
        ("NumberOutputValueCaps", wintypes.USHORT),
        ("NumberOutputDataIndices", wintypes.USHORT),
        ("NumberFeatureButtonCaps", wintypes.USHORT),
        ("NumberFeatureValueCaps", wintypes.USHORT),
        ("NumberFeatureDataIndices", wintypes.USHORT),
    ]


class OVERLAPPED(ctypes.Structure):
    _fields_ = [
        ("Internal", ctypes.c_void_p),
        ("InternalHigh", ctypes.c_void_p),
        ("Offset", wintypes.DWORD),
        ("OffsetHigh", wintypes.DWORD),
        ("hEvent", wintypes.HANDLE),
    ]


setupapi.SetupDiGetClassDevsW.restype = ctypes.c_void_p
setupapi.SetupDiGetClassDevsW.argtypes = [
    ctypes.POINTER(GUID),
    wintypes.LPCWSTR,
    wintypes.HWND,
    wintypes.DWORD,
]
setupapi.SetupDiDestroyDeviceInfoList.argtypes = [ctypes.c_void_p]
setupapi.SetupDiDestroyDeviceInfoList.restype = wintypes.BOOL
setupapi.SetupDiEnumDeviceInterfaces.argtypes = [
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.POINTER(GUID),
    wintypes.DWORD,
    ctypes.POINTER(SP_DEVICE_INTERFACE_DATA),
]
setupapi.SetupDiEnumDeviceInterfaces.restype = wintypes.BOOL
setupapi.SetupDiGetDeviceInterfaceDetailW.argtypes = [
    ctypes.c_void_p,
    ctypes.POINTER(SP_DEVICE_INTERFACE_DATA),
    ctypes.c_void_p,
    wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD),
    ctypes.c_void_p,
]
setupapi.SetupDiGetDeviceInterfaceDetailW.restype = wintypes.BOOL

kernel32.CreateFileW.restype = ctypes.c_void_p
kernel32.CreateFileW.argtypes = [
    wintypes.LPCWSTR,
    wintypes.DWORD,
    wintypes.DWORD,
    ctypes.c_void_p,
    wintypes.DWORD,
    wintypes.DWORD,
    ctypes.c_void_p,
]
kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
kernel32.CloseHandle.restype = wintypes.BOOL
kernel32.CreateEventW.restype = ctypes.c_void_p
kernel32.CreateEventW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR]
kernel32.WaitForSingleObject.argtypes = [ctypes.c_void_p, wintypes.DWORD]
kernel32.WaitForSingleObject.restype = wintypes.DWORD
kernel32.GetOverlappedResult.argtypes = [
    ctypes.c_void_p,
    ctypes.POINTER(OVERLAPPED),
    ctypes.POINTER(wintypes.DWORD),
    wintypes.BOOL,
]
kernel32.GetOverlappedResult.restype = wintypes.BOOL
kernel32.CancelIoEx.argtypes = [ctypes.c_void_p, ctypes.POINTER(OVERLAPPED)]
kernel32.CancelIoEx.restype = wintypes.BOOL
kernel32.WriteFile.argtypes = [
    ctypes.c_void_p,
    ctypes.c_void_p,
    wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD),
    ctypes.POINTER(OVERLAPPED),
]
kernel32.WriteFile.restype = wintypes.BOOL
kernel32.ReadFile.argtypes = [
    ctypes.c_void_p,
    ctypes.c_void_p,
    wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD),
    ctypes.POINTER(OVERLAPPED),
]
kernel32.ReadFile.restype = wintypes.BOOL
kernel32.DeviceIoControl.argtypes = [
    ctypes.c_void_p,
    wintypes.DWORD,
    ctypes.c_void_p,
    wintypes.DWORD,
    ctypes.c_void_p,
    wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD),
    ctypes.c_void_p,
]
kernel32.DeviceIoControl.restype = wintypes.BOOL
kernel32.GetLastError.restype = wintypes.DWORD

hid.HidD_GetHidGuid.argtypes = [ctypes.POINTER(GUID)]
hid.HidD_GetAttributes.argtypes = [ctypes.c_void_p, ctypes.POINTER(HIDD_ATTRIBUTES)]
hid.HidD_GetAttributes.restype = wintypes.BOOL
hid.HidD_GetPreparsedData.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
hid.HidD_GetPreparsedData.restype = wintypes.BOOL
hid.HidD_FreePreparsedData.argtypes = [ctypes.c_void_p]
hid.HidD_FreePreparsedData.restype = wintypes.BOOL
hid.HidP_GetCaps.argtypes = [ctypes.c_void_p, ctypes.POINTER(HIDP_CAPS)]
hid.HidP_GetCaps.restype = ctypes.c_long
hid.HidD_SetFeature.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.ULONG]
hid.HidD_SetFeature.restype = wintypes.BOOL
hid.HidD_GetFeature.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.ULONG]
hid.HidD_GetFeature.restype = wintypes.BOOL
hid.HidD_GetProductString.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.ULONG]
hid.HidD_GetProductString.restype = wintypes.BOOL
hid.HidD_FlushQueue.argtypes = [ctypes.c_void_p]
hid.HidD_FlushQueue.restype = wintypes.BOOL

winmm.timeBeginPeriod.argtypes = [wintypes.UINT]
winmm.timeEndPeriod.argtypes = [wintypes.UINT]


class HighResTimer:
    def __enter__(self):
        winmm.timeBeginPeriod(1)
        return self

    def __exit__(self, *args):
        winmm.timeEndPeriod(1)


def _detail_cb_size() -> int:
    return 8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 6


def _open_metadata_handle(path: str) -> Optional[int]:
    h = kernel32.CreateFileW(
        path, GENERIC_READ | GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, 0, None
    )
    if h != INVALID_HANDLE_VALUE:
        return h
    h = kernel32.CreateFileW(path, 0, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, 0, None)
    return None if h == INVALID_HANDLE_VALUE else h


def _open_rw_handle(path: str, overlapped: bool = False) -> int:
    flags = FILE_FLAG_OVERLAPPED if overlapped else 0
    h = kernel32.CreateFileW(
        path, GENERIC_READ | GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, flags, None
    )
    if h == INVALID_HANDLE_VALUE:
        err = kernel32.GetLastError()
        raise OSError(f"Impossibile aprire il dispositivo HID (errore Win32 {err}).")
    return h


def enumerate_ajazz_devices() -> tuple[list[HidDeviceInfo], bool]:
    devices: list[HidDeviceInfo] = []
    bluetooth_seen = False

    hid_guid = GUID()
    hid.HidD_GetHidGuid(ctypes.byref(hid_guid))
    dev_info = setupapi.SetupDiGetClassDevsW(
        ctypes.byref(hid_guid), None, None, DIGCF_PRESENT | DIGCF_DEVICEINTERFACE
    )
    if not dev_info or dev_info == INVALID_HANDLE_VALUE:
        return devices, False

    try:
        idx = 0
        while True:
            iface = SP_DEVICE_INTERFACE_DATA()
            iface.cbSize = ctypes.sizeof(SP_DEVICE_INTERFACE_DATA)
            if not setupapi.SetupDiEnumDeviceInterfaces(
                dev_info, None, ctypes.byref(hid_guid), idx, ctypes.byref(iface)
            ):
                break
            idx += 1

            req_size = wintypes.DWORD(0)
            setupapi.SetupDiGetDeviceInterfaceDetailW(
                dev_info, ctypes.byref(iface), None, 0, ctypes.byref(req_size), None
            )
            if req_size.value == 0:
                continue

            buf = ctypes.create_string_buffer(req_size.value)
            ctypes.cast(buf, ctypes.POINTER(wintypes.DWORD))[0] = _detail_cb_size()
            if not setupapi.SetupDiGetDeviceInterfaceDetailW(
                dev_info, ctypes.byref(iface), buf, req_size.value, None, None
            ):
                continue

            path = ctypes.wstring_at(ctypes.addressof(buf) + 4)
            if "vid_0c45" not in path.lower():
                continue

            h = _open_metadata_handle(path)
            if h is None:
                continue
            try:
                attrs = HIDD_ATTRIBUTES()
                attrs.Size = ctypes.sizeof(HIDD_ATTRIBUTES)
                if not hid.HidD_GetAttributes(h, ctypes.byref(attrs)):
                    continue
                if attrs.VendorID != AJAZZ_VID:
                    continue

                if attrs.ProductID == BLUETOOTH_PID:
                    bluetooth_seen = True
                    continue
                elif attrs.ProductID in USB_WIRED_PIDS:
                    mode = ConnectionMode.USB_WIRED
                elif attrs.ProductID == WIRELESS_24G_PID:
                    mode = ConnectionMode.WIRELESS_24G
                else:
                    continue

                ppd = ctypes.c_void_p()
                if not hid.HidD_GetPreparsedData(h, ctypes.byref(ppd)):
                    continue
                try:
                    caps = HIDP_CAPS()
                    if hid.HidP_GetCaps(ppd, ctypes.byref(caps)) < 0:
                        continue
                finally:
                    hid.HidD_FreePreparsedData(ppd)

                prod_buf = ctypes.create_unicode_buffer(256)
                product = ""
                if hid.HidD_GetProductString(h, prod_buf, 512):
                    product = prod_buf.value.strip()

                iface_num = -1
                low = path.lower()
                if "&mi_" in low:
                    try:
                        iface_num = int(low.split("&mi_", 1)[1][:2], 16)
                    except ValueError:
                        pass

                devices.append(
                    HidDeviceInfo(
                        path=path,
                        vid=attrs.VendorID,
                        pid=attrs.ProductID,
                        version=attrs.VersionNumber,
                        usage_page=caps.UsagePage,
                        usage=caps.Usage,
                        input_len=caps.InputReportByteLength,
                        output_len=caps.OutputReportByteLength,
                        feature_len=caps.FeatureReportByteLength,
                        mode=mode,
                        product=product,
                        interface_number=iface_num,
                    )
                )
            finally:
                kernel32.CloseHandle(h)
    finally:
        setupapi.SetupDiDestroyDeviceInfoList(dev_info)

    return devices, bluetooth_seen


def _io_overlapped(handle: int, buf: ctypes.Array, is_write: bool, timeout_ms: int) -> tuple[bool, int]:
    evt = kernel32.CreateEventW(None, True, False, None)
    if not evt:
        raise OSError("Impossibile creare evento overlapped Win32.")
    ov = OVERLAPPED()
    ov.hEvent = evt
    transferred = wintypes.DWORD(0)
    try:
        if is_write:
            ok = kernel32.WriteFile(handle, buf, len(buf), ctypes.byref(transferred), ctypes.byref(ov))
        else:
            ok = kernel32.ReadFile(handle, buf, len(buf), ctypes.byref(transferred), ctypes.byref(ov))

        if ok:
            return True, int(transferred.value)

        err = kernel32.GetLastError()
        if err != ERROR_IO_PENDING:
            raise OSError(f"Errore HID {'WriteFile' if is_write else 'ReadFile'} (Win32 {err}).")

        wait = kernel32.WaitForSingleObject(evt, timeout_ms)
        if wait != WAIT_OBJECT_0:
            kernel32.CancelIoEx(handle, ctypes.byref(ov))
            kernel32.GetOverlappedResult(handle, ctypes.byref(ov), ctypes.byref(transferred), True)
            return False, 0

        if not kernel32.GetOverlappedResult(handle, ctypes.byref(ov), ctypes.byref(transferred), False):
            ov_err = kernel32.GetLastError()
            raise OSError(f"GetOverlappedResult fallito (Win32 {ov_err}).")

        return True, int(transferred.value)
    finally:
        kernel32.CloseHandle(evt)


class Win32HidSession:
    USB_CMD_DELAY_SEC = 0.035

    def __init__(
        self,
        mode: ConnectionMode,
        control_info: HidDeviceInfo,
        control_handle: int,
        bulk_info: Optional[HidDeviceInfo] = None,
        bulk_handle: Optional[int] = None,
    ):
        self.mode = mode
        self.control_info = control_info
        self._control_handle = control_handle
        self.bulk_info = bulk_info
        self._bulk_handle = bulk_handle
        self._closed = False

    @property
    def has_usb_bulk(self) -> bool:
        return self._bulk_handle is not None and not self._closed

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._bulk_handle is not None:
            kernel32.CloseHandle(self._bulk_handle)
            self._bulk_handle = None
        if self._control_handle is not None:
            kernel32.CloseHandle(self._control_handle)
            self._control_handle = None

    def __enter__(self) -> "Win32HidSession":
        return self

    def __exit__(self, *args) -> None:
        self.close()

    def flush_input(self) -> None:
        if self._control_handle:
            hid.HidD_FlushQueue(self._control_handle)

    def flush_bulk_input(self) -> None:
        if self._bulk_handle:
            hid.HidD_FlushQueue(self._bulk_handle)

    def _try_get_feature(self, buf: ctypes.Array) -> bool:
        if hid.HidD_GetFeature(self._control_handle, buf, len(buf)):
            return True
        returned = wintypes.DWORD(0)
        return bool(
            kernel32.DeviceIoControl(
                self._control_handle, IOCTL_HID_GET_FEATURE, None, 0, buf, len(buf), ctypes.byref(returned), None
            )
        )

    def send_usb_feature(
        self,
        payload64: bytes,
        expect_ack: bool = True,
        max_ack_attempts: int = 10,
        pre_delay_sec: float = 0.035,
    ) -> Optional[bytes]:
        if len(payload64) != 64:
            raise ValueError("Il payload USB feature deve essere di 64 byte.")
        if pre_delay_sec > 0:
            time.sleep(pre_delay_sec)

        raw = (ctypes.c_ubyte * 65)(0, *payload64)
        if not hid.HidD_SetFeature(self._control_handle, raw, 65):
            err = kernel32.GetLastError()
            raise OSError(f"HidD_SetFeature fallito (Win32 {err}).")

        time.sleep(self.USB_CMD_DELAY_SEC)
        if not expect_ack:
            return None

        for _ in range(max_ack_attempts):
            ack = (ctypes.c_ubyte * 65)()
            ack[0] = 0
            if self._try_get_feature(ack):
                if ack[4] == 0x01 or payload64[1] == 0x02:
                    return bytes(ack)
            time.sleep(self.USB_CMD_DELAY_SEC)

        raise IOError(
            f"La tastiera USB non ha confermato il comando 0x{payload64[0]:02X} 0x{payload64[1]:02X}."
        )

    def send_usb_bulk_chunk(self, chunk4096: bytes) -> None:
        if not self._bulk_handle:
            raise RuntimeError("Interfaccia USB bulk 4097-byte per lo schermo non disponibile.")
        if len(chunk4096) != 4096:
            raise ValueError("Il blocco bulk deve essere di 4096 byte.")

        raw = (ctypes.c_ubyte * 4097)(0, *chunk4096)
        ok, transferred = _io_overlapped(self._bulk_handle, raw, is_write=True, timeout_ms=1500)
        if not ok or transferred != 4097:
            raise IOError("Scrittura blocco schermo USB scaduta o incompleta.")

        ack_len = self.bulk_info.input_len if (self.bulk_info and self.bulk_info.input_len > 0) else 65
        ack_buf = (ctypes.c_ubyte * ack_len)()
        ok_read, _ = _io_overlapped(self._bulk_handle, ack_buf, is_write=False, timeout_ms=1000)
        if not ok_read:
            time.sleep(0.05)

    @staticmethod
    def _is_ack_match(resp: bytes, report33: bytes) -> bool:
        if len(resp) < 4:
            return False
        direct = resp[0] == report33[1] and resp[1] == report33[2] and resp[2] == report33[3]
        with_rid = (
            resp[0] == 0x00
            and resp[1] == report33[1]
            and resp[2] == report33[2]
            and resp[3] == report33[3]
        )
        return direct or with_rid

    def send_wireless32(
        self,
        report33: bytes,
        post_delay_ms: int = 5,
        verify_ack: bool = True,
        ack_timeout_ms: int = 80,
    ) -> Optional[bytes]:
        if len(report33) != 33:
            raise ValueError("Il pacchetto 2.4G deve essere di 33 byte.")

        raw = (ctypes.c_ubyte * 33)(*report33)
        ok, written = _io_overlapped(self._control_handle, raw, is_write=True, timeout_ms=500)
        if not ok or written != 33:
            raise IOError("Invio pacchetto 2.4 GHz fallito o scaduto.")

        if post_delay_ms > 0:
            time.sleep(post_delay_ms / 1000.0)
        if not verify_ack:
            return b""

        deadline = time.monotonic() + (ack_timeout_ms / 1000.0)
        while time.monotonic() < deadline:
            remaining_ms = max(1, int((deadline - time.monotonic()) * 1000))
            in_buf = (ctypes.c_ubyte * 33)()
            ok_r, n = _io_overlapped(self._control_handle, in_buf, is_write=False, timeout_ms=remaining_ms)
            if ok_r and n >= 4:
                data = bytes(in_buf[:n])
                if self._is_ack_match(data, report33):
                    return data
        return None

    def send_wireless32_reliable(
        self,
        report33: bytes,
        ack_timeout_ms: int = 120,
        max_attempts: int = 4,
    ) -> Optional[bytes]:
        for _ in range(max_attempts):
            resp = self.send_wireless32(
                report33, post_delay_ms=2, verify_ack=True, ack_timeout_ms=ack_timeout_ms
            )
            if resp is not None:
                return resp
        return None


def open_ajazz_session(preferred_mode: Optional[ConnectionMode] = None) -> Win32HidSession:
    devices, bt_seen = enumerate_ajazz_devices()
    if not devices:
        if bt_seen:
            raise ConnectionError(
                "Tastiera rilevata solo in Bluetooth: il protocollo di configurazione richiede il cavo USB o il dongle 2.4 GHz."
            )
        raise ConnectionError(
            "AJAZZ AK820 Pro non trovata. Collega la tastiera via cavo USB-C o tramite dongle 2.4 GHz."
        )

    if preferred_mode != ConnectionMode.WIRELESS_24G:
        usb_ctrls = [d for d in devices if d.is_usb_control]
        usb_ctrls.sort(key=lambda d: (0 if d.usage_page == 0xFF13 else 1))
        if usb_ctrls:
            ctrl = usb_ctrls[0]
            ctrl_handle = _open_rw_handle(ctrl.path, overlapped=False)
            bulk_info = next((d for d in devices if d.is_usb_screen_bulk), None)
            bulk_handle = None
            if bulk_info is not None:
                try:
                    bulk_handle = _open_rw_handle(bulk_info.path, overlapped=True)
                except OSError:
                    bulk_handle = None
            return Win32HidSession(ConnectionMode.USB_WIRED, ctrl, ctrl_handle, bulk_info, bulk_handle)

    if preferred_mode != ConnectionMode.USB_WIRED:
        wireless_devs = [d for d in devices if d.is_wireless_vendor]
        wireless_devs.sort(key=lambda d: (0 if d.interface_number == 3 or "mi_03" in d.path.lower() else 1))
        if wireless_devs:
            wdev = wireless_devs[0]
            whandle = _open_rw_handle(wdev.path, overlapped=True)
            return Win32HidSession(ConnectionMode.WIRELESS_24G, wdev, whandle)

    raise ConnectionError(
        "Dispositivo AJAZZ rilevato ma nessuna interfaccia di controllo utilizzabile trovata."
    )
