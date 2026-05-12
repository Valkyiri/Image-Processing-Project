from __future__ import annotations

import numpy as np
from PIL import Image, ImageChops, ImageFilter, ImageOps

from improc.ops import FilterSpec


def sepia(img: Image.Image, intensity: float = 0.85) -> Image.Image:
    intensity = float(np.clip(float(intensity), 0.0, 1.0))
    rgb = img.convert("RGB")
    arr = np.asarray(rgb, dtype=np.float32)

    r = arr[..., 0]
    g = arr[..., 1]
    b = arr[..., 2]

    sr = 0.393 * r + 0.769 * g + 0.189 * b
    sg = 0.349 * r + 0.686 * g + 0.168 * b
    sb = 0.272 * r + 0.534 * g + 0.131 * b

    sep = np.stack([sr, sg, sb], axis=-1)
    sep = np.clip(sep, 0, 255)
    out = (arr * (1.0 - intensity) + sep * intensity).astype(np.uint8)
    return Image.fromarray(out, mode="RGB")


def vignette(img: Image.Image, strength: float = 0.6) -> Image.Image:
    strength = float(np.clip(float(strength), 0.0, 1.0))
    rgb = img.convert("RGB")
    w, h = rgb.size
    arr = np.asarray(rgb, dtype=np.float32)

    yy, xx = np.mgrid[0:h, 0:w]
    cx = (w - 1) / 2.0
    cy = (h - 1) / 2.0
    dx = (xx - cx) / cx if cx != 0 else 0.0
    dy = (yy - cy) / cy if cy != 0 else 0.0
    d = np.sqrt(dx * dx + dy * dy)
    d = np.clip(d, 0.0, 1.0)
    mask = 1.0 - strength * (d**1.6)
    mask = np.clip(mask, 0.0, 1.0).astype(np.float32)

    out = arr * mask[..., None]
    out = np.clip(out, 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGB")


def pixelate(img: Image.Image, block_size: int = 12) -> Image.Image:
    b = int(block_size)
    if b < 1:
        b = 1
    rgb = img.convert("RGB")
    w, h = rgb.size
    sw = max(1, w // b)
    sh = max(1, h // b)
    small = rgb.resize((sw, sh), resample=Image.Resampling.BOX)
    return small.resize((w, h), resample=Image.Resampling.NEAREST)


def pencil_sketch(img: Image.Image, blur_radius: float = 6.0) -> Image.Image:
    r = max(0.0, float(blur_radius))
    gray = img.convert("L")
    inv = ImageOps.invert(gray)
    blur = inv.filter(ImageFilter.GaussianBlur(radius=r))

    g = np.asarray(gray, dtype=np.float32)
    b = np.asarray(blur, dtype=np.float32)
    denom = 255.0 - b
    denom[denom < 1.0] = 1.0
    out = np.clip((g * 255.0) / denom, 0.0, 255.0).astype(np.uint8)
    return Image.fromarray(out, mode="L")


def glitch_rgb_shift(img: Image.Image, shift_px: int = 8) -> Image.Image:
    s = int(shift_px)
    rgb = img.convert("RGB")
    r, g, b = rgb.split()
    r2 = ImageChops.offset(r, -s, 0)
    b2 = ImageChops.offset(b, s, 0)
    return Image.merge("RGB", (r2, g, b2))


FILTERS: list[FilterSpec] = [
    FilterSpec("bonus_sepia", "Bonus: Sepia Tone"),
    FilterSpec("bonus_vignette", "Bonus: Vignette"),
    FilterSpec("bonus_pixelate", "Bonus: Pixelate"),
    FilterSpec("bonus_sketch", "Bonus: Pencil Sketch"),
    FilterSpec("bonus_glitch", "Bonus: RGB Glitch Shift"),
]


def apply_filter(
    key: str,
    img: Image.Image,
    *,
    p1: float = 0.0,
    p2: float = 0.0,
) -> Image.Image:
    if key == "bonus_sepia":
        return sepia(img, intensity=p1 if p1 else 0.85)
    if key == "bonus_vignette":
        return vignette(img, strength=p1 if p1 else 0.6)
    if key == "bonus_pixelate":
        return pixelate(img, block_size=int(p1) if p1 else 12)
    if key == "bonus_sketch":
        return pencil_sketch(img, blur_radius=p1 if p1 else 6.0)
    if key == "bonus_glitch":
        return glitch_rgb_shift(img, shift_px=int(p1) if p1 else 8)
    raise ValueError(f"Unknown bonus filter key: {key}")

