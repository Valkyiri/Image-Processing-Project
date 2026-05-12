from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
from PIL import Image, ImageChops, ImageEnhance, ImageFilter, ImageOps


def load_image(path: str, *, mode: str = "RGB") -> Image.Image:
    img = Image.open(path)
    if mode:
        img = img.convert(mode)
    return img


def save_image(img: Image.Image, path: str) -> None:
    img.save(path)


def to_grayscale_average(img: Image.Image) -> Image.Image:
    rgb = img.convert("RGB")
    arr = np.asarray(rgb, dtype=np.uint16)
    gray = (arr[..., 0] + arr[..., 1] + arr[..., 2]) // 3
    return Image.fromarray(gray.astype(np.uint8), mode="L")


def brighten(img: Image.Image, delta: int) -> Image.Image:
    arr = np.asarray(img, dtype=np.int16)
    out = np.clip(arr + int(delta), 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode=img.mode)


def darken(img: Image.Image, delta: int) -> Image.Image:
    return brighten(img, -int(delta))


def complement(img: Image.Image) -> Image.Image:
    if img.mode not in {"L", "RGB"}:
        img = img.convert("RGB")
    return ImageOps.invert(img)


def solarize_invert_below(img: Image.Image, threshold: int) -> Image.Image:
    if img.mode not in {"L", "RGB"}:
        img = img.convert("RGB")
    arr = np.asarray(img, dtype=np.uint8)
    t = np.uint8(np.clip(int(threshold), 0, 255))
    out = np.where(arr < t, 255 - arr, arr).astype(np.uint8)
    return Image.fromarray(out, mode=img.mode)


def solarize_invert_above(img: Image.Image, threshold: int) -> Image.Image:
    if img.mode not in {"L", "RGB"}:
        img = img.convert("RGB")
    arr = np.asarray(img, dtype=np.uint8)
    t = np.uint8(np.clip(int(threshold), 0, 255))
    out = np.where(arr > t, 255 - arr, arr).astype(np.uint8)
    return Image.fromarray(out, mode=img.mode)


def floyd_steinberg_dither(img: Image.Image) -> Image.Image:
    return img.convert("1", dither=Image.Dither.FLOYDSTEINBERG)


def median_filter(img: Image.Image, size: int = 3) -> Image.Image:
    k = _odd_kernel(size)
    return img.filter(ImageFilter.MedianFilter(size=k))


def min_filter(img: Image.Image, size: int = 3) -> Image.Image:
    k = _odd_kernel(size)
    return img.filter(ImageFilter.MinFilter(size=k))


def max_filter(img: Image.Image, size: int = 3) -> Image.Image:
    k = _odd_kernel(size)
    return img.filter(ImageFilter.MaxFilter(size=k))


def mean_filter(img: Image.Image, size: int = 3) -> Image.Image:
    k = _odd_kernel(size)
    radius = max(0, (k - 1) / 2)
    return img.filter(ImageFilter.BoxBlur(radius=radius))


def gaussian_blur(img: Image.Image, radius: float = 1.5) -> Image.Image:
    r = max(0.0, float(radius))
    return img.filter(ImageFilter.GaussianBlur(radius=r))


def add_salt_pepper_noise(
    img: Image.Image,
    *,
    amount: float = 0.05,
    salt_vs_pepper: float = 0.5,
    seed: Optional[int] = None,
) -> Image.Image:
    if img.mode not in {"L", "RGB"}:
        img = img.convert("RGB")
    rng = np.random.default_rng(seed)
    arr = np.asarray(img, dtype=np.uint8).copy()
    h, w = arr.shape[:2]

    amount = float(np.clip(amount, 0.0, 1.0))
    salt_vs_pepper = float(np.clip(salt_vs_pepper, 0.0, 1.0))

    num = int(amount * h * w)
    if num <= 0:
        return img.copy()

    ys = rng.integers(0, h, size=num)
    xs = rng.integers(0, w, size=num)
    is_salt = rng.random(size=num) < salt_vs_pepper

    if arr.ndim == 2:
        arr[ys[is_salt], xs[is_salt]] = 255
        arr[ys[~is_salt], xs[~is_salt]] = 0
        return Image.fromarray(arr, mode="L")

    arr[ys[is_salt], xs[is_salt], :] = 255
    arr[ys[~is_salt], xs[~is_salt], :] = 0
    return Image.fromarray(arr, mode="RGB")


def blend_add(img1: Image.Image, img2: Image.Image) -> Image.Image:
    a, b = _match_images(img1, img2)
    return ImageChops.add(a, b, scale=1.0, offset=0)


def blend_subtract(img1: Image.Image, img2: Image.Image) -> Image.Image:
    a, b = _match_images(img1, img2)
    return ImageChops.subtract(a, b, scale=1.0, offset=0)


def abs_difference(img1: Image.Image, img2: Image.Image) -> Image.Image:
    a, b = _match_images(img1, img2)
    return ImageChops.difference(a, b)


def otsu_threshold_value(img: Image.Image) -> int:
    gray = img.convert("L")
    arr = np.asarray(gray, dtype=np.uint8)
    hist = np.bincount(arr.ravel(), minlength=256).astype(np.float64)
    total = hist.sum()
    if total == 0:
        return 0

    prob = hist / total
    omega = np.cumsum(prob)
    mu = np.cumsum(prob * np.arange(256))
    mu_t = mu[-1]

    denom = omega * (1.0 - omega)
    denom[denom == 0] = np.nan
    sigma_b2 = (mu_t * omega - mu) ** 2 / denom
    t = int(np.nanargmax(sigma_b2))
    return t


def otsu_binarize(img: Image.Image) -> Image.Image:
    t = otsu_threshold_value(img)
    gray = img.convert("L")
    arr = np.asarray(gray, dtype=np.uint8)
    out = (arr >= t).astype(np.uint8) * 255
    return Image.fromarray(out, mode="L")


def dilation(img: Image.Image, size: int = 5) -> Image.Image:
    k = _odd_kernel(size)
    return _morph(img, k, op="max")


def erosion(img: Image.Image, size: int = 5) -> Image.Image:
    k = _odd_kernel(size)
    return _morph(img, k, op="min")


def opening(img: Image.Image, size: int = 5) -> Image.Image:
    return dilation(erosion(img, size=size), size=size)


def closing(img: Image.Image, size: int = 5) -> Image.Image:
    return erosion(dilation(img, size=size), size=size)


@dataclass(frozen=True)
class FilterSpec:
    key: str
    label: str
    needs_second_image: bool = False


FILTERS: list[FilterSpec] = [
    FilterSpec("floyd", "Floyd-Steinberg Dither"),
    FilterSpec("gray", "RGB → Grayscale (Average)"),
    FilterSpec("brighten", "Brighten (+delta)"),
    FilterSpec("darken", "Darken (-delta)"),
    FilterSpec("complement", "Complement (Invert)"),
    FilterSpec("solarize_below", "Solarize (Invert Below Threshold)"),
    FilterSpec("solarize_above", "Solarize (Invert Above Threshold)"),
    FilterSpec("otsu", "Otsu Threshold"),
    FilterSpec("median", "Median Filter"),
    FilterSpec("min", "Min Filter"),
    FilterSpec("max", "Max Filter"),
    FilterSpec("mean", "Mean Filter (Box Blur)"),
    FilterSpec("gaussian", "Gaussian Blur"),
    FilterSpec("salt_pepper", "Add Salt & Pepper Noise"),
    FilterSpec("add", "Blend: Add", needs_second_image=True),
    FilterSpec("subtract", "Blend: Subtract", needs_second_image=True),
    FilterSpec("diff", "Blend: Absolute Difference", needs_second_image=True),
    FilterSpec("dilate", "Morphology: Dilation"),
    FilterSpec("erode", "Morphology: Erosion"),
    FilterSpec("open", "Morphology: Opening"),
    FilterSpec("close", "Morphology: Closing"),
]


def apply_filter(
    key: str,
    img: Image.Image,
    *,
    img2: Optional[Image.Image] = None,
    p1: float = 0.0,
    p2: float = 0.0,
) -> Image.Image:
    if key == "floyd":
        return floyd_steinberg_dither(img)
    if key == "gray":
        return to_grayscale_average(img)
    if key == "brighten":
        return brighten(img, int(p1))
    if key == "darken":
        return darken(img, int(p1))
    if key == "complement":
        return complement(img)
    if key == "solarize_below":
        return solarize_invert_below(img, int(p1))
    if key == "solarize_above":
        return solarize_invert_above(img, int(p1))
    if key == "otsu":
        return otsu_binarize(img)
    if key == "median":
        return median_filter(img, int(p1) if p1 else 3)
    if key == "min":
        return min_filter(img, int(p1) if p1 else 3)
    if key == "max":
        return max_filter(img, int(p1) if p1 else 3)
    if key == "mean":
        return mean_filter(img, int(p1) if p1 else 3)
    if key == "gaussian":
        return gaussian_blur(img, float(p1) if p1 else 1.5)
    if key == "salt_pepper":
        amount = float(p1) if p1 else 0.05
        salt_vs_pepper = float(p2) if p2 else 0.5
        return add_salt_pepper_noise(img, amount=amount, salt_vs_pepper=salt_vs_pepper)
    if key == "add":
        if img2 is None:
            raise ValueError("Second image is required for add.")
        return blend_add(img, img2)
    if key == "subtract":
        if img2 is None:
            raise ValueError("Second image is required for subtract.")
        return blend_subtract(img, img2)
    if key == "diff":
        if img2 is None:
            raise ValueError("Second image is required for difference.")
        return abs_difference(img, img2)
    if key == "dilate":
        return dilation(img, int(p1) if p1 else 5)
    if key == "erode":
        return erosion(img, int(p1) if p1 else 5)
    if key == "open":
        return opening(img, int(p1) if p1 else 5)
    if key == "close":
        return closing(img, int(p1) if p1 else 5)
    raise ValueError(f"Unknown filter key: {key}")


def _odd_kernel(size: int) -> int:
    k = int(size)
    if k <= 0:
        k = 1
    if k % 2 == 0:
        k += 1
    return k


def _match_images(img1: Image.Image, img2: Image.Image) -> tuple[Image.Image, Image.Image]:
    a = img1.convert("RGB")
    b = img2.convert("RGB")
    if b.size != a.size:
        b = b.resize(a.size)
    return a, b


def _morph(img: Image.Image, k: int, *, op: str) -> Image.Image:
    gray = img.convert("L")
    arr = np.asarray(gray, dtype=np.uint8)
    pad = k // 2
    padded = np.pad(arr, ((pad, pad), (pad, pad)), mode="edge")

    views = []
    for dy in range(k):
        for dx in range(k):
            views.append(padded[dy : dy + arr.shape[0], dx : dx + arr.shape[1]])

    stack = np.stack(views, axis=0)
    if op == "max":
        out = np.max(stack, axis=0).astype(np.uint8)
    elif op == "min":
        out = np.min(stack, axis=0).astype(np.uint8)
    else:
        raise ValueError("op must be 'max' or 'min'")
    return Image.fromarray(out, mode="L")

