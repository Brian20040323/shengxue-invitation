"""图片增强：锐化 + 可选放大，输出 hd/ 目录供页面引用。"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

IMAGES = Path(__file__).resolve().parent.parent / "frontend" / "public" / "images"
HD = IMAGES / "hd"

SOURCES = [
    "dance-1.png",
    "stage-split-1.png",
    "stage-split-2.png",
    "stage-split-3.png",
    "pure-red-gold.png",
    "pure-fan.png",
    "pure-kick.png",
]

SCALE_STAGE = 2.0  # 舞台/封面照 2× 放大（适配 Retina）
SCALE_PURE = 1.5   # 抠图照适度放大
SHARPNESS = 1.42
CONTRAST = 1.06
WEBP_QUALITY = 92
PNG_QUALITY = 96


def enhance(path: Path, scale: float = 1.0) -> Image.Image:
    im = Image.open(path).convert("RGB")
    if scale > 1.0:
        w, h = im.size
        im = im.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(CONTRAST)
    im = ImageEnhance.Sharpness(im).enhance(SHARPNESS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=125, threshold=2))
    im = ImageEnhance.Brightness(im).enhance(1.02)
    return im


def main() -> None:
    HD.mkdir(exist_ok=True)
    for name in SOURCES:
        src = IMAGES / name
        if not src.exists():
            print(f"skip {name}")
            continue
        scale = SCALE_STAGE if name.startswith(("dance", "stage")) else SCALE_PURE
        out = enhance(src, scale)
        dest_png = HD / name.replace(".png", ".png")
        dest_webp = HD / name.replace(".png", ".webp")
        out.save(dest_png, optimize=True, quality=PNG_QUALITY)
        out.save(dest_webp, quality=WEBP_QUALITY, method=6)
        print(f"{name} -> {out.size[0]}×{out.size[1]}  png+webp")
    print("Done.")


if __name__ == "__main__":
    main()
