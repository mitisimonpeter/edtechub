from collections import deque
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / "core" / "static" / "core" / "images"


def is_background(pixel):
    r, g, b, a = pixel
    return a > 0 and r > 242 and g > 242 and b > 242


def remove_outer_background(source, target):
    img = Image.open(source).convert("RGBA")
    w, h = img.size
    pixels = img.load()
    queue = deque()
    seen = set()

    for x in range(w):
        queue.append((x, 0))
        queue.append((x, h - 1))
    for y in range(h):
        queue.append((0, y))
        queue.append((w - 1, y))

    while queue:
        x, y = queue.popleft()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h):
            continue
        seen.add((x, y))
        if not is_background(pixels[x, y]):
            continue

        pixels[x, y] = (255, 255, 255, 0)
        queue.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))

    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    img.save(target, optimize=True)
    print(f"{target.name}: {img.size}")


def main():
    remove_outer_background(
        IMAGES / "edtech-hub-logo.png",
        IMAGES / "edtech-hub-logo-mark.png",
    )


if __name__ == "__main__":
    main()
