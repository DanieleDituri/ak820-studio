"""
Linux native /dev/hidraw* backend for AJAZZ AK820 Pro (USB Wired + 2.4 GHz Dongle).
Uses only Python stdlib (fcntl, select, os, pathlib) — zero external C dependencies!
"""

from __future__ import annotations

import errno
import fcntl
import os
from pathlib import Path
import select
import time
from typing import Optional

from hid_common import (
    AJAZZ_VID,
    BLUETOOTH_PID,
    ConnectionMode,
    HidDeviceInfo,
    USB_WIRED_PIDS,
    WIRELESS_24G_PID,
    parse_hid_report_descriptor,
)


def _ioc(direction: int, ioc_type: int, nr: int, size: int) -> int:
    return (direction << 30) | (size << 16) | (ioc_type << 8) | nr


def _hidiocsfeature(length: int) -> int:
    return _ioc(3, ord("H"), 0x06, length)


def _hidiocgfeature(length: int) -> int:
    return _ioc(3, ord("H"), 0x07, length)


class HighResTimer:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass


def _read_usb_interface_number(sys_dev: Path) -> int:
    cur = sys_dev.resolve()
    for _ in range(5):
        iface_file = cur / "bInterfaceNumber"
        if iface_file.is_file():
            try:
                return int(iface_file.read_text(encoding="utf-8").strip(), 16)
            except ValueError:
                return -1
        if cur.parent == cur:
            break
        cur = cur.parent
    return -1


def enumerate_ajazz_devices() -> tuple[list[HidDeviceInfo], bool]:
    devices: list[HidDeviceInfo] = []
    bluetooth_seen = False

    sys_root = Path("/sys/class/hidraw")
    if not sys_root.is_dir():
        return devices, False

    for entry in sorted(sys_root.iterdir()):
        dev_dir = entry / "device"
        uevent = dev_dir / "uevent"
        if not uevent.is_file():
            continue

        vid = 0
        pid = 0
        product = ""
        try:
            for line in uevent.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.startswith("HID_ID="):
                    # Format: BUS:VID:PID (hex), e.g. 0003:00000C45:0000FDFD
                    parts = line.split("=", 1)[1].split(":")
                    if len(parts) == 3:
                        vid = int(parts[1], 16)
                        pid = int(parts[2], 16)
                elif line.startswith("HID_NAME="):
                    product = line.split("=", 1)[1].strip()
        except Exception:
            continue

        if vid != AJAZZ_VID:
            continue
        if pid == BLUETOOTH_PID:
            bluetooth_seen = True
            continue
        elif pid in USB_WIRED_PIDS:
            mode = ConnectionMode.USB_WIRED
        elif pid == WIRELESS_24G_PID:
            mode = ConnectionMode.WIRELESS_24G
        else:
            continue

        usage_page = 0
        usage = 0
        input_len = 0
        output_len = 0
        feature_len = 0
        rdesc = dev_dir / "report_descriptor"
        if rdesc.is_file():
            try:
                parsed = parse_hid_report_descriptor(rdesc.read_bytes())
                usage_page = parsed["usage_page"]
                usage = parsed["usage"]
                input_len = parsed["input_len"]
                output_len = parsed["output_len"]
                feature_len = parsed["feature_len"]
            except Exception:
                pass

        iface_num = _read_usb_interface_number(dev_dir)
        dev_path = f"/dev/{entry.name}"

        devices.append(
            HidDeviceInfo(
                path=dev_path,
                vid=vid,
                pid=pid,
                version=0,
                usage_page=usage_page,
                usage=usage,
                input_len=input_len,
                output_len=output_len,
                feature_len=feature_len,
                mode=mode,
                product=product,
                interface_number=iface_num,
            )
        )

    return devices, bluetooth_seen


def _open_hidraw(path: str) -> int:
    try:
        return os.open(path, os.O_RDWR | os.O_NONBLOCK)
    except PermissionError as exc:
        raise PermissionError(
            f"Permesso negato su {path}. Su Linux installa la regola udev eseguendo: "
            "sudo ./linux/install-linux.sh (poi scollega e ricollega la tastiera)."
        ) from exc


class LinuxHidSession:
    USB_CMD_DELAY_SEC = 0.035

    def __init__(
        self,
        mode: ConnectionMode,
        control_info: HidDeviceInfo,
        control_fd: int,
        bulk_info: Optional[HidDeviceInfo] = None,
        bulk_fd: Optional[int] = None,
    ):
        self.mode = mode
        self.control_info = control_info
        self._control_fd = control_fd
        self.bulk_info = bulk_info
        self._bulk_fd = bulk_fd
        self._closed = False

    @property
    def has_usb_bulk(self) -> bool:
        return self._bulk_fd is not None and not self._closed

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._bulk_fd is not None:
            try:
                os.close(self._bulk_fd)
            except OSError:
                pass
            self._bulk_fd = None
        if self._control_fd is not None:
            try:
                os.close(self._control_fd)
            except OSError:
                pass
            self._control_fd = None

    def __enter__(self) -> "LinuxHidSession":
        return self

    def __exit__(self, *args) -> None:
        self.close()

    @staticmethod
    def _drain_fd(fd: Optional[int]) -> None:
        if fd is None:
            return
        for _ in range(32):
            r, _, _ = select.select([fd], [], [], 0)
            if not r:
                break
            try:
                os.read(fd, 4097)
            except OSError:
                break

    def flush_input(self) -> None:
        self._drain_fd(self._control_fd)

    def flush_bulk_input(self) -> None:
        self._drain_fd(self._bulk_fd)

    @staticmethod
    def _read_timeout(fd: int, size: int, timeout_ms: int) -> Optional[bytes]:
        r, _, _ = select.select([fd], [], [], max(0.001, timeout_ms / 1000.0))
        if not r:
            return None
        try:
            return os.read(fd, size)
        except OSError as exc:
            if exc.errno in (errno.EAGAIN, errno.EWOULDBLOCK):
                return None
            raise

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

        buf = bytearray(65)
        buf[0] = 0x00
        buf[1:] = payload64
        fcntl.ioctl(self._control_fd, _hidiocsfeature(len(buf)), buf, True)

        time.sleep(self.USB_CMD_DELAY_SEC)
        if not expect_ack:
            return None

        for _ in range(max_ack_attempts):
            ack = bytearray(65)
            ack[0] = 0x00
            try:
                fcntl.ioctl(self._control_fd, _hidiocgfeature(len(ack)), ack, True)
                if ack[4] == 0x01 or payload64[1] == 0x02:
                    return bytes(ack)
            except OSError:
                pass
            time.sleep(self.USB_CMD_DELAY_SEC)

        raise IOError(
            f"La tastiera USB non ha confermato il comando 0x{payload64[0]:02X} 0x{payload64[1]:02X}."
        )

    def send_usb_bulk_chunk(self, chunk4096: bytes) -> None:
        if self._bulk_fd is None:
            raise RuntimeError("Interfaccia USB bulk 4097-byte per lo schermo non disponibile.")
        if len(chunk4096) != 4096:
            raise ValueError("Il blocco bulk deve essere di 4096 byte.")

        # Linux hidraw requires Report ID 0x00 prepended so leading bytes are not stripped
        raw = b"\x00" + chunk4096
        written = os.write(self._bulk_fd, raw)
        if written != len(raw):
            raise IOError(f"Scrittura blocco schermo USB incompleta ({written}/{len(raw)} byte).")

        ack = self._read_timeout(self._bulk_fd, 65, timeout_ms=2500)
        if ack is None:
            time.sleep(0.05)

    @staticmethod
    def _is_ack_match(resp: bytes, report33: bytes) -> bool:
        if len(resp) < 3:
            return False
        direct = resp[0] == report33[1] and resp[1] == report33[2] and resp[2] == report33[3]
        with_rid = (
            len(resp) >= 4
            and resp[0] == 0x00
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

        os.write(self._control_fd, report33)
        if post_delay_ms > 0:
            time.sleep(post_delay_ms / 1000.0)
        if not verify_ack:
            return b""

        deadline = time.monotonic() + (ack_timeout_ms / 1000.0)
        while time.monotonic() < deadline:
            rem_ms = max(1, int((deadline - time.monotonic()) * 1000))
            data = self._read_timeout(self._control_fd, 64, timeout_ms=rem_ms)
            if data and self._is_ack_match(data, report33):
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


def open_ajazz_session(preferred_mode: Optional[ConnectionMode] = None) -> LinuxHidSession:
    devices, bt_seen = enumerate_ajazz_devices()
    if not devices:
        if bt_seen:
            raise ConnectionError(
                "Tastiera rilevata solo in Bluetooth: usa il cavo USB-C o il dongle 2.4 GHz."
            )
        raise ConnectionError(
            "AJAZZ AK820 Pro non trovata su /dev/hidraw*. Collega la tastiera via USB-C o dongle 2.4 GHz."
        )

    if preferred_mode != ConnectionMode.WIRELESS_24G:
        usb_ctrls = [d for d in devices if d.is_usb_control]
        usb_ctrls.sort(key=lambda d: (0 if d.usage_page == 0xFF13 else 1, 0 if d.interface_number == 3 else 1))
        if usb_ctrls:
            ctrl = usb_ctrls[0]
            ctrl_fd = _open_hidraw(ctrl.path)
            bulk_info = next((d for d in devices if d.is_usb_screen_bulk), None)
            bulk_fd = None
            if bulk_info is not None:
                try:
                    bulk_fd = _open_hidraw(bulk_info.path)
                except OSError:
                    bulk_fd = None
            return LinuxHidSession(ConnectionMode.USB_WIRED, ctrl, ctrl_fd, bulk_info, bulk_fd)

    if preferred_mode != ConnectionMode.USB_WIRED:
        wireless_devs = [d for d in devices if d.is_wireless_vendor]
        wireless_devs.sort(key=lambda d: (0 if d.interface_number == 3 else 1))
        if wireless_devs:
            wdev = wireless_devs[0]
            wfd = _open_hidraw(wdev.path)
            return LinuxHidSession(ConnectionMode.WIRELESS_24G, wdev, wfd)

    raise ConnectionError(
        "Dispositivo AJAZZ rilevato ma nessuna interfaccia hidraw compatibile trovata."
    )
