"""从 AI 海报提纯舞者照片：裁切 + rembg 去背景。"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageEnhance

try:
    from rembg import remove

    HAS_REMBG = True
except ImportError:
    HAS_REMBG = False

IMAGES = Path(__file__).resolve().parent.parent / "frontend" / "public" / "images"
PAPER = (243, 239, 228)

POSTER_CROPS = {
    "poster-red-gold.png": (45, 230, 530, 720),
    "poster-fan.png": (40, 220, 535, 710),
    "poster-green.png": (35, 210, 540, 700),
    "poster-kick.png": (55, 250, 520, 730),
}


def crop_poster(src: str, box: tuple, dest: str) -> None:
    im = Image.open(IMAGES / src).convert("RGB")
    cropped = im.crop(box)
    cropped = ImageEnhance.Color(cropped).enhance(0.88)
    cropped = ImageEnhance.Contrast(cropped).enhance(1.06)
    cropped.save(IMAGES / dest, optimize=True, quality=92)
    print(f"  crop {src} -> {dest}")


def purify_poster(src: str, box: tuple, dest: str) -> None:
    if not HAS_REMBG:
        print(f"  skip {dest} (pip install rembg)")
        return
    im = Image.open(IMAGES / src)
    cropped = im.crop(box)
    result = remove(cropped)
    bg = Image.new("RGBA", result.size, (*PAPER, 255))
    bg.paste(result, mask=result.split()[3])
    bg.convert("RGB").save(IMAGES / dest, quality=92)
    print(f"  pure {src} -> {dest}")


def split_collage() -> None:
    im = Image.open(IMAGES / "dance-collage.png").convert("RGB")
    w, h = im.size
    step = h // 3
    for i, name in enumerate(["stage-split-1.png", "stage-split-2.png", "stage-split-3.png"]):
        panel = im.crop((0, i * step, w, (i + 1) * step if i < 2 else h))
        panel.save(IMAGES / name, optimize=True, quality=92)
        print(f"  split panel {i + 1} -> {name}")


def main() -> None:
    print("Extracting photos…")
    for src, box in POSTER_CROPS.items():
        crop_poster(src, box, f"clean-{src.replace('poster-', '')}")
        purify_poster(src, box, f"pure-{src.replace('poster-', '')}")
    split_collage()
    print("Done.")


if __name__ == "__main__":
    main()
