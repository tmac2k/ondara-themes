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
  backgrounds/              wallpapers, used in file name order; the one it starts on is 0-0_<name>
  neovim.lua                optional: a LazyVim spec naming a colorscheme plugin
templates/*.tpl             app configs every platform renders from a palette
tools/check.py              validates all of the above
tools/make-*.py             redraw generated wallpapers (make-gradient-backgrounds.py needs Pillow)
tools/export-omarchy.py     write the themes out as Omarchy themes
```

### colors.toml

Flat `key = "value"` lines, compatible with Omarchy's `colors.toml`, plus a
`name` for people and an optional `wallpaper`:

```toml
name = "Rosé Pine"
mode = "light"                # or "dark"
wallpaper = "0-0_0-glow.png"  # optional: the wallpaper it starts on (else the first by name)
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

The wallpaper a theme starts on is named `0-0_` followed by its usual name
(`0-0_tokyo-night-02-pixel-art.jpg`), and `wallpaper` names it. That makes it
the first file by name in every locale, including the C locale's byte order
(where `0-plain.png` would beat a plain `00_` prefix), so Omarchy, which
starts on a theme's first wallpaper by name and shows it as the preview,
starts there too. `tools/check.py` holds every theme to this, and the
`make-*.py` tools redraw such a file under its `0-0_` name.

## Omarchy

Every theme can be used in [Omarchy](https://omarchy.org). Each one goes in
as `ondara-<id>` (`ondara-dracula`, shown as "Ondara Dracula"), except the
themes that share a name with one Omarchy ships. Those go in under a name of
their own, so Ondara's Nord never reads as Omarchy's Nord:

| Theme | In Omarchy | Palette |
| --- | --- | --- |
| `catppuccin` | `ondara-lavender-dusk` | Catppuccin Mocha |
| `catppuccin-latte` | `ondara-lavender-dawn` | Catppuccin Latte |
| `everforest` | `ondara-mossbank` | Everforest, as Omarchy has it |
| `everforest-light` | `ondara-mossbank-light` | Everforest Light |
| `flexoki-light` | `ondara-parchment` | Flexoki Light |
| `gruvbox` | `ondara-ember` | Gruvbox |
| `gruvbox-light` | `ondara-ember-light` | Gruvbox Light |
| `hackerman` | `ondara-mainframe` | Omarchy's Hackerman |
| `kanagawa` | `ondara-ukiyo` | Kanagawa |
| `kanagawa-lotus` | `ondara-ukiyo-day` | Kanagawa Lotus |
| `nord` | `ondara-fjord` | Nord |
| `rose-pine` | `ondara-petal` | Rosé Pine Dawn |
| `tokyo-night` | `ondara-shibuya` | Tokyo Night |
| `tokyo-night-day` | `ondara-shibuya-day` | Tokyo Night Day |
| `white` | `ondara-chalk` | Ondara's own White |

The light and day themes follow their dark sibling's new name, so each pair
stays together. The list lives in `OMARCHY_NAMES` in `tools/export-omarchy.py`.

### Installing them on Omarchy

On the Omarchy machine, in a terminal (it needs `git` and `python3`, nothing
else):

```sh
git clone --depth 1 https://github.com/tmac2k/ondara-themes.git
cd ondara-themes
python3 tools/export-omarchy.py ~/.config/omarchy/themes          # all 33 themes
python3 tools/export-omarchy.py ~/.config/omarchy/themes dracula  # or only some
```

Then pick one in Omarchy's theme menu (**Super + Ctrl + Shift + Space**, or
**Super + Ctrl + T**), where they're listed as "Ondara …", or from the
terminal:

```sh
omarchy-theme-set ondara-neon
```

Each theme starts on its usual Ondara wallpaper; Omarchy's background
switcher (**Super + Ctrl + Space**) steps through the rest.

To update, `git pull` and run the exporter again: it replaces the `ondara-*`
folders it wrote and leaves everything else alone (it stops rather than
overwrite an `ondara-*` folder it didn't write). A folder it wrote under a
theme's old name, such as `ondara-nord` from 0.5.0, is removed when the theme
is exported under its new one. To remove them, switch to
another theme and delete the folders:

```sh
rm -rf ~/.config/omarchy/themes/ondara-*
```

### What's in an exported theme

- `colors.toml` with every key Omarchy's templates use, filled in as Ondara
  fills them, so the theme looks the same in both (Omarchy fills a missing
  key its own way otherwise)
- `backgrounds/`, the theme's wallpapers
- `light.mode` for a light theme, for Omarchy releases from before `mode =`
- `neovim.lua` when the theme has one

## Changing a theme

1. Edit `themes/<id>/colors.toml`, add wallpapers, or change a template.
2. `python3 tools/check.py` (a new starting wallpaper is renamed `0-0_<name>`)
3. Bump `VERSION`, commit, and tag `vX.Y.Z`.
4. In each platform repository, run `scripts/pin-themes.sh X.Y.Z`. It moves
   the submodule to the tag and records the release tarball's SHA-256 in
   `themes.lock`, which the installers check downloads against.

## License

GPL-2.0-or-later, the same as Ondara. Palettes adapted from other projects
(Catppuccin, Gruvbox, Rosé Pine, Everforest, Sora, Omarchy) keep their
authors' credit above.
