from __future__ import annotations

from typing import Optional

from PIL import Image

from bonus_filters import filters as bonus

from . import ops
from .ops import FilterSpec


FILTERS: list[FilterSpec] = [*ops.FILTERS, *bonus.FILTERS]


def apply_filter(
    key: str,
    img: Image.Image,
    *,
    img2: Optional[Image.Image] = None,
    p1: float = 0.0,
    p2: float = 0.0,
) -> Image.Image:
    if key.startswith("bonus_"):
        return bonus.apply_filter(key, img, p1=p1, p2=p2)
    return ops.apply_filter(key, img, img2=img2, p1=p1, p2=p2)

