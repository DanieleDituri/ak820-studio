"""
TFT 128x128 Image, GIF, Pixel-Art, Text & Procedural Animation processor.
Uses Pillow (PIL) to decode, resize, adjust, preview (base64 PNG/GIF), and encode to RGB565 LE.
"""

from __future__ import annotations

import base64
import colorsys
import io
import math
import random
from typing import Any

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps, ImageSequence

from protocol import SCREEN_HEIGHT, SCREEN_MAX_FRAMES, SCREEN_WIDTH


def image_to_rgb565_le(img: Image.Image) -> bytes:
    """Convert a 128x128 RGB Pillow image to RGB565 little-endian bytes (32768 bytes)."""
    if img.size != (SCREEN_WIDTH, SCREEN_HEIGHT):
        img = img.resize((SCREEN_WIDTH, SCREEN_HEIGHT), Image.Resampling.LANCZOS)
    if img.mode != "RGB":
        img = img.convert("RGB")

    raw = img.tobytes()
    out = bytearray(SCREEN_WIDTH * SCREEN_HEIGHT * 2)
    dst = 0
    for i in range(0, len(raw), 3):
        r = raw[i]
        g = raw[i + 1]
        b = raw[i + 2]
        v = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
        out[dst] = v & 0xFF
        out[dst + 1] = (v >> 8) & 0xFF
        dst += 2
    return bytes(out)


def _parse_hex_color(hex_str: str, default: tuple[int, int, int] = (0, 0, 0)) -> tuple[int, int, int]:
    s = (hex_str or "").strip().lstrip("#")
    if len(s) == 6:
        try:
            return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
        except ValueError:
            pass
    return default


def _fit_frame(
    frame: Image.Image,
    fit_mode: str,
    bg_color: tuple[int, int, int],
    brightness: float,
    contrast: float,
    sharpness: float,
) -> Image.Image:
    rgba = frame.convert("RGBA")
    bg = Image.new("RGBA", rgba.size, (*bg_color, 255))
    rgb = Image.alpha_composite(bg, rgba).convert("RGB")

    if fit_mode == "cover":
        out = ImageOps.fit(rgb, (SCREEN_WIDTH, SCREEN_HEIGHT), method=Image.Resampling.LANCZOS)
    elif fit_mode == "contain":
        contained = ImageOps.contain(rgb, (SCREEN_WIDTH, SCREEN_HEIGHT), method=Image.Resampling.LANCZOS)
        out = Image.new("RGB", (SCREEN_WIDTH, SCREEN_HEIGHT), bg_color)
        x = (SCREEN_WIDTH - contained.width) // 2
        y = (SCREEN_HEIGHT - contained.height) // 2
        out.paste(contained, (x, y))
    else:  # stretch
        out = rgb.resize((SCREEN_WIDTH, SCREEN_HEIGHT), Image.Resampling.LANCZOS)

    if abs(brightness - 1.0) > 0.01:
        out = ImageEnhance.Brightness(out).enhance(brightness)
    if abs(contrast - 1.0) > 0.01:
        out = ImageEnhance.Contrast(out).enhance(contrast)
    if abs(sharpness - 1.0) > 0.01:
        out = ImageEnhance.Sharpness(out).enhance(sharpness)
    return out


def decode_uploaded_media(
    raw_bytes: bytes,
    fit_mode: str = "cover",
    bg_hex: str = "#000000",
    brightness: float = 1.0,
    contrast: float = 1.0,
    sharpness: float = 1.0,
    speed_mult: float = 1.0,
    max_frames: int = 60,
) -> list[tuple[Image.Image, int]]:
    """Decode PNG/JPG/BMP/WebP/GIF into a list of (128x128 RGB Image, delay_ms)."""
    bg_color = _parse_hex_color(bg_hex, (0, 0, 0))
    max_frames = max(1, min(int(max_frames), SCREEN_MAX_FRAMES))
    speed_mult = max(0.2, min(float(speed_mult), 4.0))

    im = Image.open(io.BytesIO(raw_bytes))
    raw_frames: list[tuple[Image.Image, int]] = []

    is_animated = getattr(im, "is_animated", False) and getattr(im, "n_frames", 1) > 1
    if is_animated:
        for frame in ImageSequence.Iterator(im):
            delay = int(frame.info.get("duration", im.info.get("duration", 80)) or 80)
            if delay < 20:
                delay = 80
            raw_frames.append((frame.copy(), delay))
    else:
        raw_frames.append((im.copy(), 100))

    # Subsample evenly if animation exceeds max_frames
    if len(raw_frames) > max_frames:
        step = len(raw_frames) / max_frames
        sampled = []
        for i in range(max_frames):
            idx = min(int(i * step), len(raw_frames) - 1)
            img_f, d = raw_frames[idx]
            sampled.append((img_f, int(d * step)))
        raw_frames = sampled

    result: list[tuple[Image.Image, int]] = []
    for img_f, delay in raw_frames:
        fitted = _fit_frame(img_f, fit_mode, bg_color, brightness, contrast, sharpness)
        adj_delay = max(20, min(510, int(round(delay / speed_mult))))
        result.append((fitted, adj_delay))
    return result


def frames_to_preview_data_url(frames: list[tuple[Image.Image, int]]) -> str:
    """Encode processed 128x128 frames as an animated GIF or PNG data URL for browser preview."""
    buf = io.BytesIO()
    if len(frames) == 1:
        frames[0][0].save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/png;base64,{b64}"
    else:
        imgs = [f[0].quantize(colors=256, method=Image.Quantize.MEDIANCUT) for f in frames]
        durations = [f[1] for f in frames]
        imgs[0].save(
            buf,
            format="GIF",
            save_all=True,
            append_images=imgs[1:],
            duration=durations,
            loop=0,
            disposal=2,
        )
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/gif;base64,{b64}"


def frames_to_rgb565_list(frames: list[tuple[Image.Image, int]]) -> list[tuple[bytes, int]]:
    return [(image_to_rgb565_le(img), delay) for img, delay in frames]


# ---------------------------------------------------------------------------
# Procedural Animations & Creative Generators
# ---------------------------------------------------------------------------

def _load_font(size: int) -> ImageFont.ImageFont:
    candidates = [
        # Windows
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\consolab.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        # macOS
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial Bold.ttf",
        # Linux
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf",
        "/usr/share/fonts/noto/NotoSans-Bold.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def generate_procedural(
    kind: str,
    primary_hex: str = "#00E5FF",
    secondary_hex: str = "#FF00AA",
    bg_hex: str = "#05070D",
    frame_count: int = 24,
    fps: int = 12,
    text: str = "AK820 PRO",
    subtext: str = "ITALIA",
) -> list[tuple[Image.Image, int]]:
    """Generate procedural 128x128 animations ready for the AK820 Pro TFT screen."""
    c1 = _parse_hex_color(primary_hex, (0, 229, 255))
    c2 = _parse_hex_color(secondary_hex, (255, 0, 170))
    bg = _parse_hex_color(bg_hex, (5, 7, 13))
    frame_count = max(1, min(int(frame_count), 60))
    fps = max(4, min(int(fps), 25))
    delay_ms = max(40, int(round(1000 / fps)))

    frames: list[tuple[Image.Image, int]] = []

    if kind == "matrix":
        rng = random.Random(42)
        cols = 16
        drops = [rng.randint(0, 15) for _ in range(cols)]
        speeds = [rng.choice([1, 1, 2]) for _ in range(cols)]
        chars = "01アイウエオカキクケコAK820"
        font = _load_font(10)
        for f in range(frame_count):
            img = Image.new("RGB", (128, 128), bg)
            draw = ImageDraw.Draw(img)
            for col in range(cols):
                head_y = (drops[col] + f * speeds[col]) % 20
                for tail in range(7):
                    row = (head_y - tail) % 20
                    y = row * 8 - 8
                    if y < -8 or y >= 128:
                        continue
                    fade = max(0.0, 1.0 - tail / 7.0)
                    if tail == 0:
                        color = (220, 255, 230)
                    else:
                        color = (int(c1[0] * fade), int(c1[1] * fade), int(c1[2] * fade))
                    ch = chars[(col * 7 + row * 3 + f) % len(chars)]
                    draw.text((col * 8 + 1, y), ch, fill=color, font=font)
            frames.append((img, delay_ms))

    elif kind == "plasma":
        # Render at 32x32 and upscale smoothly for fast, vibrant plasma
        for f in range(frame_count):
            t = (f / frame_count) * 2.0 * math.pi
            small = Image.new("RGB", (32, 32))
            px = small.load()
            for y in range(32):
                for x in range(32):
                    v = (
                        math.sin(x * 0.25 + t)
                        + math.sin(y * 0.25 - t)
                        + math.sin((x + y) * 0.18 + t)
                        + math.sin(math.hypot(x - 16, y - 16) * 0.35 - t * 2)
                    )
                    u = (v + 4.0) / 8.0
                    r = int(c1[0] * (1 - u) + c2[0] * u)
                    g = int(c1[1] * (1 - u) + c2[1] * u)
                    b = int(c1[2] * (1 - u) + c2[2] * u)
                    px[x, y] = (r, g, b)
            img = small.resize((128, 128), Image.Resampling.BILINEAR)
            frames.append((img, delay_ms))

    elif kind == "synthwave":
        for f in range(frame_count):
            phase = f / frame_count
            img = Image.new("RGB", (128, 128), bg)
            draw = ImageDraw.Draw(img)
            # Sky gradient
            for y in range(74):
                t = y / 74.0
                r = int(bg[0] * (1 - t) + c2[0] * t * 0.55)
                g = int(bg[1] * (1 - t) + c2[1] * t * 0.35)
                b = int(bg[2] * (1 - t) + c2[2] * t * 0.65)
                draw.line([(0, y), (128, y)], fill=(r, g, b))
            # Retro sun
            draw.ellipse([34, 16, 94, 76], fill=c2)
            draw.ellipse([39, 21, 89, 71], fill=(255, 200, 70))
            for sy in range(44, 76, 6):
                draw.rectangle([30, sy, 98, sy + 2], fill=(25, 10, 45))
            # Horizon ground
            draw.rectangle([0, 74, 128, 128], fill=(8, 6, 20))
            draw.line([(0, 74), (128, 74)], fill=c1, width=2)
            # Perspective grid lines
            for gx in range(-6, 7):
                draw.line([(64 + gx * 8, 74), (64 + gx * 34, 128)], fill=c1)
            for gy in range(6):
                u = ((gy + phase) / 6.0) ** 1.8
                y = int(74 + u * 54)
                draw.line([(0, y), (128, y)], fill=c2)
            frames.append((img, delay_ms))

    elif kind == "fire":
        # Stylized digital neon flame
        rng = random.Random(7)
        for f in range(frame_count):
            t = (f / frame_count) * 2.0 * math.pi
            small = Image.new("RGB", (32, 32))
            px = small.load()
            for y in range(32):
                ny = (31 - y) / 31.0  # 0 at bottom, 1 at top
                for x in range(32):
                    wave = math.sin(x * 0.45 + t * 2) * 0.12 + math.cos(y * 0.35 - t * 3) * 0.1
                    heat = max(0.0, 1.0 - ny * 1.15 + wave - abs(x - 15.5) * 0.015)
                    if heat > 0.72:
                        col = (255, 245, 180)
                    elif heat > 0.42:
                        u = (heat - 0.42) / 0.30
                        col = (int(c2[0] * (1 - u) + 255 * u), int(c2[1] * (1 - u) + 180 * u), int(c2[2] * (1 - u) + 40 * u))
                    elif heat > 0.15:
                        u = (heat - 0.15) / 0.27
                        col = (int(c1[0] * u), int(c1[1] * u), int(c1[2] * u))
                    else:
                        col = bg
                    px[x, y] = col
            img = small.resize((128, 128), Image.Resampling.BILINEAR)
            frames.append((img, delay_ms))

    elif kind == "equalizer":
        bars = 10
        for f in range(frame_count):
            t = (f / frame_count) * 2.0 * math.pi
            img = Image.new("RGB", (128, 128), bg)
            draw = ImageDraw.Draw(img)
            bar_w = 9
            gap = 3
            start_x = (128 - (bars * bar_w + (bars - 1) * gap)) // 2
            for b_idx in range(bars):
                h_norm = 0.22 + 0.72 * abs(math.sin(t + b_idx * 0.65) * math.cos(t * 0.5 - b_idx * 0.35))
                segs = max(2, int(h_norm * 14))
                x0 = start_x + b_idx * (bar_w + gap)
                for s in range(segs):
                    u = s / 13.0
                    col = (
                        int(c1[0] * (1 - u) + c2[0] * u),
                        int(c1[1] * (1 - u) + c2[1] * u),
                        int(c1[2] * (1 - u) + c2[2] * u),
                    )
                    y1 = 118 - s * 8
                    draw.rounded_rectangle([x0, y1 - 5, x0 + bar_w, y1], radius=2, fill=col)
            frames.append((img, delay_ms))

    elif kind == "radar":
        for f in range(frame_count):
            angle = (f / frame_count) * 2.0 * math.pi
            img = Image.new("RGB", (128, 128), bg)
            draw = ImageDraw.Draw(img)
            dim = (c1[0] // 4, c1[1] // 4, c1[2] // 4)
            for rad in (20, 40, 58):
                draw.ellipse([64 - rad, 64 - rad, 64 + rad, 64 + rad], outline=dim, width=1)
            draw.line([(64, 6), (64, 122)], fill=dim)
            draw.line([(6, 64), (122, 64)], fill=dim)
            # Sweep trails
            for step in range(14):
                a = angle - step * 0.08
                fade = 1.0 - step / 14.0
                col = (int(c1[0] * fade), int(c1[1] * fade), int(c1[2] * fade))
                x = 64 + int(math.cos(a) * 58)
                y = 64 + int(math.sin(a) * 58)
                draw.line([(64, 64), (x, y)], fill=col, width=2 if step == 0 else 1)
            # Blips
            for bx, by in ((88, 42), (42, 86), (92, 82)):
                draw.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=c2)
            frames.append((img, delay_ms))

    elif kind == "text_banner":
        title = (text or "AK820 PRO").strip()[:28]
        sub = (subtext or "").strip()[:28]
        font_big = _load_font(22)
        font_sub = _load_font(13)
        for f in range(frame_count):
            phase = f / frame_count
            pulse = 0.65 + 0.35 * math.sin(phase * 2.0 * math.pi)
            img = Image.new("RGB", (128, 128), bg)
            draw = ImageDraw.Draw(img)
            border_col = (
                int(c1[0] * pulse + c2[0] * (1 - pulse)),
                int(c1[1] * pulse + c2[1] * (1 - pulse)),
                int(c1[2] * pulse + c2[2] * (1 - pulse)),
            )
            draw.rounded_rectangle([4, 4, 123, 123], radius=14, outline=border_col, width=3)
            # Measure text
            tb = draw.textbbox((0, 0), title, font=font_big)
            tw, th = tb[2] - tb[0], tb[3] - tb[1]
            if tw > 110:
                # Marquee scroll
                total = tw + 128
                tx = 128 - int(phase * total)
                ty = 42 if sub else (128 - th) // 2 - 4
            else:
                tx = (128 - tw) // 2
                ty = 40 if sub else (128 - th) // 2 - 4
            draw.text((tx, ty), title, fill=c1, font=font_big)
            if sub:
                sb = draw.textbbox((0, 0), sub, font=font_sub)
                sw = sb[2] - sb[0]
                draw.text(((128 - sw) // 2, 76), sub, fill=c2, font=font_sub)
            frames.append((img, delay_ms))

    else:  # neon_rings fallback
        for f in range(frame_count):
            phase = f / frame_count
            img = Image.new("RGB", (128, 128), bg)
            draw = ImageDraw.Draw(img)
            for i in range(6):
                u = (phase + i / 6.0) % 1.0
                rad = int(u * 78)
                hue = (u + 0.1) % 1.0
                rr, gg, bb = colorsys.hsv_to_rgb(hue, 0.9, 1.0 - u * 0.4)
                col = (int(rr * 255), int(gg * 255), int(bb * 255))
                if rad > 2:
                    draw.ellipse([64 - rad, 64 - rad, 64 + rad, 64 + rad], outline=col, width=3)
            frames.append((img, delay_ms))

    return frames


def decode_pixel_grid(grid: list[list[str]]) -> list[tuple[Image.Image, int]]:
    """Convert an NxN grid of '#RRGGBB' hex strings into a crisp nearest-neighbor 128x128 frame."""
    h = len(grid)
    w = len(grid[0]) if h > 0 else 0
    if w == 0 or h == 0:
        raise ValueError("Griglia pixel vuota.")
    small = Image.new("RGB", (w, h), (0, 0, 0))
    px = small.load()
    for y in range(h):
        row = grid[y]
        for x in range(min(w, len(row))):
            px[x, y] = _parse_hex_color(row[x], (0, 0, 0))
    img = small.resize((SCREEN_WIDTH, SCREEN_HEIGHT), Image.Resampling.NEAREST)
    return [(img, 100)]
