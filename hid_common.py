"""
Shared HID types, constants, and USB HID Report Descriptor parser
used across Windows, Linux, and macOS backends.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

AJAZZ_VID = 0x0C45
USB_WIRED_PIDS = (0x8009, 0x800A)
WIRELESS_24G_PID = 0xFDFD
BLUETOOTH_PID = 0xFEFE


class ConnectionMode(str, Enum):
    USB_WIRED = "usb"
    WIRELESS_24G = "wireless_24g"


@dataclass
class HidDeviceInfo:
    path: str
    vid: int
    pid: int
    version: int
    usage_page: int
    usage: int
    input_len: int
    output_len: int
    feature_len: int
    mode: ConnectionMode
    product: str
    interface_number: int = -1

    @property
    def is_usb_control(self) -> bool:
        if self.mode != ConnectionMode.USB_WIRED:
            return False
        if self.feature_len == 65 or self.usage_page == 0xFF13:
            return True
        return self.usage_page == 0 and self.interface_number == 3

    @property
    def is_usb_screen_bulk(self) -> bool:
        if self.mode != ConnectionMode.USB_WIRED:
            return False
        if self.output_len == 4097 or self.usage_page == 0xFF68:
            return True
        return self.usage_page == 0 and self.interface_number == 2

    @property
    def is_wireless_vendor(self) -> bool:
        if self.mode != ConnectionMode.WIRELESS_24G:
            return False
        if self.usage_page == 0xFF60:
            if self.input_len in (0, 33) and self.output_len in (0, 33):
                return True
        return self.usage_page == 0 and self.interface_number == 3


def parse_hid_report_descriptor(desc: bytes) -> dict[str, int]:
    """
    Minimal USB HID 1.11 Report Descriptor parser.
    Extracts top-level UsagePage, Usage, and max Input/Output/Feature report byte lengths
    (including the +1 Report ID byte to match Win32 HIDP_CAPS conventions).
    """
    usage_page = 0
    top_usage_page = 0
    top_usage = 0
    report_size = 0
    report_count = 0
    has_report_id = False

    in_bits: dict[int, int] = {}
    out_bits: dict[int, int] = {}
    feat_bits: dict[int, int] = {}
    cur_rid = 0

    i = 0
    n = len(desc)
    while i < n:
        prefix = desc[i]
        i += 1
        if prefix == 0xFE:  # Long item
            if i + 2 > n:
                break
            data_len = desc[i]
            i += 2 + data_len
            continue

        size_code = prefix & 0x03
        data_len = 4 if size_code == 3 else size_code
        item_type = (prefix >> 2) & 0x03
        item_tag = (prefix >> 4) & 0x0F

        if i + data_len > n:
            break
        val = int.from_bytes(desc[i : i + data_len], "little") if data_len else 0
        i += data_len

        if item_type == 1:  # Global
            if item_tag == 0x0:  # Usage Page
                usage_page = val
                if top_usage_page == 0:
                    top_usage_page = val
            elif item_tag == 0x7:  # Report Size
                report_size = val
            elif item_tag == 0x8:  # Report ID
                cur_rid = val
                has_report_id = True
            elif item_tag == 0x9:  # Report Count
                report_count = val
        elif item_type == 2:  # Local
            if item_tag == 0x0 and top_usage == 0:  # Usage
                top_usage = val
        elif item_type == 0:  # Main
            bits = report_size * report_count
            if item_tag == 0x8:  # Input
                in_bits[cur_rid] = in_bits.get(cur_rid, 0) + bits
            elif item_tag == 0x9:  # Output
                out_bits[cur_rid] = out_bits.get(cur_rid, 0) + bits
            elif item_tag == 0xB:  # Feature
                feat_bits[cur_rid] = feat_bits.get(cur_rid, 0) + bits

    def max_len(bit_map: dict[int, int]) -> int:
        if not bit_map:
            return 0
        max_bytes = max((b + 7) // 8 for b in bit_map.values())
        return max_bytes + 1  # +1 for Report ID byte (0x00 or explicit ID)

    return {
        "usage_page": top_usage_page,
        "usage": top_usage,
        "input_len": max_len(in_bits),
        "output_len": max_len(out_bits),
        "feature_len": max_len(feat_bits),
        "has_report_id": int(has_report_id),
    }
