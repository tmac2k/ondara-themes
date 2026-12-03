# ondara-themes

The themes Ondara ships on every platform: one palette, one set of wallpapers
and one set of app templates per theme, kept in one place.

- [ondara-gnome](https://github.com/tmac2k/ondara-gnome) — Ondara for GNOME Shell
- [ondara-macos](https://github.com/tmac2k/ondara-macos) — Ondara for macOS

Both platforms include this repository as a git submodule at `themes/`, pinned
to a tagged release. Their installers download that same release when the
submodule isn't there (a curl install or a source tarball).

## Themes

| Folder | Name | Mode | |
| --- | --- | --- | --- |
| `neon` | Neon | dark | black, with violet running to cyan, and neon city wallpapers. The default |
| `catppuccin` | Catppuccin | dark | Catppuccin Mocha |
| `catppuccin-latte` | Catppuccin Latte | light | Catppuccin's light flavor |
| `gruvbox` | Gruvbox | dark | |
| `rose-pine` | Rosé Pine | light | Rosé Pine Dawn |
| `sora` | Sora | dark | the sky before dawn: deep blue-black, cool silver and an ethereal cyan, from [Sora](https://soratheme.com/) |
| `night-shift` | Night Shift | dark | dark teal on teal-black, with cinematic teal wallpapers |
| `solaris-dark` | Solaris - Dark | dark | the purple CDE desktop of Sun's Solaris workstations |
| `solaris-light` | Solaris - Light | light | its daytime twin: Rosé Pine Dawn's paper and ink, with its purple as the accent |
| `everforest` | Everforest | dark | Omarchy's forest-green palette, on a plain backdrop |
| `white` | White | light | Braun-style off-white and black ink with one signal orange |
| `dark` | Dark | dark | monochrome grays, with system blue only as the accent |
| `hackerman` | Hackerman | dark | Omarchy's green-on-navy terminal palette, with the teal wallpapers |
| `ayu-mirage` | Ayu Mirage | dark | |
| `dracula` | Dracula | dark | |
| `everforest-light` | Everforest Light | light | |
| `flexoki-light` | Flexoki Light | light | |
| `github-dark` | GitHub Dark | dark | |
| `github-light` | GitHub Light | light | |
| `gruvbox-light` | Gruvbox Light | light | |
| `kanagawa` | Kanagawa | dark | |
| `kanagawa-lotus` | Kanagawa Lotus | light | |
| `monokai-pro` | Monokai Pro | dark | |
| `night-owl` | Night Owl | dark | |
| `nightfox` | Nightfox | dark | |
| `nord` | Nord | dark | |
| `one-dark` | One Dark | dark | |
| `one-light` | One Light | light | |
| `palenight` | Material Palenight | dark | |
| `solarized-dark` | Solarized Dark | dark | |
| `solarized-light` | Solarized Light | light | |
| `tokyo-night` | Tokyo Night | dark | |
| `tokyo-night-day` | Tokyo Night Day | light | |

## Layout

```
VERSION                     this release (also the git tag, vX.Y.Z)
themes/<id>/
  colors.toml               the palette: the single source of truth
  backgrounds/              wallpapers, used in file name order
  neovim.lua                optional: a LazyVim spec naming a colorscheme plugin
templates/*.tpl             app configs every platform renders from a palette
tools/check.py              validates all of the above
tools/make-*.py             redraw generated wallpapers (make-gradient-backgrounds.py needs Pillow)
```

### colors.toml

Flat `key = "value"` lines, compatible with Omarchy's `colors.toml`, plus a
`name` for people and an optional `wallpaper`:

```toml
name = "Rosé Pine"
mode = "light"                # or "dark"
wallpaper = "0-glow.png"      # optional: the wallpaper it starts on (else the first by name)
accent = "#d7827e"
background = "#faf4ed"        # also dark_background, darker_background, lighter_background
foreground = "#575279"        # also dark_foreground, light_foreground, bright_foreground
red = "#b4637a"               # green yellow blue magenta cyan orange brown, and bright_ versions
hyprland_active_border = "rgba(907aa9ff) rgba(c4a7e7ff) 45deg"   # optional border gradient
```

A theme sets as much as it wants. Each platform's palette resolver fills in
the rest the same way (blends of the background and foreground, One Dark hues
when a theme has none, ANSI `color0`–`color15` from the hues), so a minimal
theme still renders.

### Templates

Shared templates: `ghostty.conf`, `btop.theme`, `vim-colors.vim`,
`neovim-colors.lua`, `vscode-theme.json`, and `starship-palette.toml` (the
prompt's colors, which each platform puts under `[palettes.ondara]` of its
own Starship layout).

So that every platform's renderer can fill them, a shared template uses only
two placeholder forms:

| Placeholder | Becomes |
| --- | --- |
| `{{ key }}` | the palette's value for `key` |
| `{{ readable color background 4.5 }}` | `color`, nudged toward black or white just far enough to reach that WCAG contrast against `background` |

The keys are the resolved palette (see `PALETTE` in `tools/check.py`) and
these render variables, which each platform supplies:

| Variable | |
| --- | --- |
| `theme_name` | the theme's name |
| `theme_type`, `mode` | `dark` or `light` |
| `transparent` | `1` when editors leave the background to the terminal by default, else `0` |
| `btop_main_bg` | empty to let the terminal's background show through btop, else a color |

Templates for things only one platform has (the GNOME Shell menu, OmniWM's
borders, the macOS launcher) live in that platform's repository.

## Changing a theme

1. Edit `themes/<id>/colors.toml`, add wallpapers, or change a template.
2. `python3 tools/check.py`
3. Bump `VERSION`, commit, and tag `vX.Y.Z`.
4. In each platform repository, run `scripts/pin-themes.sh X.Y.Z`. It moves
   the submodule to the tag and records the release tarball's SHA-256 in
   `themes.lock`, which the installers check downloads against.

## License

GPL-2.0-or-later, the same as Ondara. Palettes adapted from other projects
(Catppuccin, Gruvbox, Rosé Pine, Everforest, Sora, Omarchy) keep their
authors' credit above.
