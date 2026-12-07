#!/usr/bin/env python3
"""Checks every theme and template in this repository.

Run as: python3 tools/check.py
Standard library only (Python 3.8+), so it runs on stock macOS and Linux.

- Each themes/<id>/ has a colors.toml with a name, a mode, and only valid
  colors (or gradients, for *_border keys), plus at least one wallpaper; an
  optional wallpaper key names the one the theme starts on, which is then the
  only file named 0-0_<name>, so it sorts first in every locale and Omarchy,
  which starts on the first file by name, starts there too.
- Each theme exports to Omarchy (tools/export-omarchy.py) with every key
  Omarchy's templates use.
- Each template uses only the placeholder forms every platform's renderer
  understands ({{ key }} and {{ readable color background ratio }}), and only
  keys from the palette contract in README.md.
"""
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEMES = ROOT / "themes"
TEMPLATES = ROOT / "templates"

ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
HEX = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
GRADIENT_STOP = re.compile(r"^(rgba?\([0-9a-fA-F]{6}([0-9a-fA-F]{2})?\)|0x[0-9a-fA-F]{8}|#?[0-9a-fA-F]{6}|[0-9]+deg)$")
IMAGES = {".png", ".jpg", ".jpeg", ".webp"}

# Keys a theme's colors.toml may set that are not colors.
TEXT_KEYS = {"name", "mode", "wallpaper"}

# The prefix of the wallpaper a theme starts on.
START = "0-0_"

# Every key a resolved palette has (each platform's resolver fills in the ones
# a theme leaves out), plus the variables each renderer adds.
PALETTE = set("""
mode background foreground dark_background darker_background lighter_background
dark_foreground light_foreground bright_foreground
red green yellow blue magenta cyan orange brown
bright_red bright_green bright_yellow bright_blue bright_magenta bright_cyan bright_orange
accent selection muted cursor selection_background selection_foreground
success error warning comment shade dim_background diff_background line_highlight_border
inactive_border bar_text
""".split()) | {f"color{i}" for i in range(16)}
RENDER_VARS = {"theme_name", "theme_type", "transparent", "btop_main_bg"}

errors = []


def error(where, message):
    errors.append(f"{where.relative_to(ROOT)}: {message}")


def parse_toml(path):
    """Flat key = "value" lines, the only form a theme uses."""
    values = {}
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r'^([a-z][a-z0-9_]*)\s*=\s*"([^"]*)"\s*(#.*)?$', line)
        if not m:
            error(path, f"line {n}: expected key = \"value\"")
            continue
        if m[1] in values:
            error(path, f"line {n}: {m[1]} is set twice")
        values[m[1]] = m[2]
    return values


def check_theme(folder):
    if not ID.match(folder.name):
        error(folder, "the folder name must be kebab-case")
    colors = folder / "colors.toml"
    if not colors.is_file():
        error(folder, "no colors.toml")
        return
    values = parse_toml(colors)
    if not values.get("name", "").strip():
        error(colors, "no name")
    if values.get("mode") not in ("dark", "light"):
        error(colors, "mode must be dark or light")
    for key, value in values.items():
        if key in TEXT_KEYS:
            continue
        if key.endswith("_border") and not HEX.match(value):
            if not all(GRADIENT_STOP.match(t) for t in value.split()):
                error(colors, f"{key} is neither a color nor a gradient: {value}")
        elif not HEX.match(value):
            error(colors, f"{key} is not a color: {value}")
    backgrounds = folder / "backgrounds"
    if "wallpaper" in values and not (backgrounds / values["wallpaper"]).is_file():
        error(colors, f"wallpaper {values['wallpaper']} is not in backgrounds/")
    images = [p for p in backgrounds.iterdir() if p.suffix.lower() in IMAGES] if backgrounds.is_dir() else []
    if not images:
        error(folder, "no wallpapers in backgrounds/")
    starts = sorted(p.name for p in images if p.name.startswith(START))
    if "wallpaper" in values and not values["wallpaper"].startswith(START):
        error(colors, f"wallpaper {values['wallpaper']} must be named {START}{values['wallpaper']}")
    for name in starts:
        if name != values.get("wallpaper"):
            error(backgrounds / name, f"only the wallpaper colors.toml names may start with {START}")
    if "wallpaper" in values and images:
        # Byte order (the C locale) is the strictest: if it sorts first here, it does everywhere.
        first = min(p.name.encode() for p in images).decode()
        if first != values["wallpaper"]:
            error(colors, f"wallpaper {values['wallpaper']} does not sort first ({first} does)")
    for p in backgrounds.iterdir() if backgrounds.is_dir() else []:
        if p.is_file() and p.suffix.lower() not in IMAGES:
            error(p, "not an image")
    return values.get("name")


def check_template(path):
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        for expr in re.findall(r"{{([^{}]*)}}", line):
            words = expr.split()
            if len(words) == 1:
                keys = words
            elif len(words) == 4 and words[0] == "readable" and re.match(r"^[0-9]+(\.[0-9]+)?$", words[3]):
                keys = words[1:3]
            else:
                error(path, f"line {n}: {{{{{expr}}}}} is not a shared placeholder form")
                continue
            for key in keys:
                if key not in PALETTE and key not in RENDER_VARS:
                    error(path, f"line {n}: {key} is not in the palette contract")


def main():
    names = {}
    folders = sorted(p for p in THEMES.iterdir() if p.is_dir())
    if not folders:
        error(THEMES, "no themes")
    for folder in folders:
        name = check_theme(folder)
        if name:
            if name in names:
                error(folder, f"same name as {names[name]}: {name}")
            names[name] = folder.name
    spec = importlib.util.spec_from_file_location("export_omarchy", ROOT / "tools" / "export-omarchy.py")
    exporter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(exporter)
    for folder in folders:
        if (folder / "colors.toml").is_file():
            try:
                exporter.colors_toml(folder.name, exporter.parse_toml(folder / "colors.toml"))
            except (ValueError, KeyError) as e:
                error(folder, f"does not export to Omarchy: {e}")
    templates = sorted(TEMPLATES.glob("*.tpl"))
    if not templates:
        error(TEMPLATES, "no templates")
    for path in templates:
        check_template(path)
    version = (ROOT / "VERSION").read_text().strip()
    if not re.match(r"^[0-9]+\.[0-9]+\.[0-9]+$", version):
        error(ROOT / "VERSION", f"not a version: {version}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        print(f"{len(errors)} problem(s)", file=sys.stderr)
        return 1
    print(f"{len(folders)} themes and {len(templates)} templates check out (version {version})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
