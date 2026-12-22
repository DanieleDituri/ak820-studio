"""
macOS (and universal fallback) HID backend using cython-hidapi (`pip install hidapi`).
Supports both USB Wired (0C45:8009 / 0C45:800A) and 2.4 GHz Dongle (0C45:FDFD).
"""

from __future__ import annotations

import time
from typing import Any, Optional

from hid_common import (
    AJAZZ_VID,
    BLUETOOTH_PID,
    ConnectionMode,
    HidDeviceInfo,
    USB_WIRED_PIDS,
    WIRELESS_24G_PID,
)


def _import_hid() -> Any:
    try:
        import hid  # type: ignore

        return hid
    except ImportError as exc:
        raise RuntimeError(
            "Libreria 'hidapi' mancante su macOS. Esegui './macos/Launch AK820 Studio.command' "
            "oppure installala con: pip install hidapi"
        ) from exc


class HighResTimer:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass


def _decode_path(p: Any) -> str:
    if isinstance(p, bytes):
        return p.decode("utf-8", errors="surrogateescape")
    return str(p)


def _encode_path(p: str) -> bytes:
    return p.encode("utf-8", errors="surrogateescape")


def enumerate_ajazz_devices() -> tuple[list[HidDeviceInfo], bool]:
    hid = _import_hid()
    devices: list[HidDeviceInfo] = []
    bluetooth_seen = False

    for d in hid.enumerate(AJAZZ_VID, 0):
        pid = int(d.get("product_id", 0))
        if pid == BLUETOOTH_PID:
            bluetooth_seen = True
            continue
        elif pid in USB_WIRED_PIDS:
            mode = ConnectionMode.USB_WIRED
        elif pid == WIRELESS_24G_PID:
            mode = ConnectionMode.WIRELESS_24G
        else:
            continue

        up = int(d.get("usage_page", 0))
        usage = int(d.get("usage", 0))
        iface = int(d.get("interface_number", -1))

        # hidapi doesn't always report byte lengths directly; infer from known Usage Pages
        in_len = 33 if (mode == ConnectionMode.WIRELESS_24G and up == 0xFF60) else 0
        out_len = 4097 if (mode == ConnectionMode.USB_WIRED and up == 0xFF68) else (33 if up == 0xFF60 else 0)
        feat_len = 65 if (mode == ConnectionMode.USB_WIRED and up == 0xFF13) else 0

        devices.append(
            HidDeviceInfo(
                path=_decode_path(d.get("path", b"")),
                vid=AJAZZ_VID,
                pid=pid,
                version=int(d.get("release_number", 0)),
                usage_page=up,
                usage=usage,
                input_len=in_len,
                output_len=out_len,
                feature_len=feat_len,
                mode=mode,
                product=str(d.get("product_string") or ""),
                interface_number=iface,
            )
        )

    return devices, bluetooth_seen


def _open_hidapi_device(hid: Any, path_str: str) -> Any:
    try:
        if hasattr(hid, "device"):
            dev = hid.device()
            dev.open_path(_encode_path(path_str))
            return dev
        elif hasattr(hid, "Device"):
            return hid.Device(path=_encode_path(path_str))
        raise RuntimeError("Versione non riconosciuta del modulo Python 'hid'.")
    except OSError as exc:
        raise PermissionError(
            "Impossibile aprire la tastiera su macOS. Concedi il permesso 'Monitoraggio input' "
            "(Impostazioni di Sistema → Privacy e Sicurezza → Monitoraggio input) al Terminale / Python."
        ) from exc


class HidapiSession:
    USB_CMD_DELAY_SEC = 0.035

    def __init__(
        self,
        mode: ConnectionMode,
        control_info: HidDeviceInfo,
        control_dev: Any,
        bulk_info: Optional[HidDeviceInfo] = None,
        bulk_dev: Optional[Any] = None,
    ):
        self.mode = mode
        self.control_info = control_info
        self._control_dev = control_dev
        self.bulk_info = bulk_info
        self._bulk_dev = bulk_dev
        self._closed = False

    @property
    def has_usb_bulk(self) -> bool:
        return self._bulk_dev is not None and not self._closed

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._bulk_dev is not None:
            try:
                self._bulk_dev.close()
            except Exception:
                pass
            self._bulk_dev = None
        if self._control_dev is not None:
            try:
                self._control_dev.close()
            except Exception:
                pass
            self._control_dev = None

    def __enter__(self) -> "HidapiSession":
        return self

    def __exit__(self, *args) -> None:
        self.close()

    @staticmethod
    def _drain(dev: Any) -> None:
        if dev is None:
            return
        for _ in range(16):
            try:
                data = dev.read(65, 1)
                if not data:
                    break
            except Exception:
                break

    def flush_input(self) -> None:
        self._drain(self._control_dev)

    def flush_bulk_input(self) -> None:
        self._drain(self._bulk_dev)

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

        raw = bytes([0x00]) + payload64
        self._control_dev.send_feature_report(raw)
        time.sleep(self.USB_CMD_DELAY_SEC)
        if not expect_ack:
            return None

        for _ in range(max_ack_attempts):
            try:
                ack = bytes(self._control_dev.get_feature_report(0x00, 65))
                if len(ack) >= 5 and (ack[4] == 0x01 or payload64[1] == 0x02):
                    return ack
            except Exception:
                pass
            time.sleep(self.USB_CMD_DELAY_SEC)

        raise IOError(
            f"La tastiera USB non ha confermato il comando 0x{payload64[0]:02X} 0x{payload64[1]:02X}."
        )

    def send_usb_bulk_chunk(self, chunk4096: bytes) -> None:
        if self._bulk_dev is None:
            raise RuntimeError("Interfaccia USB bulk 4097-byte per lo schermo non disponibile.")
        if len(chunk4096) != 4096:
            raise ValueError("Il blocco bulk deve essere di 4096 byte.")

        raw = bytes([0x00]) + chunk4096
        written = self._bulk_dev.write(raw)
        if written < 0:
            raise IOError("Scrittura blocco schermo USB fallita su macOS.")

        ack = self._bulk_dev.read(65, 2500)
        if not ack:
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

        self._control_dev.write(report33)
        if post_delay_ms > 0:
            time.sleep(post_delay_ms / 1000.0)
        if not verify_ack:
            return b""

        deadline = time.monotonic() + (ack_timeout_ms / 1000.0)
        while time.monotonic() < deadline:
            rem_ms = max(1, int((deadline - time.monotonic()) * 1000))
            data = bytes(self._control_dev.read(64, rem_ms))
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


def open_ajazz_session(preferred_mode: Optional[ConnectionMode] = None) -> HidapiSession:
    hid = _import_hid()
    devices, bt_seen = enumerate_ajazz_devices()
    if not devices:
        if bt_seen:
            raise ConnectionError(
                "Tastiera rilevata solo in Bluetooth: usa il cavo USB-C o il dongle 2.4 GHz."
            )
        raise ConnectionError(
            "AJAZZ AK820 Pro non trovata. Collega la tastiera via cavo USB-C o dongle 2.4 GHz."
        )

    if preferred_mode != ConnectionMode.WIRELESS_24G:
        usb_ctrls = [d for d in devices if d.is_usb_control]
        usb_ctrls.sort(key=lambda d: (0 if d.usage_page == 0xFF13 else 1, 0 if d.interface_number == 3 else 1))
        if usb_ctrls:
            ctrl = usb_ctrls[0]
            ctrl_dev = _open_hidapi_device(hid, ctrl.path)
            bulk_info = next((d for d in devices if d.is_usb_screen_bulk), None)
            bulk_dev = None
            if bulk_info is not None:
                try:
                    bulk_dev = _open_hidapi_device(hid, bulk_info.path)
                except Exception:
                    bulk_dev = None
            return HidapiSession(ConnectionMode.USB_WIRED, ctrl, ctrl_dev, bulk_info, bulk_dev)

    if preferred_mode != ConnectionMode.USB_WIRED:
        wireless_devs = [d for d in devices if d.is_wireless_vendor]
        wireless_devs.sort(key=lambda d: (0 if d.interface_number == 3 else 1))
        if wireless_devs:
            wdev = wireless_devs[0]
            wdev_handle = _open_hidapi_device(hid, wdev.path)
            return HidapiSession(ConnectionMode.WIRELESS_24G, wdev, wdev_handle)

    raise ConnectionError(
        "Dispositivo AJAZZ rilevato ma nessuna interfaccia di controllo compatibile trovata."
    )
