from __future__ import annotations

import io
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image

from . import ops, registry


@dataclass(frozen=True)
class ParamInfo:
    label: str
    default: str
    enabled: bool


PARAM_INFO_BY_FILTER: dict[str, tuple[ParamInfo, ParamInfo]] = {
    "floyd": (ParamInfo("Param 1", "0", False), ParamInfo("Param 2", "0", False)),
    "gray": (ParamInfo("Param 1", "0", False), ParamInfo("Param 2", "0", False)),
    "brighten": (ParamInfo("Delta (0-255)", "80", True), ParamInfo("Param 2", "0", False)),
    "darken": (ParamInfo("Delta (0-255)", "50", True), ParamInfo("Param 2", "0", False)),
    "complement": (ParamInfo("Param 1", "0", False), ParamInfo("Param 2", "0", False)),
    "solarize_below": (ParamInfo("Threshold (0-255)", "100", True), ParamInfo("Param 2", "0", False)),
    "solarize_above": (ParamInfo("Threshold (0-255)", "100", True), ParamInfo("Param 2", "0", False)),
    "otsu": (ParamInfo("Param 1", "0", False), ParamInfo("Param 2", "0", False)),
    "median": (ParamInfo("Kernel Size (odd)", "3", True), ParamInfo("Param 2", "0", False)),
    "min": (ParamInfo("Kernel Size (odd)", "3", True), ParamInfo("Param 2", "0", False)),
    "max": (ParamInfo("Kernel Size (odd)", "3", True), ParamInfo("Param 2", "0", False)),
    "mean": (ParamInfo("Kernel Size (odd)", "5", True), ParamInfo("Param 2", "0", False)),
    "gaussian": (ParamInfo("Radius", "1.5", True), ParamInfo("Param 2", "0", False)),
    "salt_pepper": (ParamInfo("Amount (0-1)", "0.05", True), ParamInfo("Salt Ratio (0-1)", "0.5", True)),
    "add": (ParamInfo("Param 1", "0", False), ParamInfo("Param 2", "0", False)),
    "subtract": (ParamInfo("Param 1", "0", False), ParamInfo("Param 2", "0", False)),
    "diff": (ParamInfo("Param 1", "0", False), ParamInfo("Param 2", "0", False)),
    "dilate": (ParamInfo("Kernel Size (odd)", "5", True), ParamInfo("Param 2", "0", False)),
    "erode": (ParamInfo("Kernel Size (odd)", "5", True), ParamInfo("Param 2", "0", False)),
    "open": (ParamInfo("Kernel Size (odd)", "5", True), ParamInfo("Param 2", "0", False)),
    "close": (ParamInfo("Kernel Size (odd)", "5", True), ParamInfo("Param 2", "0", False)),
    "bonus_sepia": (ParamInfo("Intensity (0-1)", "0.85", True), ParamInfo("Param 2", "0", False)),
    "bonus_vignette": (ParamInfo("Strength (0-1)", "0.6", True), ParamInfo("Param 2", "0", False)),
    "bonus_pixelate": (ParamInfo("Block Size (px)", "12", True), ParamInfo("Param 2", "0", False)),
    "bonus_sketch": (ParamInfo("Blur Radius", "6", True), ParamInfo("Param 2", "0", False)),
    "bonus_glitch": (ParamInfo("Shift (px)", "8", True), ParamInfo("Param 2", "0", False)),
}


def create_app(*, web_dir: str) -> FastAPI:
    web_root = Path(web_dir)
    static_dir = web_root / "static"
    index_path = web_root / "index.html"

    app = FastAPI()
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    @app.get("/")
    def index() -> FileResponse:
        if not index_path.exists():
            raise HTTPException(status_code=500, detail="index.html not found")
        return FileResponse(str(index_path), media_type="text/html")

    @app.get("/api/health")
    def health() -> dict[str, bool]:
        return {"ok": True}

    @app.get("/api/filters")
    def filters() -> list[dict[str, object]]:
        out: list[dict[str, object]] = []
        for spec in registry.FILTERS:
            p1, p2 = PARAM_INFO_BY_FILTER.get(
                spec.key, (ParamInfo("Param 1", "0", False), ParamInfo("Param 2", "0", False))
            )
            out.append(
                {
                    "key": spec.key,
                    "label": spec.label,
                    "needsSecondImage": spec.needs_second_image,
                    "p1": asdict(p1),
                    "p2": asdict(p2),
                }
            )
        return out

    @app.post("/api/apply")
    async def apply(
        filterKey: str = Form(...),
        p1: float = Form(0.0),
        p2: float = Form(0.0),
        image: UploadFile = File(...),
        image2: Optional[UploadFile] = File(None),
    ) -> Response:
        key = (filterKey or "").strip()
        if not key:
            raise HTTPException(status_code=400, detail="Missing filterKey")

        spec = next((s for s in registry.FILTERS if s.key == key), None)
        if spec is None:
            raise HTTPException(status_code=400, detail=f"Unknown filter: {key}")

        img1 = await _read_image(image)
        img2_pil: Optional[Image.Image] = None
        if spec.needs_second_image:
            if image2 is None:
                raise HTTPException(status_code=400, detail="This filter needs image2")
            img2_pil = await _read_image(image2)

        try:
            result = registry.apply_filter(key, img1, img2=img2_pil, p1=p1, p2=p2)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

        buf = io.BytesIO()
        out_img = result.convert("L") if result.mode == "1" else result
        out_img.save(buf, format="PNG")
        return Response(content=buf.getvalue(), media_type="image/png")

    return app


async def _read_image(f: UploadFile) -> Image.Image:
    try:
        data = await f.read()
        img = Image.open(io.BytesIO(data))
        img.load()
        return img
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid image upload")


app = create_app(web_dir=str(Path(__file__).resolve().parents[1] / "web"))
