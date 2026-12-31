"""Center-crop every PNG/JPG in assets/images/ to 1080x1350 for carousel export.

Original images are left untouched; copies are written to exports/carousel/.
"""
from pathlib import Path
from PIL import Image

SRC_DIR = Path("assets/images")
DST_DIR = Path("exports/carousel")
TARGET_SIZE = (1080, 1350)
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg"}


def center_crop_to_size(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    """Return img center-cropped to `size`.

    If img is smaller than `size` in a dimension, that dimension is taken in full
    and the result is centered on a black canvas so the output is always exactly
    `size`.
    """
    tw, th = size
    w, h = img.size

    left = (w - tw) / 2
    top = (h - th) / 2
    right = (w + tw) / 2
    bottom = (h + th) / 2

    left = max(0, min(w, int(round(left))))
    top = max(0, min(h, int(round(top))))
    right = max(0, min(w, int(round(right))))
    bottom = max(0, min(h, int(round(bottom))))

    cropped = img.crop((left, top, right, bottom))

    if cropped.size == (tw, th):
        return cropped

    canvas = Image.new("RGB", (tw, th), (0, 0, 0))
    canvas.paste(cropped, ((tw - cropped.size[0]) // 2, (th - cropped.size[1]) // 2))
    return canvas


def main() -> None:
    DST_DIR.mkdir(parents=True, exist_ok=True)

    for path in sorted(SRC_DIR.iterdir()):
        if path.suffix.lower() not in IMAGE_EXTENSIONS:
            continue

        with Image.open(path) as img:
            img = img.convert("RGB")
            cropped = center_crop_to_size(img, TARGET_SIZE)

            save_kwargs = {}
            if path.suffix.lower() in {".jpg", ".jpeg"}:
                save_kwargs["quality"] = 95
            cropped.save(DST_DIR / path.name, **save_kwargs)

        print(f"saved {DST_DIR / path.name}")


if __name__ == "__main__":
    main()
