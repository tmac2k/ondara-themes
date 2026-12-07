#!/usr/bin/env python3
"""Exports the themes as Omarchy themes.

    python3 tools/export-omarchy.py <folder> [<id> ...]
    python3 tools/export-omarchy.py ~/.config/omarchy/themes      every theme, straight into Omarchy
    python3 tools/export-omarchy.py --renames                     print "old new" for each renamed theme

Standard library only. Each theme becomes <folder>/ondara-<name>/, where
<name> is its id ("Ondara Dracula" in Omarchy's picker), except for a theme
whose name Omarchy ships a theme of too: that one goes in under its own
Omarchy name (OMARCHY_NAMES below), so Ondara's Nord is "Ondara Fjord" and
never reads as Omarchy's Nord. An <id> argument may be either name. The folder
holds:

  colors.toml   every key Omarchy's templates use, filled in the way Ondara
                fills them, so a theme looks the same in Omarchy as in Ondara
                (Omarchy fills a missing key its own way: a theme without
                lighter_background would get its background there)
  light.mode    for a light theme, for Omarchy releases older than mode =
  backgrounds/  the wallpapers; the one a theme starts on is named 0-0_<name>,
                so it sorts first and Omarchy starts there and shows it as the
                theme's preview
  neovim.lua    when the theme has one (Omarchy uses it from a theme folder
                written here, but drops it from a theme installed from git)

A folder that is already there is replaced only if this tool wrote it (it
holds a .ondara-export file); anything else stops the export. A folder this
tool wrote under a theme's old name (ondara-nord, before the rename) is
removed when that theme is exported under its new one.
"""
import math
import os
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
THEMES = ROOT / "themes"
PREFIX = "ondara-"
MARKER = ".ondara-export"

# The keys an Omarchy colors.toml holds (as in Omarchy's own themes), plus
# selection_foreground, which Omarchy would otherwise make bright_foreground.
OMARCHY_KEYS = """
accent selection selection_foreground muted
background dark_background darker_background lighter_background
foreground dark_foreground light_foreground bright_foreground
red yellow orange green cyan blue magenta brown
bright_red bright_yellow bright_green bright_cyan bright_blue bright_magenta
""".split()

# Themes that share a name with one of Omarchy's own, and the name each goes
# in under there instead. A light or day sibling follows its dark theme, so
# the pair stays recognisable. The palette each is based on is in README.md.
OMARCHY_NAMES = {
    "catppuccin": "lavender-dusk",
    "catppuccin-latte": "lavender-dawn",
    "everforest": "mossbank",
    "everforest-light": "mossbank-light",
    "flexoki-light": "parchment",
    "gruvbox": "ember",
    "gruvbox-light": "ember-light",
    "hackerman": "mainframe",
    "kanagawa": "ukiyo",
    "kanagawa-lotus": "ukiyo-day",
    "nord": "fjord",
    "rose-pine": "petal",
    "tokyo-night": "shibuya",
    "tokyo-night-day": "shibuya-day",
    "white": "chalk",
}

HEX = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")


def omarchy_name(theme_id):
    """The name a theme goes in under in Omarchy, without the ondara- prefix."""
    return OMARCHY_NAMES.get(theme_id, theme_id)


def title(name):
    """A folder name as Omarchy's picker shows it: fjord-day is Fjord Day."""
    return " ".join(w.capitalize() for w in name.split("-"))


def parse_toml(path):
    """Flat key = "value" lines, the only form a theme uses."""
    text = path.read_text(encoding="utf-8")
    return dict(re.findall(r'(?m)^\s*([a-z][a-z0-9_]*)\s*=\s*"([^"]*)"', text))


def hex6(value):
    """"#rgb", "#rrggbb" or "#rrggbbaa" as "#rrggbb", or None."""
    m = HEX.match(value.strip())
    if not m:
        return None
    h = m[1]
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h[:6].lower()


def mix(a, b, t):
    """a moved t of the way toward b, rounding halves up as JavaScript does."""
    x, y = (int(a[i:i + 2], 16) for i in (1, 3, 5)), (int(b[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{max(0, min(255, math.floor(p + (q - p) * t + 0.5))):02x}" for p, q in zip(x, y))


def luminance(color):
    def lin(v):
        s = v / 255
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def palette(values):
    """A theme's colors with everything it leaves out filled in, the same way
    Ondara's platforms do (fillPalette in ondara-gnome, palette.awk in ondara-macos)."""
    bg = hex6(values.get("background", "")) or ""
    fg = hex6(values.get("foreground", "")) or ""
    mode = values.get("mode")
    if mode not in ("dark", "light"):
        mode = "light" if bg and luminance(bg) > 0.5 else "dark"
    bg = bg or ("#f5f5f5" if mode == "light" else "#1a1a1a")
    fg = fg or ("#303030" if mode == "light" else "#d0d0d0")
    toward = "#000000" if mode == "light" else "#ffffff"

    p = {"background": bg, "foreground": fg}
    for key, value in values.items():
        if key not in ("mode", "hyprland_active_border", "hyprland_inactive_border") and hex6(value):
            p[key] = hex6(value)
    p["background"], p["foreground"] = bg, fg

    def fill(key, value):
        p.setdefault(key, value)

    fill("dark_background", mix(bg, "#000000", 0.2))
    fill("darker_background", mix(bg, "#000000", 0.4))
    fill("lighter_background", mix(bg, fg, 0.08))
    fill("dark_foreground", mix(fg, bg, 0.4))
    fill("light_foreground", mix(fg, toward, 0.15))
    fill("bright_foreground", mix(fg, toward, 0.3))
    hues = ["red", "green", "yellow", "blue", "magenta", "cyan"]
    defaults = ["#e06c75", "#98c379", "#e5c07b", "#61afef", "#c678dd", "#56b6c2"]
    for i, key in enumerate(hues):
        fill(key, p.get(f"color{i + 1}", defaults[i]))
        fill(f"bright_{key}", p.get(f"color{i + 9}", mix(p[key], toward, 0.15)))
    fill("orange", mix(p["red"], p["yellow"], 0.5))
    # Ondara has no rule for brown; this is Omarchy's.
    fill("brown", mix(p["orange"], "#000000", 0.5))
    fill("accent", p["blue"])
    fill("selection", mix(bg, fg, 0.2))
    fill("muted", mix(bg, fg, 0.35))
    fill("inactive_border", p["lighter_background"])
    fill("selection_foreground", p["foreground"])
    return mode, p


def hypr_color(color):
    return f"rgba({color[1:]}ff)"


def colors_toml(theme_id, values):
    mode, p = palette(values)
    name = values.get("name", theme_id)
    shown = title(omarchy_name(theme_id))
    first = (f"# Ondara {shown}: Ondara's {name} theme" if theme_id in OMARCHY_NAMES
             else f"# Ondara's {name} theme")
    lines = [
        f"{first}, from ondara-themes {version()}",
        "# (tools/export-omarchy.py). Edit the theme there, not here.",
        f'mode = "{mode}"',
        "",
    ]
    for key in OMARCHY_KEYS:
        if not HEX.match(p[key]):
            raise ValueError(f"{theme_id}: {key} is not a color: {p[key]}")
        lines.append(f'{key} = "{p[key]}"')
    lines.append("")
    border = values.get("hyprland_active_border", "").strip()
    if border:
        lines.append(f'hyprland_active_border = "{border}"')
    lines.append(f'hyprland_inactive_border = "{hypr_color(p["inactive_border"])}"')
    return mode, "\n".join(lines) + "\n"


def version():
    return (ROOT / "VERSION").read_text().strip()


def export(theme_id, out):
    folder = THEMES / theme_id
    values = parse_toml(folder / "colors.toml")
    mode, text = colors_toml(theme_id, values)
    dest = out / f"{PREFIX}{omarchy_name(theme_id)}"
    if dest.exists() and not (dest / MARKER).is_file():
        raise SystemExit(f"{dest} is there and was not written by this tool; move it away first")
    tmp = out / f".{dest.name}.tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    (tmp / "colors.toml").write_text(text, encoding="utf-8")
    if mode == "light":
        (tmp / "light.mode").write_text("")
    if (folder / "neovim.lua").is_file():
        shutil.copy2(folder / "neovim.lua", tmp / "neovim.lua")
    shutil.copytree(folder / "backgrounds", tmp / "backgrounds",
                    ignore=shutil.ignore_patterns(".*"))
    (tmp / MARKER).write_text(f"ondara-themes {version()}\n")
    if dest.exists():
        shutil.rmtree(dest)
    os.replace(tmp, dest)
    old = out / f"{PREFIX}{theme_id}"
    if old != dest and (old / MARKER).is_file():
        shutil.rmtree(old)
    return dest


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    if argv[0] == "--renames":
        for theme_id, name in sorted(OMARCHY_NAMES.items()):
            print(f"{PREFIX}{theme_id} {PREFIX}{name}")
        return 0
    out = Path(argv[0]).expanduser()
    by_name = {name: theme_id for theme_id, name in OMARCHY_NAMES.items()}
    ids = list(dict.fromkeys(by_name.get(i, i) for i in argv[1:]))
    ids = ids or sorted(p.name for p in THEMES.iterdir() if (p / "colors.toml").is_file())
    unknown = [i for i in ids if not (THEMES / i / "colors.toml").is_file()]
    if unknown:
        print(f"no such theme: {' '.join(unknown)}", file=sys.stderr)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    for theme_id in ids:
        print(export(theme_id, out))
    print(f"Exported {len(ids)} theme(s) to {out}; in Omarchy: omarchy-theme-set ondara-<name>", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
