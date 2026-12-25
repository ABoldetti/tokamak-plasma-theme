#!/usr/bin/env bash
set -euo pipefail

# Tokamak KDE Plasma 6 Theme Suite Installer
# Copies files directly (no symlinks, as required by Plasma 6 KPackage).

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"

COLOR_DST="$DATA_HOME/color-schemes"
PLASMA_DST="$DATA_HOME/plasma/desktoptheme"
AURORAE_DST="$DATA_HOME/aurorae/themes"
LAF_DST="$DATA_HOME/plasma/look-and-feel"

uninstall() {
  echo "Removing Tokamak Plasma 6 theme files from $DATA_HOME ..."
  rm -f "$COLOR_DST/TokamakLight.colors" "$COLOR_DST/TokamakDark.colors"
  rm -rf "$PLASMA_DST/tokamak-light" "$PLASMA_DST/tokamak-dark" "$PLASMA_DST/tokamak-adaptive"
  rm -rf "$AURORAE_DST/TokamakLight" "$AURORAE_DST/TokamakDark"
  rm -rf "$LAF_DST/org.tokamak.light" "$LAF_DST/org.tokamak.dark"
  echo "Done. Switch back to Breeze in System Settings if currently active."
}

install_theme() {
  echo "Installing Tokamak Plasma 6 theme suite into $DATA_HOME ..."
  mkdir -p "$COLOR_DST" "$PLASMA_DST" "$AURORAE_DST" "$LAF_DST"

  cp -f "$SCRIPT_DIR/color-schemes/"*.colors "$COLOR_DST/"

  for style in tokamak-light tokamak-dark tokamak-adaptive; do
    rm -rf "$PLASMA_DST/$style"
    cp -r "$SCRIPT_DIR/desktoptheme/$style" "$PLASMA_DST/$style"
  done

  for deco in TokamakLight TokamakDark; do
    rm -rf "$AURORAE_DST/$deco"
    cp -r "$SCRIPT_DIR/aurorae/$deco" "$AURORAE_DST/$deco"
  done

  for laf in org.tokamak.light org.tokamak.dark; do
    rm -rf "$LAF_DST/$laf"
    cp -r "$SCRIPT_DIR/look-and-feel/$laf" "$LAF_DST/$laf"
  done

  echo "Installed:"
  echo "  Color Schemes : TokamakLight, TokamakDark"
  echo "  Plasma Styles : tokamak-light, tokamak-dark, tokamak-adaptive"
  echo "  Window Decos  : TokamakLight, TokamakDark (Aurorae)"
  echo "  Global Themes : org.tokamak.light, org.tokamak.dark"
  echo
  echo "Tip: Select 'Tokamak Light' or 'Tokamak Dark' under System Settings -> Colors & Themes -> Global Theme."
  echo "     For dynamic wallpaper-accent tinting, pick Plasma Style 'Tokamak Adaptive'."
}

apply_laf() {
  local id="$1"
  if command -v plasma-apply-lookandfeel >/dev/null 2>&1; then
    plasma-apply-lookandfeel -a "$id"
  else
    echo "plasma-apply-lookandfeel not found; please apply '$id' in System Settings."
  fi
}

case "${1:-}" in
  --uninstall|-u)
    uninstall
    ;;
  --apply-light)
    install_theme
    apply_laf "org.tokamak.light"
    ;;
  --apply-dark)
    install_theme
    apply_laf "org.tokamak.dark"
    ;;
  --help|-h)
    echo "Usage: ./install.sh [--apply-light | --apply-dark | --uninstall]"
    ;;
  "")
    install_theme
    ;;
  *)
    echo "Unknown option: $1" >&2
    echo "Usage: ./install.sh [--apply-light | --apply-dark | --uninstall]" >&2
    exit 1
    ;;
esac
