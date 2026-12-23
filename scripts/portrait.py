"""Turn private/profile.jpg into the dot portraits in profile_app/portrait.py.

Run with: uv run --with pillow python scripts/portrait.py
"""

from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
PHOTO = ROOT / "private" / "profile.jpg"
OUTPUT = ROOT / "profile_app" / "portrait.py"
# Bits of the dots in a braille character, by row, left dot first.
BITS = ((1, 8), (2, 16), (4, 32), (64, 128))
# Columns, rows, and the part of the photo shown (left, top, right, bottom, from 0 to 1).
# Small portraits are cropped closer so that the face keeps enough dots.
SIZES = {
    "FULL": (140, 87, (0, 0, 1, 1)),
    "HUGE": (84, 52, (0.03, 0.03, 0.97, 0.97)),
    "LARGE": (54, 34, (0.10, 0.06, 0.90, 0.87)),
    "MEDIUM": (38, 24, (0.13, 0.07, 0.87, 0.82)),
    "SMALL": (27, 17, (0.15, 0.07, 0.85, 0.78)),
}
BLACK, WHITE = 18, 215  # Photo brightness that becomes no dots and all dots.


def draw(columns: int, rows: int, crop: tuple[float, float, float, float]) -> str:
    photo = Image.open(PHOTO).convert("L")
    w, h = photo.size
    box = (round(crop[0] * w), round(crop[1] * h), round(crop[2] * w), round(crop[3] * h))
    width, height = columns * 2, rows * 4
    image = photo.crop(box).resize((width, height), Image.Resampling.BOX)
    # Two passes: one lifts the features of the face, one sharpens their edges.
    image = image.filter(ImageFilter.UnsharpMask(radius=width / 18, percent=40, threshold=0))
    image = image.filter(ImageFilter.UnsharpMask(radius=1, percent=90, threshold=0))
    image = image.point(
        [round(255 * min(1, max(0, (v - BLACK) / (WHITE - BLACK)))) for v in range(256)]
    )
    dots = image.convert("1", dither=Image.Dither.FLOYDSTEINBERG).load()
    return "\n".join(
        "".join(
            chr(
                0x2800
                + sum(
                    bit
                    for dy, pair in enumerate(BITS)
                    for dx, bit in enumerate(pair)
                    if dots[x * 2 + dx, y * 4 + dy]
                )
            )
            for x in range(columns)
        )
        for y in range(rows)
    )


def main() -> None:
    parts = ['"""Dot portraits. Made by scripts/portrait.py; do not edit by hand."""\n']
    for name, (columns, rows, crop) in SIZES.items():
        parts.append(f'\n{name} = """\\\n{draw(columns, rows, crop)}"""\n')
    OUTPUT.write_text("".join(parts), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
