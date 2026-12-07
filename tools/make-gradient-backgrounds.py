"""Render the plain and gradient wallpapers for bundled themes.

    python3 tools/make-gradient-backgrounds.py <id> [<id> ...]

Reads each theme's colors from themes/<id>/colors.toml and writes
themes/<id>/backgrounds/0-plain.png, 1-glow.png, 2-horizon.png, 3-drift.png and
4-sweep.png at 480x300. The desktop scales them up, which keeps soft gradients smooth
and the files small.
"""
import math
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
W, H = 480, 300


def target(out, name):
    """Where to write a wallpaper: the one a theme starts on is named 0-0_<name>
    (so it sorts first everywhere, Omarchy included), and is redrawn under that name."""
    start = Path(out) / f"0-0_{name}"
    return start if start.exists() else Path(out) / name


def colors(theme_id: str) -> dict[str, str]:
    """A theme's colors.toml: flat key = "value" lines."""
    text = (ROOT / "themes" / theme_id / "colors.toml").read_text()
    return dict(re.findall(r'(?m)^\s*([a-z][a-z0-9_]*)\s*=\s*"([^"]*)"', text))


def rgb(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def render(base, blobs, linear=None) -> Image.Image:
    """base color, blobs [(color, cx, cy, radius, strength)] in 0..1 units."""
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        for x in range(W):
            u, v = x / W, y / H
            c = list(base)
            if linear:
                a, b = linear
                t = min(1.0, max(0.0, (u * 0.6 + v * 0.4)))
                c = [a[i] + (b[i] - a[i]) * t for i in range(3)]
            for col, cx, cy, r, s in blobs:
                d2 = ((u - cx) * W / H) ** 2 + (v - cy) ** 2
                w = s * math.exp(-d2 / (2 * (r * 0.5) ** 2))
                c = [c[i] + (col[i] - c[i]) * w for i in range(3)]
            px[x, y] = tuple(int(round(ch)) for ch in c)
    return img


def make(theme_id: str, v: dict[str, str]) -> None:
    light = v.get("mode") == "light"
    bg = rgb(v["background"])
    deep = rgb(v.get("dark_background", v["background"]))
    acc, mag, cyan = rgb(v["accent"]), rgb(v["magenta"]), rgb(v["cyan"])
    warm = rgb(v["orange"])
    s = 0.4 if light else 0.5
    out = ROOT / "themes" / theme_id / "backgrounds"
    out.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (W, H), bg).save(target(out, "0-plain.png"), optimize=True)
    render(deep, [(acc, 0.15, 0.12, 0.9, s), (mag, 0.88, 0.95, 0.9, s)]).save(target(out, "1-glow.png"), optimize=True)
    render(deep, [(acc, 0.5, 1.1, 1.2, s + 0.1)]).save(target(out, "2-horizon.png"), optimize=True)
    render(bg, [(warm, 0.25, 0.72, 0.8, s * 0.8), (cyan, 0.85, 0.15, 0.8, s * 0.8),
                (mag, 0.62, 0.58, 0.6, s * 0.6)]).save(target(out, "3-drift.png"), optimize=True)
    render(bg, [(cyan, 0.0, 0.0, 1.0, s * 0.45)], linear=(deep, tuple(
        deep[i] + (acc[i] - deep[i]) * (0.35 if light else 0.4) for i in range(3)))).save(target(out, "4-sweep.png"), optimize=True)


if __name__ == "__main__":
    for tid in sys.argv[1:]:
        make(tid, colors(tid))
        print("wrote", tid)
