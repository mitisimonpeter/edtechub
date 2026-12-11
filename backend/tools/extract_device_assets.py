from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "core" / "static" / "core" / "images"
DESKTOP = Path(r"C:\Users\GEORGE EDTECHHUB HP6\Desktop")


def antialiased_mask(size, draw_fn, scale=3):
    large_size = (size[0] * scale, size[1] * scale)
    mask = Image.new("L", large_size, 0)
    draw = ImageDraw.Draw(mask)

    def scale_points(points):
        return [(x * scale, y * scale) for x, y in points]

    draw_fn(draw, scale, scale_points)
    return mask.resize(size, Image.Resampling.LANCZOS)


def save_cutout(source, box, name, draw_mask):
    image = Image.open(source).convert("RGBA").crop(box)
    mask = antialiased_mask(image.size, draw_mask)
    image.putalpha(mask)
    bbox = image.getbbox()
    if bbox:
        image = image.crop(bbox)
    image.save(OUT / name, optimize=True)
    print(f"{name}: {image.size}")


def laptop_mask(draw, scale, scale_points):
    points = [
        (8, 18),
        (588, 51),
        (619, 398),
        (639, 438),
        (621, 505),
        (22, 504),
        (0, 474),
        (0, 46),
    ]
    draw.polygon(scale_points(points), fill=255)


def tablet_mask(draw, scale, scale_points):
    draw.rounded_rectangle(
        (4 * scale, 0, 267 * scale, 394 * scale),
        radius=26 * scale,
        fill=255,
    )


def phone_mask(draw, scale, scale_points):
    draw.rounded_rectangle(
        (5 * scale, 0, 280 * scale, 530 * scale),
        radius=48 * scale,
        fill=255,
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    poster = DESKTOP / "login.png"
    pc_poster = DESKTOP / "login Pc.png"

    save_cutout(
        poster,
        (22, 252, 662, 780),
        "classmonitor-laptop-cutout.png",
        laptop_mask,
    )
    save_cutout(
        pc_poster,
        (350, 455, 621, 849),
        "classmonitor-tablet-cutout.png",
        tablet_mask,
    )
    save_cutout(
        poster,
        (684, 342, 968, 872),
        "classmonitor-phone-cutout.png",
        phone_mask,
    )


if __name__ == "__main__":
    main()
