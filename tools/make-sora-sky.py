"""Draw Sora's sky wallpaper: the atmosphere of https://soratheme.com/.

    python3 tools/make-sora-sky.py

Writes themes/sora/backgrounds/0-sora-sky.png at 2560x1600: the deep blue-black
page, the site's cyan and purple dawn glows at the top, and a scatter of stars.
Needs Pillow. The same run always draws the same sky.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "themes" / "sora" / "backgrounds" / "0-sora-sky.png"
W, H = 2560, 1600
BASE = (0x0a, 0x0c, 0x12)
CYAN = (0x80, 0xc8, 0xe0)
PURPLE = (0xb0, 0xa0, 0xd8)
SILVER = (0xdc, 0xe4, 0xf0)

# (color, center x, center y, radius x, radius y, strength), in widths/heights.
GLOWS = [(CYAN, 0.50, -0.16, 0.66, 0.66, 0.13), (PURPLE, 0.22, 0.02, 0.47, 0.54, 0.055)]


def sky() -> Image.Image:
    rng = random.Random(7)
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        for x in range(W):
            c = list(BASE)
            for col, cx, cy, rx, ry, s in GLOWS:
                d = math.hypot((x / W - cx) / rx, (y / H - cy) / ry)
                if d < 1:
                    a = s * (1 - d) ** 1.4
                    c = [c[i] + (col[i] - c[i]) * a for i in range(3)]
            # Dithered, so the faint gradient doesn't band.
            n = rng.random()
            px[x, y] = tuple(int(ch + n) for ch in c)
    return img


def stars(img: Image.Image) -> Image.Image:
    rng = random.Random(21)
    scale = 3  # drawn large and scaled down, for round soft dots
    layer = Image.new("RGBA", (W * scale, H * scale))
    draw = ImageDraw.Draw(layer)
    for _ in range(420):
        x, y = rng.random() * W, rng.random() * H
        r = 0.6 + rng.random() ** 3 * 1.6
        alpha = int(255 * (0.12 + rng.random() ** 2 * 0.6))
        color = CYAN if rng.random() < 0.12 else SILVER
        draw.ellipse([(x - r) * scale, (y - r) * scale, (x + r) * scale, (y + r) * scale], fill=color + (alpha,))
    layer = layer.resize((W, H), Image.LANCZOS)
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


if __name__ == "__main__":
    stars(sky()).save(OUT, optimize=True)
    print(OUT)
