# Tokamak Theme for KDE Plasma 6

A complete **KDE Plasma 6** theme suite modeled directly on the [Tokamak Design specification](https://nicco.love/tokamak/design/).

## Included Components

| Component | Variants | Destination |
| --- | --- | --- |
| **Global Themes** (`Plasma/LookAndFeel`) | `org.tokamak.light`, `org.tokamak.dark` | `~/.local/share/plasma/look-and-feel/` |
| **Plasma Styles** (`desktoptheme`) | `tokamak-light`, `tokamak-dark`, `tokamak-adaptive` | `~/.local/share/plasma/desktoptheme/` |
| **Color Schemes** (`.colors`) | `TokamakLight`, `TokamakDark` | `~/.local/share/color-schemes/` |
| **Window Decorations** (Aurorae) | `TokamakLight`, `TokamakDark` | `~/.local/share/aurorae/themes/` |

`tokamak-adaptive` omits an embedded `colors` file and uses `ColorScheme-*` CSS classes throughout its SVGs so Plasma 6 automatically tints panels, popups, active controls, and highlights to match your active color scheme and **Accent color from wallpaper**.

## Quick Install

```bash
chmod +x install.sh
./install.sh                # Install all components
./install.sh --apply-light  # Install & apply Tokamak Light
./install.sh --apply-dark   # Install & apply Tokamak Dark
./install.sh --uninstall    # Remove installed files
```

> Uses real file copies rather than symlinks, as required by Plasma 6's `KPackage` loader.

## How Tokamak's Design Maps to Plasma 6

- **Pastel** (`widgets/background.svg`, `Colors:Window`, `Colors:View`): Solid, opaque surfaces tinted subtly cool (`#f6f8fc` Light / `#1c1823` Dark) with high ink contrast (`#0f1520` / `#e7ebf2`) and clean `12px` corners.
- **Wells** (`widgets/lineedit.svg`, `widgets/frame.svg`, slider grooves): Recessed surfaces one step deeper (`#eaf0f7` / `#131019`) with `1px` hairlines and soft inner top shadows.
- **Frost** (`dialogs/background.svg`, `widgets/panel-background.svg`, `widgets/tooltip.svg`, `plasmarc`): `90%` opaque tinted surfaces paired with rounded blur masks and KWin `[ContrastEffect]` saturation/intensity/contrast boosting, plus `solid/` and `opaque/` fallbacks when blur or compositing is disabled. Also supports Plasma 6 floating panels (`floating-center` + `floating-hint-*`).
- **Glaze** (`widgets/button.svg`, `widgets/viewitem.svg`, `widgets/tasks.svg`, `widgets/menubaritem.svg`): Rounded interactive plates with specular `1px` top rims, subtle tinted hover states, distinct focus/pressed states, and crisp accent-filled primary/selected states (`#3d89e5` Light / `#7349e7` Dark).
- **Window Decorations** (`aurorae/TokamakLight`, `aurorae/TokamakDark`): `12px` rounded frames, Frost active header tint, soft ambient shadow padding, blur masks, and flat `1px` round-end chevron controls (`v` minimize, `^` maximize, `×` close).
- **Iconography** (`widgets/arrows.svg`, `widgets/configuration-icons.svg`, `widgets/busywidget.svg`): `1px` round-end pixel-grid symbolic icons and a concentric plasma-ring spinner using Tokamak's `--cool` / `--hot` palette.

## Notes on Upstream Limitations

Standard Plasma 6 SVG themes cannot implement the parts of Tokamak that depend on upstream patches to **KWin**, **Union**, and **Qt**:

- **Live pointer-tracked radial lighting** on Glaze buttons and menu items (approximated here with static directional rim highlights and distinct hover/focus/pressed SVG plates).
- **Veil localized desaturation/blur halos** around tooltips, KRunner, or modal dialogs (KWin provides full-surface blur behind Frost dialogs/panels, and you can pair with KWin's *Dialog Parent* effect for modal dimming).
- **Critically damped spring arcs & directional view transitions** (configured in KWin/Qt rather than Plasma Style SVG packages).

## Regenerating Assets

All 122 SVGs, `.colors`, `.json`, and Aurorae configs are generated reproducibly by:

```bash
python3 scripts/generate_theme.py
```

The generated theme directories are not committed to the repository. To build an
installable bundle (extract it and run `./install.sh`), use:

```bash
python3 scripts/generate_theme.py --tarball
```

This writes `dist/tokamak-plasma-theme-<version>.tar.gz`. Ready-made tarballs for
each release are attached to the [GitHub releases](https://github.com/ABoldetti/tokamak-plasma-theme/releases)
page, so you can install the theme without running the generator.
