from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from tkinter import filedialog, ttk
from typing import Optional

from PIL import Image, ImageTk

from . import ops, registry


@dataclass
class ParamConfig:
    label: str
    default: str
    enabled: bool = True


PARAMS_BY_FILTER: dict[str, tuple[ParamConfig, ParamConfig]] = {
    "floyd": (ParamConfig("Param 1", "0", False), ParamConfig("Param 2", "0", False)),
    "gray": (ParamConfig("Param 1", "0", False), ParamConfig("Param 2", "0", False)),
    "brighten": (ParamConfig("Delta (0-255)", "80", True), ParamConfig("Param 2", "0", False)),
    "darken": (ParamConfig("Delta (0-255)", "50", True), ParamConfig("Param 2", "0", False)),
    "complement": (ParamConfig("Param 1", "0", False), ParamConfig("Param 2", "0", False)),
    "solarize_below": (ParamConfig("Threshold (0-255)", "100", True), ParamConfig("Param 2", "0", False)),
    "solarize_above": (ParamConfig("Threshold (0-255)", "100", True), ParamConfig("Param 2", "0", False)),
    "otsu": (ParamConfig("Param 1", "0", False), ParamConfig("Param 2", "0", False)),
    "median": (ParamConfig("Kernel Size (odd)", "3", True), ParamConfig("Param 2", "0", False)),
    "min": (ParamConfig("Kernel Size (odd)", "3", True), ParamConfig("Param 2", "0", False)),
    "max": (ParamConfig("Kernel Size (odd)", "3", True), ParamConfig("Param 2", "0", False)),
    "mean": (ParamConfig("Kernel Size (odd)", "5", True), ParamConfig("Param 2", "0", False)),
    "gaussian": (ParamConfig("Radius", "1.5", True), ParamConfig("Param 2", "0", False)),
    "salt_pepper": (ParamConfig("Amount (0-1)", "0.05", True), ParamConfig("Salt Ratio (0-1)", "0.5", True)),
    "add": (ParamConfig("Param 1", "0", False), ParamConfig("Param 2", "0", False)),
    "subtract": (ParamConfig("Param 1", "0", False), ParamConfig("Param 2", "0", False)),
    "diff": (ParamConfig("Param 1", "0", False), ParamConfig("Param 2", "0", False)),
    "dilate": (ParamConfig("Kernel Size (odd)", "5", True), ParamConfig("Param 2", "0", False)),
    "erode": (ParamConfig("Kernel Size (odd)", "5", True), ParamConfig("Param 2", "0", False)),
    "open": (ParamConfig("Kernel Size (odd)", "5", True), ParamConfig("Param 2", "0", False)),
    "close": (ParamConfig("Kernel Size (odd)", "5", True), ParamConfig("Param 2", "0", False)),
    "bonus_sepia": (ParamConfig("Intensity (0-1)", "0.85", True), ParamConfig("Param 2", "0", False)),
    "bonus_vignette": (ParamConfig("Strength (0-1)", "0.6", True), ParamConfig("Param 2", "0", False)),
    "bonus_pixelate": (ParamConfig("Block Size (px)", "12", True), ParamConfig("Param 2", "0", False)),
    "bonus_sketch": (ParamConfig("Blur Radius", "6", True), ParamConfig("Param 2", "0", False)),
    "bonus_glitch": (ParamConfig("Shift (px)", "8", True), ParamConfig("Param 2", "0", False)),
}


class ImageApp(ttk.Frame):
    def __init__(self, master: tk.Tk) -> None:
        super().__init__(master)
        self.master = master

        self.original: Optional[Image.Image] = None
        self.second: Optional[Image.Image] = None
        self.result: Optional[Image.Image] = None

        self._orig_tk: Optional[ImageTk.PhotoImage] = None
        self._res_tk: Optional[ImageTk.PhotoImage] = None

        self.filter_var = tk.StringVar(value=registry.FILTERS[0].label)
        self.p1_var = tk.StringVar(value="0")
        self.p2_var = tk.StringVar(value="0")
        self.status_var = tk.StringVar(value="Open an image to start.")

        self._build_ui()
        self._sync_params()

    def _build_ui(self) -> None:
        self.master.title("Image Processing GUI")
        self.master.geometry("1100x650")

        top = ttk.Frame(self)
        top.pack(fill="x", padx=12, pady=10)

        ttk.Button(top, text="Open Image", command=self._open_image).pack(side="left")
        ttk.Button(top, text="Open Second Image", command=self._open_second_image).pack(side="left", padx=(8, 0))

        ttk.Label(top, text="Filter:").pack(side="left", padx=(16, 6))
        self.filter_box = ttk.Combobox(
            top,
            textvariable=self.filter_var,
            values=[f.label for f in registry.FILTERS],
            state="readonly",
            width=36,
        )
        self.filter_box.pack(side="left")
        self.filter_box.bind("<<ComboboxSelected>>", lambda _e: self._sync_params())

        ttk.Button(top, text="Apply", command=self._apply).pack(side="left", padx=(12, 0))
        ttk.Button(top, text="Save Result", command=self._save).pack(side="left", padx=(8, 0))
        ttk.Button(top, text="Reset", command=self._reset).pack(side="left", padx=(8, 0))

        params = ttk.Frame(self)
        params.pack(fill="x", padx=12)

        self.p1_label = ttk.Label(params, text="Param 1")
        self.p1_label.grid(row=0, column=0, sticky="w")
        self.p1_entry = ttk.Entry(params, textvariable=self.p1_var, width=18)
        self.p1_entry.grid(row=0, column=1, sticky="w", padx=(8, 18))

        self.p2_label = ttk.Label(params, text="Param 2")
        self.p2_label.grid(row=0, column=2, sticky="w")
        self.p2_entry = ttk.Entry(params, textvariable=self.p2_var, width=18)
        self.p2_entry.grid(row=0, column=3, sticky="w", padx=(8, 0))

        imgs = ttk.Frame(self)
        imgs.pack(fill="both", expand=True, padx=12, pady=12)

        self.orig_label = ttk.Label(imgs, text="Original image will appear here", anchor="center")
        self.orig_label.pack(side="left", fill="both", expand=True, padx=(0, 6))

        self.res_label = ttk.Label(imgs, text="Result image will appear here", anchor="center")
        self.res_label.pack(side="left", fill="both", expand=True, padx=(6, 0))

        status = ttk.Frame(self)
        status.pack(fill="x", padx=12, pady=(0, 10))
        ttk.Label(status, textvariable=self.status_var).pack(side="left")

        self.pack(fill="both", expand=True)

    def _open_image(self) -> None:
        path = filedialog.askopenfilename(
            title="Open image",
            filetypes=[("Images", "*.png;*.jpg;*.jpeg;*.bmp;*.gif;*.webp"), ("All files", "*.*")],
        )
        if not path:
            return
        self.original = ops.load_image(path, mode="RGB")
        self.result = None
        self._render()
        self.status_var.set(f"Loaded: {path}")

    def _open_second_image(self) -> None:
        path = filedialog.askopenfilename(
            title="Open second image",
            filetypes=[("Images", "*.png;*.jpg;*.jpeg;*.bmp;*.gif;*.webp"), ("All files", "*.*")],
        )
        if not path:
            return
        self.second = ops.load_image(path, mode="RGB")
        self.status_var.set(f"Second image loaded: {path}")

    def _apply(self) -> None:
        if self.original is None:
            self.status_var.set("No image loaded.")
            return
        spec = self._selected_spec()
        if spec.needs_second_image and self.second is None:
            self.status_var.set("This filter needs a second image. Click 'Open Second Image'.")
            return

        try:
            p1 = float(self.p1_var.get().strip() or "0")
            p2 = float(self.p2_var.get().strip() or "0")
        except ValueError:
            self.status_var.set("Invalid parameter value(s).")
            return

        try:
            self.result = registry.apply_filter(spec.key, self.original, img2=self.second, p1=p1, p2=p2)
        except Exception as e:
            self.status_var.set(str(e))
            return

        self._render()
        self.status_var.set(f"Applied: {spec.label}")

    def _save(self) -> None:
        if self.result is None:
            self.status_var.set("Nothing to save yet.")
            return
        path = filedialog.asksaveasfilename(
            title="Save result",
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg;*.jpeg"), ("BMP", "*.bmp"), ("All files", "*.*")],
        )
        if not path:
            return
        ops.save_image(self.result, path)
        self.status_var.set(f"Saved: {path}")

    def _reset(self) -> None:
        self.result = None
        self._render()
        self.status_var.set("Reset result.")

    def _render(self) -> None:
        if self.original is not None:
            self._orig_tk = ImageTk.PhotoImage(_fit(self.original, (520, 520)))
            self.orig_label.configure(image=self._orig_tk, text="")
        else:
            self.orig_label.configure(image="", text="Original image will appear here")

        shown = self.result if self.result is not None else None
        if shown is not None:
            img = shown.convert("RGB") if shown.mode == "1" else shown
            self._res_tk = ImageTk.PhotoImage(_fit(img, (520, 520)))
            self.res_label.configure(image=self._res_tk, text="")
        else:
            self.res_label.configure(image="", text="Result image will appear here")

    def _selected_spec(self) -> ops.FilterSpec:
        label = self.filter_var.get()
        for s in registry.FILTERS:
            if s.label == label:
                return s
        return registry.FILTERS[0]

    def _sync_params(self) -> None:
        spec = self._selected_spec()
        p1, p2 = PARAMS_BY_FILTER.get(
            spec.key, (ParamConfig("Param 1", "0", False), ParamConfig("Param 2", "0", False))
        )

        self.p1_label.configure(text=p1.label)
        self.p2_label.configure(text=p2.label)

        self.p1_var.set(p1.default)
        self.p2_var.set(p2.default)

        self.p1_entry.configure(state="normal" if p1.enabled else "disabled")
        self.p2_entry.configure(state="normal" if p2.enabled else "disabled")


def _fit(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    out = img.copy()
    out.thumbnail(size, Image.Resampling.LANCZOS)
    return out


def run() -> None:
    root = tk.Tk()
    ImageApp(root)
    root.mainloop()

