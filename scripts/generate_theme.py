#!/usr/bin/env python3
"""
Generate the Tokamak KDE Plasma 6 Theme Suite:
  - Color Schemes: TokamakLight.colors, TokamakDark.colors
  - Plasma Styles: tokamak-light, tokamak-dark, tokamak-adaptive
  - Aurorae Window Decorations: TokamakLight, TokamakDark
  - Plasma 6 Global Themes: org.tokamak.light, org.tokamak.dark

Design reference: https://nicco.love/tokamak/design/
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import tarfile
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
AUTHOR = "Generated from Tokamak Design Spec"
VERSION = "1.0.0"
WEBSITE = "https://nicco.love/tokamak/design/"


@dataclass(frozen=True)
class Palette:
    name: str
    slug: str
    is_dark: bool
    adaptive: bool  # If True, omit `colors` file and use ColorScheme-* classes everywhere

    # Pastel (solid opaque window/view backgrounds)
    pastel_bg: str          # RGB hex
    pastel_alt: str         # Alternating row / slightly deeper card
    pastel_sidebar: str     # Slightly cooler/deeper sidebar

    # Wells (recessed inputs, grouped cards, tracks)
    well_bg: str
    well_border: str        # css rgba
    well_inner_shadow: str  # css rgba

    # Frost (90% opaque tint over blur+contrast for panels, dialogs, tooltips, headers)
    frost_bg_rgb: str       # RGB hex for solid fallback & colors file
    frost_fill: str         # RGBA hex/opacity or css
    frost_alpha: float
    frost_border: str
    frost_rim: str          # 1px inner top/edge light

    # Text / Ink
    ink: str
    muted: str
    faint: str

    # Accent (Glaze active/selected/links)
    accent: str
    accent_hover: str
    accent_deep: str
    accent_text: str
    accent_soft_fill: str
    accent_soft_border: str

    # Glaze controls (buttons, menu items, task items)
    glaze_bg: str
    glaze_border: str
    glaze_rim: str
    glaze_hover_bg: str
    glaze_hover_border: str
    glaze_hover_sheen: str
    glaze_press_bg: str
    glaze_press_border: str

    # Semantic (from Tokamak CSS & iconography spec)
    positive: str
    neutral: str
    negative: str

    # Shadow colors
    shadow_rgb: Tuple[int, int, int]
    shadow_alpha: float
    contrast_cfg: Tuple[float, float, float]  # (contrast, intensity, saturation)


LIGHT = Palette(
    name="Tokamak Light",
    slug="tokamak-light",
    is_dark=False,
    adaptive=False,
    pastel_bg="#f6f8fc",
    pastel_alt="#eef2f8",
    pastel_sidebar="#edf1f7",
    well_bg="#eaf0f7",
    well_border="rgba(15,21,32,0.13)",
    well_inner_shadow="rgba(15,21,32,0.06)",
    frost_bg_rgb="#dce2ef",
    frost_fill="#e2e8f3",
    frost_alpha=0.90,
    frost_border="rgba(15,21,32,0.13)",
    frost_rim="rgba(255,255,255,0.72)",
    ink="#0f1520",
    muted="#586273",
    faint="#8a93a3",
    accent="#3d89e5",
    accent_hover="#5298ee",
    accent_deep="#2b72c8",
    accent_text="#ffffff",
    accent_soft_fill="rgba(61,137,229,0.13)",
    accent_soft_border="rgba(61,137,229,0.45)",
    glaze_bg="#edf1f7",
    glaze_border="rgba(15,21,32,0.14)",
    glaze_rim="rgba(255,255,255,0.78)",
    glaze_hover_bg="#e1eefa",
    glaze_hover_border="rgba(61,137,229,0.52)",
    glaze_hover_sheen="rgba(255,255,255,0.55)",
    glaze_press_bg="#d2dae3",
    glaze_press_border="rgba(15,21,32,0.20)",
    positive="#279658",
    neutral="#d98218",
    negative="#c92d64",
    shadow_rgb=(15, 21, 32),
    shadow_alpha=0.22,
    contrast_cfg=(0.15, 1.22, 1.60),
)

DARK = Palette(
    name="Tokamak Dark",
    slug="tokamak-dark",
    is_dark=True,
    adaptive=False,
    pastel_bg="#1c1823",
    pastel_alt="#17141e",
    pastel_sidebar="#181420",
    well_bg="#131019",
    well_border="rgba(255,255,255,0.09)",
    well_inner_shadow="rgba(0,0,0,0.34)",
    frost_bg_rgb="#241d3b",
    frost_fill="#251e3b",
    frost_alpha=0.90,
    frost_border="rgba(255,255,255,0.12)",
    frost_rim="rgba(255,255,255,0.14)",
    ink="#e7ebf2",
    muted="#95a0b2",
    faint="#6b7587",
    accent="#7349e7",
    accent_hover="#8660f0",
    accent_deep="#5d36cc",
    accent_text="#ffffff",
    accent_soft_fill="rgba(115,73,231,0.22)",
    accent_soft_border="rgba(150,120,255,0.52)",
    glaze_bg="#2b2438",
    glaze_border="rgba(255,255,255,0.12)",
    glaze_rim="rgba(255,255,255,0.12)",
    glaze_hover_bg="#3d3654",
    glaze_hover_border="rgba(150,120,255,0.58)",
    glaze_hover_sheen="rgba(255,255,255,0.14)",
    glaze_press_bg="#1f192c",
    glaze_press_border="rgba(255,255,255,0.18)",
    positive="#3cc478",
    neutral="#f0a342",
    negative="#ff6f9c",
    shadow_rgb=(0, 0, 0),
    shadow_alpha=0.52,
    contrast_cfg=(0.20, 0.88, 1.60),
)

# Adaptive palette inherits all colors from active KDE ColorScheme / wallpaper accent
ADAPTIVE = Palette(
    name="Tokamak Adaptive",
    slug="tokamak-adaptive",
    is_dark=False,
    adaptive=True,
    pastel_bg="#f6f8fc",
    pastel_alt="#eef2f8",
    pastel_sidebar="#edf1f7",
    well_bg="#eaf0f7",
    well_border="rgba(128,128,128,0.22)",
    well_inner_shadow="rgba(0,0,0,0.08)",
    frost_bg_rgb="#dce2ef",
    frost_fill="#e2e8f3",
    frost_alpha=0.90,
    frost_border="rgba(128,128,128,0.22)",
    frost_rim="rgba(255,255,255,0.24)",
    ink="#0f1520",
    muted="#586273",
    faint="#8a93a3",
    accent="#3d89e5",
    accent_hover="#5298ee",
    accent_deep="#2b72c8",
    accent_text="#ffffff",
    accent_soft_fill="rgba(61,137,229,0.16)",
    accent_soft_border="rgba(61,137,229,0.48)",
    glaze_bg="#edf1f7",
    glaze_border="rgba(128,128,128,0.22)",
    glaze_rim="rgba(255,255,255,0.26)",
    glaze_hover_bg="#e1eefa",
    glaze_hover_border="rgba(61,137,229,0.52)",
    glaze_hover_sheen="rgba(255,255,255,0.22)",
    glaze_press_bg="#d2dae3",
    glaze_press_border="rgba(128,128,128,0.32)",
    positive="#279658",
    neutral="#d98218",
    negative="#c92d64",
    shadow_rgb=(0, 0, 0),
    shadow_alpha=0.34,
    contrast_cfg=(0.18, 1.05, 1.65),
)


def hex_to_rgb(h: str) -> Tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_str(h: str) -> str:
    r, g, b = hex_to_rgb(h)
    return f"{r},{g},{b}"


def mix_hex(a: str, b: str, t: float) -> str:
    ra, ga, ba = hex_to_rgb(a)
    rb, gb, bb = hex_to_rgb(b)
    r = round(ra + (rb - ra) * t)
    g = round(ga + (gb - ga) * t)
    bl = round(ba + (bb - ba) * t)
    return f"#{r:02x}{g:02x}{bl:02x}"


def rgba_css(rgb: Tuple[int, int, int], alpha: float) -> str:
    return f"rgba({rgb[0]},{rgb[1]},{rgb[2]},{alpha:.3f})"


def parse_color(val: str) -> Tuple[str, float]:
    """Convert '#rrggbb' or 'rgba(r,g,b,a)' into ('#rrggbb', alpha) for strict SVG 1.1 / QtSvg compatibility."""
    s = val.strip()
    if s.startswith("rgba(") and s.endswith(")"):
        parts = [x.strip() for x in s[5:-1].split(",")]
        r, g, b = int(parts[0]), int(parts[1]), int(parts[2])
        a = float(parts[3])
        return f"#{r:02x}{g:02x}{b:02x}", a
    return s, 1.0


def fill_pair(val: str) -> str:
    col, a = parse_color(val)
    if a < 0.999:
        return f'fill="{col}" fill-opacity="{a:.3f}"'
    return f'fill="{col}"'


def stroke_pair(val: str) -> str:
    col, a = parse_color(val)
    if a < 0.999:
        return f'stroke="{col}" stroke-opacity="{a:.3f}"'
    return f'stroke="{col}"'


def stop_pair(val: str) -> str:
    col, a = parse_color(val)
    if a < 0.999:
        return f'stop-color="{col}" stop-opacity="{a:.3f}"'
    return f'stop-color="{col}"'


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# SVG Helpers
# ---------------------------------------------------------------------------

def svg_style_block(p: Palette) -> str:
    return f"""    <style id="current-color-scheme" type="text/css">
      .ColorScheme-Text {{ color:{p.ink}; }}
      .ColorScheme-Background {{ color:{p.frost_fill}; }}
      .ColorScheme-Highlight {{ color:{p.accent}; }}
      .ColorScheme-HighlightedText {{ color:{p.accent_text}; }}
      .ColorScheme-ViewText {{ color:{p.ink}; }}
      .ColorScheme-ViewBackground {{ color:{p.pastel_bg}; }}
      .ColorScheme-ViewHover {{ color:{p.accent_hover}; }}
      .ColorScheme-ViewFocus {{ color:{p.accent}; }}
      .ColorScheme-ButtonText {{ color:{p.ink}; }}
      .ColorScheme-ButtonBackground {{ color:{p.glaze_bg}; }}
      .ColorScheme-ButtonHover {{ color:{p.accent_hover}; }}
      .ColorScheme-ButtonFocus {{ color:{p.accent}; }}
      .ColorScheme-HeaderBackground {{ color:{p.frost_bg_rgb}; }}
      .ColorScheme-HeaderText {{ color:{p.ink}; }}
      .ColorScheme-PositiveText {{ color:{p.positive}; }}
      .ColorScheme-NeutralText {{ color:{p.neutral}; }}
      .ColorScheme-NegativeText {{ color:{p.negative}; }}
    </style>"""


def _normalize_svg_rgba(svg_text: str) -> str:
    import re

    def repl(match: re.Match[str]) -> str:
        attr = match.group(1)  # fill | stroke | stop-color
        r, g, b, a = match.group(2), match.group(3), match.group(4), match.group(5)
        hx = f"#{int(r):02x}{int(g):02x}{int(b):02x}"
        op_attr = "stop-opacity" if attr == "stop-color" else f"{attr}-opacity"
        return f'{attr}="{hx}" {op_attr}="{float(a):.3f}"'

    return re.sub(
        r'\b(fill|stroke|stop-color)="rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*([0-9.]+)\s*\)"',
        repl,
        svg_text,
    )


def wrap_svg(width: int, height: int, p: Palette, body: str, defs: str = "") -> str:
    raw = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
     width="{width}" height="{height}" viewBox="0 0 {width} {height}" version="1.1">
  <defs>
{svg_style_block(p)}
{defs}
  </defs>
{body}
</svg>
"""
    return _normalize_svg_rgba(raw)


def _corner_fill_path(x: float, y: float, r: float, which: str) -> str:
    """Exact quarter-circle rounded corner filled region occupying (x,y,r,r)."""
    if which == "tl":
        return f"M {x+r},{y} L {x+r},{y+r} L {x},{y+r} A {r},{r} 0 0 1 {x+r},{y} Z"
    if which == "tr":
        return f"M {x},{y} A {r},{r} 0 0 1 {x+r},{y+r} L {x},{y+r} Z"
    if which == "br":
        return f"M {x},{y} L {x+r},{y} A {r},{r} 0 0 1 {x},{y+r} Z"
    if which == "bl":
        return f"M {x},{y} L {x+r},{y} L {x+r},{y+r} A {r},{r} 0 0 1 {x},{y} Z"
    raise ValueError(which)


def _corner_border_arc(x: float, y: float, r: float, which: str, inset: float = 0.5) -> str:
    """1px border arc inside the (x,y,r,r) corner box."""
    ri = r - inset
    if which == "tl":
        return f"M {x+inset},{y+r} A {ri},{ri} 0 0 1 {x+r},{y+inset}"
    if which == "tr":
        return f"M {x},{y+inset} A {ri},{ri} 0 0 1 {x+r-inset},{y+r}"
    if which == "br":
        return f"M {x+r-inset},{y} A {ri},{ri} 0 0 1 {x},{y+r-inset}"
    if which == "bl":
        return f"M {x+r},{y+r-inset} A {ri},{ri} 0 0 1 {x+inset},{y}"
    raise ValueError(which)


def make_rounded_9slice(
    prefix: str,
    x: float,
    y: float,
    r: float,
    c: float,
    fill_attr: str,
    border_color: Optional[str] = None,
    rim_color: Optional[str] = None,
    inner_top_shadow: Optional[str] = None,
    extra_center_xml: str = "",
    opacity: Optional[float] = None,
    border_sides: Tuple[bool, bool, bool, bool] = (True, True, True, True),  # T, R, B, L
    sharp_corners: Tuple[bool, bool, bool, bool] = (False, False, False, False),  # TL, TR, BR, BL
    hints: Optional[Tuple[int, int, int, int]] = None,  # T, R, B, L
    hint_y_offset: float = 0,
    include_stretch_hint: bool = False,
) -> str:
    """
    Create a pixel-exact 9-slice FrameSvg group with ID prefix:
      {prefix}topleft, {prefix}top, {prefix}topright,
      {prefix}left, {prefix}center, {prefix}right,
      {prefix}bottomleft, {prefix}bottom, {prefix}bottomright
    Note: `prefix` should include trailing '-' if non-empty (e.g. "normal-").
    """
    bt, br, bb, bl = border_sides
    stl, str_, sbr, sbl = sharp_corners
    op_attr = f' opacity="{opacity:.3f}"' if opacity is not None else ""
    parts: List[str] = []

    def g_wrap(eid: str, inner: str) -> str:
        return f'  <g id="{eid}" inkscape:label="#{eid}">\n{inner}\n  </g>'

    def fill_rect(eid: str, rx: float, ry: float, rw: float, rh: float) -> str:
        return f'    <rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" {fill_attr}{op_attr}/>'

    # --- Corners ---
    corner_specs = [
        ("topleft", "tl", x, y, stl, bt, bl),
        ("topright", "tr", x + r + c, y, str_, bt, br),
        ("bottomright", "br", x + r + c, y + r + c, sbr, bb, br),
        ("bottomleft", "bl", x, y + r + c, sbl, bb, bl),
    ]
    for name, which, cx, cy, is_sharp, h_border, v_border in corner_specs:
        eid = f"{prefix}{name}"
        lines: List[str] = []
        if is_sharp:
            lines.append(f'    <rect x="{cx}" y="{cy}" width="{r}" height="{r}" {fill_attr}{op_attr}/>')
        else:
            lines.append(f'    <path d="{_corner_fill_path(cx, cy, r, which)}" {fill_attr}{op_attr}/>')
        # Outer hairline border
        if border_color and (h_border or v_border):
            if is_sharp:
                if which == "tl":
                    if h_border:
                        lines.append(f'    <rect x="{cx}" y="{cy}" width="{r}" height="1" fill="{border_color}"/>')
                    if v_border:
                        lines.append(f'    <rect x="{cx}" y="{cy}" width="1" height="{r}" fill="{border_color}"/>')
                elif which == "tr":
                    if h_border:
                        lines.append(f'    <rect x="{cx}" y="{cy}" width="{r}" height="1" fill="{border_color}"/>')
                    if v_border:
                        lines.append(f'    <rect x="{cx+r-1}" y="{cy}" width="1" height="{r}" fill="{border_color}"/>')
                elif which == "br":
                    if h_border:
                        lines.append(f'    <rect x="{cx}" y="{cy+r-1}" width="{r}" height="1" fill="{border_color}"/>')
                    if v_border:
                        lines.append(f'    <rect x="{cx+r-1}" y="{cy}" width="1" height="{r}" fill="{border_color}"/>')
                elif which == "bl":
                    if h_border:
                        lines.append(f'    <rect x="{cx}" y="{cy+r-1}" width="{r}" height="1" fill="{border_color}"/>')
                    if v_border:
                        lines.append(f'    <rect x="{cx}" y="{cy}" width="1" height="{r}" fill="{border_color}"/>')
            else:
                lines.append(
                    f'    <path d="{_corner_border_arc(cx, cy, r, which, 0.5)}" '
                    f'fill="none" stroke="{border_color}" stroke-width="1"/>'
                )
        # Inner specular rim (top corners get crisp Tokamak 1px light edge)
        if rim_color and not is_sharp and which in ("tl", "tr"):
            lines.append(
                f'    <path d="{_corner_border_arc(cx, cy, r, which, 1.5)}" '
                f'fill="none" stroke="{rim_color}" stroke-width="1"/>'
            )
        elif rim_color and is_sharp and which in ("tl", "tr") and bt:
            lines.append(f'    <rect x="{cx}" y="{cy+1}" width="{r}" height="1" fill="{rim_color}"/>')
        # Subtle inner top shadow for recessed Wells
        if inner_top_shadow and which in ("tl", "tr"):
            if is_sharp:
                lines.append(f'    <rect x="{cx}" y="{cy+1}" width="{r}" height="2" fill="{inner_top_shadow}"/>')
            else:
                lines.append(
                    f'    <path d="{_corner_border_arc(cx, cy, r, which, 1.5)}" '
                    f'fill="none" stroke="{inner_top_shadow}" stroke-width="1.2"/>'
                )
        parts.append(g_wrap(eid, "\n".join(lines)))

    # --- Top edge ---
    top_lines = [fill_rect(f"{prefix}top", x + r, y, c, r)]
    if border_color and bt:
        top_lines.append(f'    <rect x="{x+r}" y="{y}" width="{c}" height="1" fill="{border_color}"/>')
    if rim_color and bt:
        top_lines.append(f'    <rect x="{x+r}" y="{y+1}" width="{c}" height="1" fill="{rim_color}"/>')
    if inner_top_shadow and bt:
        top_lines.append(f'    <rect x="{x+r}" y="{y+1}" width="{c}" height="1.5" fill="{inner_top_shadow}"/>')
        top_lines.append(f'    <rect x="{x+r}" y="{y+2.5}" width="{c}" height="1.5" fill="{inner_top_shadow}" opacity="0.45"/>')
    parts.append(g_wrap(f"{prefix}top", "\n".join(top_lines)))

    # --- Bottom edge ---
    bot_lines = [fill_rect(f"{prefix}bottom", x + r, y + r + c, c, r)]
    if border_color and bb:
        bot_lines.append(f'    <rect x="{x+r}" y="{y+r+c+r-1}" width="{c}" height="1" fill="{border_color}"/>')
    parts.append(g_wrap(f"{prefix}bottom", "\n".join(bot_lines)))

    # --- Left edge ---
    left_lines = [fill_rect(f"{prefix}left", x, y + r, r, c)]
    if border_color and bl:
        left_lines.append(f'    <rect x="{x}" y="{y+r}" width="1" height="{c}" fill="{border_color}"/>')
    parts.append(g_wrap(f"{prefix}left", "\n".join(left_lines)))

    # --- Right edge ---
    right_lines = [fill_rect(f"{prefix}right", x + r + c, y + r, r, c)]
    if border_color and br:
        right_lines.append(f'    <rect x="{x+r+c+r-1}" y="{y+r}" width="1" height="{c}" fill="{border_color}"/>')
    parts.append(g_wrap(f"{prefix}right", "\n".join(right_lines)))

    # --- Center ---
    center_lines = [fill_rect(f"{prefix}center", x + r, y + r, c, c)]
    if extra_center_xml:
        center_lines.append(extra_center_xml)
    parts.append(g_wrap(f"{prefix}center", "\n".join(center_lines)))

    # --- Hints ---
    if hints is not None:
        ht, hr, hb, hl = hints
        parts.append(
            f'  <rect id="{prefix}hint-top-margin" inkscape:label="#{prefix}hint-top-margin" '
            f'x="{x+r+c/2-1}" y="{y+hint_y_offset}" width="2" height="{ht}" fill="#ff00ff" opacity="0.0"/>'
        )
        parts.append(
            f'  <rect id="{prefix}hint-bottom-margin" inkscape:label="#{prefix}hint-bottom-margin" '
            f'x="{x+r+c/2-1}" y="{y+r+c+r-hb}" width="2" height="{hb}" fill="#ff00ff" opacity="0.0"/>'
        )
        parts.append(
            f'  <rect id="{prefix}hint-left-margin" inkscape:label="#{prefix}hint-left-margin" '
            f'x="{x}" y="{y+r+c/2-1}" width="{hl}" height="2" fill="#ff00ff" opacity="0.0"/>'
        )
        parts.append(
            f'  <rect id="{prefix}hint-right-margin" inkscape:label="#{prefix}hint-right-margin" '
            f'x="{x+r+c+r-hr}" y="{y+r+c/2-1}" width="{hr}" height="2" fill="#ff00ff" opacity="0.0"/>'
        )

    if include_stretch_hint:
        parts.append(
            f'  <rect id="{prefix}hint-stretch-borders" inkscape:label="#{prefix}hint-stretch-borders" '
            f'x="{x}" y="{y}" width="2" height="2" fill="#00ff00" opacity="0.0"/>'
        )

    return "\n".join(parts)


def make_shadow_9slice(
    prefix: str,
    x: float,
    y: float,
    s: float,   # shadow spread (corner square size)
    c: float,   # center size
    rgb: Tuple[int, int, int],
    max_alpha: float,
    margin_hint: int,
    uid: str,
) -> Tuple[str, str]:
    """
    Generate smooth ambient drop shadow 9-slice using userSpaceOnUse gradients
    (QtSvg/KSvg-safe, no filter bugs). Center is transparent so KWin only paints shadow outside.
    Returns (defs_xml, body_xml).
    """
    c0 = rgba_css(rgb, max_alpha)
    c1 = rgba_css(rgb, max_alpha * 0.42)
    c2 = rgba_css(rgb, max_alpha * 0.14)
    c3 = rgba_css(rgb, 0.0)

    cx0 = x + s
    cy0 = y + s
    cx1 = x + s + c
    cy1 = y + s + c

    defs = f"""    <linearGradient id="{uid}-t" gradientUnits="userSpaceOnUse" x1="0" y1="{cy0}" x2="0" y2="{y}">
      <stop offset="0" stop-color="{c0}"/>
      <stop offset="0.32" stop-color="{c1}"/>
      <stop offset="0.68" stop-color="{c2}"/>
      <stop offset="1" stop-color="{c3}"/>
    </linearGradient>
    <linearGradient id="{uid}-b" gradientUnits="userSpaceOnUse" x1="0" y1="{cy1}" x2="0" y2="{cy1+s}">
      <stop offset="0" stop-color="{c0}"/>
      <stop offset="0.35" stop-color="{c1}"/>
      <stop offset="0.72" stop-color="{c2}"/>
      <stop offset="1" stop-color="{c3}"/>
    </linearGradient>
    <linearGradient id="{uid}-l" gradientUnits="userSpaceOnUse" x1="{cx0}" y1="0" x2="{x}" y2="0">
      <stop offset="0" stop-color="{c0}"/>
      <stop offset="0.32" stop-color="{c1}"/>
      <stop offset="0.68" stop-color="{c2}"/>
      <stop offset="1" stop-color="{c3}"/>
    </linearGradient>
    <linearGradient id="{uid}-r" gradientUnits="userSpaceOnUse" x1="{cx1}" y1="0" x2="{cx1+s}" y2="0">
      <stop offset="0" stop-color="{c0}"/>
      <stop offset="0.32" stop-color="{c1}"/>
      <stop offset="0.68" stop-color="{c2}"/>
      <stop offset="1" stop-color="{c3}"/>
    </linearGradient>
    <radialGradient id="{uid}-tl" gradientUnits="userSpaceOnUse" cx="{cx0}" cy="{cy0}" r="{s}">
      <stop offset="0" stop-color="{c0}"/>
      <stop offset="0.32" stop-color="{c1}"/>
      <stop offset="0.68" stop-color="{c2}"/>
      <stop offset="1" stop-color="{c3}"/>
    </radialGradient>
    <radialGradient id="{uid}-tr" gradientUnits="userSpaceOnUse" cx="{cx1}" cy="{cy0}" r="{s}">
      <stop offset="0" stop-color="{c0}"/>
      <stop offset="0.32" stop-color="{c1}"/>
      <stop offset="0.68" stop-color="{c2}"/>
      <stop offset="1" stop-color="{c3}"/>
    </radialGradient>
    <radialGradient id="{uid}-br" gradientUnits="userSpaceOnUse" cx="{cx1}" cy="{cy1}" r="{s}">
      <stop offset="0" stop-color="{c0}"/>
      <stop offset="0.35" stop-color="{c1}"/>
      <stop offset="0.72" stop-color="{c2}"/>
      <stop offset="1" stop-color="{c3}"/>
    </radialGradient>
    <radialGradient id="{uid}-bl" gradientUnits="userSpaceOnUse" cx="{cx0}" cy="{cy1}" r="{s}">
      <stop offset="0" stop-color="{c0}"/>
      <stop offset="0.35" stop-color="{c1}"/>
      <stop offset="0.72" stop-color="{c2}"/>
      <stop offset="1" stop-color="{c3}"/>
    </radialGradient>"""

    body = f"""  <rect id="{prefix}topleft" inkscape:label="#{prefix}topleft" x="{x}" y="{y}" width="{s}" height="{s}" fill="url(#{uid}-tl)"/>
  <rect id="{prefix}top" inkscape:label="#{prefix}top" x="{cx0}" y="{y}" width="{c}" height="{s}" fill="url(#{uid}-t)"/>
  <rect id="{prefix}topright" inkscape:label="#{prefix}topright" x="{cx1}" y="{y}" width="{s}" height="{s}" fill="url(#{uid}-tr)"/>
  <rect id="{prefix}left" inkscape:label="#{prefix}left" x="{x}" y="{cy0}" width="{s}" height="{c}" fill="url(#{uid}-l)"/>
  <rect id="{prefix}center" inkscape:label="#{prefix}center" x="{cx0}" y="{cy0}" width="{c}" height="{c}" fill="#000000" opacity="0.0"/>
  <rect id="{prefix}right" inkscape:label="#{prefix}right" x="{cx1}" y="{cy0}" width="{s}" height="{c}" fill="url(#{uid}-r)"/>
  <rect id="{prefix}bottomleft" inkscape:label="#{prefix}bottomleft" x="{x}" y="{cy1}" width="{s}" height="{s}" fill="url(#{uid}-bl)"/>
  <rect id="{prefix}bottom" inkscape:label="#{prefix}bottom" x="{cx0}" y="{cy1}" width="{c}" height="{s}" fill="url(#{uid}-b)"/>
  <rect id="{prefix}bottomright" inkscape:label="#{prefix}bottomright" x="{cx1}" y="{cy1}" width="{s}" height="{s}" fill="url(#{uid}-br)"/>
  <rect id="{prefix}hint-top-margin" inkscape:label="#{prefix}hint-top-margin" x="{cx0+c/2-1}" y="{y}" width="2" height="{margin_hint}" fill="#00ffff" opacity="0.0"/>
  <rect id="{prefix}hint-bottom-margin" inkscape:label="#{prefix}hint-bottom-margin" x="{cx0+c/2-1}" y="{cy1+s-margin_hint}" width="2" height="{margin_hint}" fill="#00ffff" opacity="0.0"/>
  <rect id="{prefix}hint-left-margin" inkscape:label="#{prefix}hint-left-margin" x="{x}" y="{cy0+c/2-1}" width="{margin_hint}" height="2" fill="#00ffff" opacity="0.0"/>
  <rect id="{prefix}hint-right-margin" inkscape:label="#{prefix}hint-right-margin" x="{cx1+s-margin_hint}" y="{cy0+c/2-1}" width="{margin_hint}" height="2" fill="#00ffff" opacity="0.0"/>"""
    return defs, body


def fill_attr_for(p: Palette, cls: str, hex_color: str) -> str:
    if p.adaptive:
        return f'class="{cls}" fill="currentColor"'
    return f'class="{cls}" fill="currentColor"' if cls else f'fill="{hex_color}"'


def direct_fill(p: Palette, cls: Optional[str], hex_color: str) -> str:
    """For adaptive mode use ColorScheme class; for fixed Light/Dark use exact hex."""
    if p.adaptive and cls:
        return f'class="{cls}" fill="currentColor"'
    return f'fill="{hex_color}"'


# ---------------------------------------------------------------------------
# Color Scheme (.colors)
# ---------------------------------------------------------------------------

def generate_colors_file(p: Palette, include_effects: bool = True) -> str:
    bg = rgb_str(p.pastel_bg)
    bg_alt = rgb_str(p.pastel_alt)
    sidebar = rgb_str(p.pastel_sidebar)
    well = rgb_str(p.well_bg)
    frost = rgb_str(p.frost_bg_rgb)
    ink = rgb_str(p.ink)
    muted = rgb_str(p.muted)
    accent = rgb_str(p.accent)
    accent_hover = rgb_str(p.accent_hover)
    accent_text = rgb_str(p.accent_text)
    glaze = rgb_str(p.glaze_bg)
    glaze_alt = rgb_str(p.glaze_hover_bg)
    pos = rgb_str(p.positive)
    neu = rgb_str(p.neutral)
    neg = rgb_str(p.negative)
    link = rgb_str("#1a5fd0" if not p.is_dark else "#9a78ff")
    visited = rgb_str("#6c3db8" if not p.is_dark else "#c099ff")

    # Complementary (used by lockscreen/logout) always dark Tokamak-style
    comp_bg = rgb_str("#1c1823")
    comp_alt = rgb_str("#251e3b")
    comp_fg = rgb_str("#e7ebf2")
    comp_muted = rgb_str("#95a0b2")

    effects = ""
    if include_effects:
        effects = """
[ColorEffects:Disabled]
Color=128,128,128
ColorAmount=0
ColorEffect=0
ContrastAmount=0.65
ContrastEffect=1
IntensityAmount=0.1
IntensityEffect=2

[ColorEffects:Inactive]
ChangeSelectionColor=true
Color=112,111,110
ColorAmount=0.025
ColorEffect=2
ContrastAmount=0.1
ContrastEffect=2
Enable=false
IntensityAmount=0
IntensityEffect=0
"""

    scheme_name = p.name.replace(" ", "")
    return f"""[General]
ColorScheme={scheme_name}
Name={p.name}
shadeSortColumn=true
{effects}
[Colors:Button]
BackgroundAlternate={glaze_alt}
BackgroundNormal={glaze}
DecorationFocus={accent}
DecorationHover={accent_hover}
ForegroundActive={accent}
ForegroundInactive={muted}
ForegroundLink={link}
ForegroundNegative={neg}
ForegroundNeutral={neu}
ForegroundNormal={ink}
ForegroundPositive={pos}
ForegroundVisited={visited}

[Colors:Complementary]
BackgroundAlternate={comp_alt}
BackgroundNormal={comp_bg}
DecorationFocus={accent}
DecorationHover={accent_hover}
ForegroundActive={accent_hover}
ForegroundInactive={comp_muted}
ForegroundLink={link}
ForegroundNegative=255,111,156
ForegroundNeutral=240,163,66
ForegroundNormal={comp_fg}
ForegroundPositive=60,196,120
ForegroundVisited={visited}

[Colors:Header]
BackgroundAlternate={sidebar}
BackgroundNormal={frost}
DecorationFocus={accent}
DecorationHover={accent_hover}
ForegroundActive={accent}
ForegroundInactive={muted}
ForegroundLink={link}
ForegroundNegative={neg}
ForegroundNeutral={neu}
ForegroundNormal={ink}
ForegroundPositive={pos}
ForegroundVisited={visited}

[Colors:Header][Inactive]
BackgroundAlternate={sidebar}
BackgroundNormal={sidebar}
DecorationFocus={accent}
DecorationHover={accent_hover}
ForegroundActive={accent}
ForegroundInactive={muted}
ForegroundLink={link}
ForegroundNegative={neg}
ForegroundNeutral={neu}
ForegroundNormal={muted}
ForegroundPositive={pos}
ForegroundVisited={visited}

[Colors:Selection]
BackgroundAlternate={accent_hover}
BackgroundNormal={accent}
DecorationFocus={accent}
DecorationHover={accent_hover}
ForegroundActive={accent_text}
ForegroundInactive={accent_text}
ForegroundLink={accent_text}
ForegroundNegative={neg}
ForegroundNeutral={neu}
ForegroundNormal={accent_text}
ForegroundPositive={pos}
ForegroundVisited={accent_text}

[Colors:Tooltip]
BackgroundAlternate={well}
BackgroundNormal={frost}
DecorationFocus={accent}
DecorationHover={accent_hover}
ForegroundActive={accent}
ForegroundInactive={muted}
ForegroundLink={link}
ForegroundNegative={neg}
ForegroundNeutral={neu}
ForegroundNormal={ink}
ForegroundPositive={pos}
ForegroundVisited={visited}

[Colors:View]
BackgroundAlternate={well}
BackgroundNormal={bg}
DecorationFocus={accent}
DecorationHover={accent_hover}
ForegroundActive={accent}
ForegroundInactive={muted}
ForegroundLink={link}
ForegroundNegative={neg}
ForegroundNeutral={neu}
ForegroundNormal={ink}
ForegroundPositive={pos}
ForegroundVisited={visited}

[Colors:Window]
BackgroundAlternate={bg_alt}
BackgroundNormal={bg}
DecorationFocus={accent}
DecorationHover={accent_hover}
ForegroundActive={accent}
ForegroundInactive={muted}
ForegroundLink={link}
ForegroundNegative={neg}
ForegroundNeutral={neu}
ForegroundNormal={ink}
ForegroundPositive={pos}
ForegroundVisited={visited}

[KDE]
contrast=4

[WM]
activeBackground={frost}
activeBlend={ink}
activeForeground={ink}
inactiveBackground={sidebar}
inactiveBlend={muted}
inactiveForeground={muted}
"""


# ---------------------------------------------------------------------------
# Plasma Style SVGs
# ---------------------------------------------------------------------------

def build_dialog_or_tooltip_svg(p: Palette, radius: int, alpha: float, shadow_s: int, shadow_mul: float = 1.0, sharp: bool = False, solid: bool = False) -> str:
    c = 24
    r = radius
    use_alpha = 1.0 if solid else alpha
    fill = direct_fill(p, "ColorScheme-Background", p.frost_bg_rgb if solid else p.frost_fill)
    sharp_t = (True, True, True, True) if sharp else (False, False, False, False)

    main = make_rounded_9slice(
        prefix="",
        x=16, y=16, r=r, c=c,
        fill_attr=fill,
        border_color=p.frost_border,
        rim_color=None if sharp else p.frost_rim,
        opacity=use_alpha,
        sharp_corners=sharp_t,
        hints=(8, 8, 8, 8),
        include_stretch_hint=True,
    )
    mask = make_rounded_9slice(
        prefix="mask-",
        x=16, y=16 + 2 * r + c + 24, r=r, c=c,
        fill_attr='fill="#000000"',
        sharp_corners=sharp_t,
    )
    sdefs, sbody = make_shadow_9slice(
        prefix="shadow-",
        x=16 + 2 * r + c + 36, y=16,
        s=shadow_s, c=c,
        rgb=p.shadow_rgb,
        max_alpha=p.shadow_alpha * shadow_mul,
        margin_hint=shadow_s,
        uid="dlgsh",
    )
    w = int(16 + 2 * r + c + 36 + 2 * shadow_s + c + 24)
    h = int(max(16 + 2 * r + c + 24 + 2 * r + c + 24, 16 + 2 * shadow_s + c + 24))
    return wrap_svg(w, h, p, f"{main}\n{mask}\n{sbody}", defs=sdefs)


def build_widget_background_svg(p: Palette, translucent: bool = False) -> str:
    """Pastel solid card (background.svg) or Frost translucent card (translucentbackground.svg)."""
    r = 12
    c = 24
    if translucent:
        fill = direct_fill(p, "ColorScheme-Background", p.frost_fill)
        border = p.frost_border
        rim = p.frost_rim
        op = 0.86
    else:
        fill = direct_fill(p, "ColorScheme-ViewBackground", p.pastel_bg)
        border = p.well_border
        rim = p.frost_rim
        op = 1.0

    main = make_rounded_9slice(
        prefix="", x=16, y=16, r=r, c=c,
        fill_attr=fill, border_color=border, rim_color=rim, opacity=op,
        hints=(10, 10, 10, 10), include_stretch_hint=True,
    )
    mask = make_rounded_9slice(
        prefix="mask-", x=16, y=16 + 2 * r + c + 24, r=r, c=c,
        fill_attr='fill="#000000"',
    )
    sdefs, sbody = make_shadow_9slice(
        prefix="shadow-", x=16 + 2 * r + c + 36, y=16,
        s=14, c=c, rgb=p.shadow_rgb, max_alpha=p.shadow_alpha * 0.85,
        margin_hint=14, uid="wbsh",
    )
    return wrap_svg(190, 160, p, f"{main}\n{mask}\n{sbody}", defs=sdefs)


def build_panel_background_svg(p: Palette, solid: bool = False, sharp: bool = False) -> str:
    """Tokamak Frost panel background with floating-panel margins & crisp rounded mask."""
    r = 12
    c = 28
    use_alpha = 1.0 if solid else p.frost_alpha
    fill = direct_fill(p, "ColorScheme-Background", p.frost_bg_rgb if solid else p.frost_fill)
    sharp_t = (True, True, True, True) if sharp else (False, False, False, False)

    main = make_rounded_9slice(
        prefix="", x=16, y=16, r=r, c=c,
        fill_attr=fill,
        border_color=p.frost_border,
        rim_color=None if sharp else p.frost_rim,
        opacity=use_alpha,
        sharp_corners=sharp_t,
        hints=(4, 6, 4, 6),
        include_stretch_hint=True,
    )
    mask = make_rounded_9slice(
        prefix="mask-", x=16, y=16 + 2 * r + c + 24, r=r, c=c,
        fill_attr='fill="#000000"',
        sharp_corners=sharp_t,
    )
    sdefs, sbody = make_shadow_9slice(
        prefix="shadow-", x=16 + 2 * r + c + 36, y=16,
        s=14, c=c, rgb=p.shadow_rgb, max_alpha=p.shadow_alpha * 0.82,
        margin_hint=14, uid="pnlsh",
    )
    # Floating panel & thick-panel hints (Tokamak floating bottom panel style!)
    extras = f"""  <rect id="thick-center" inkscape:label="#thick-center" x="120" y="100" width="8" height="8" fill="#00ff00" opacity="0.0"/>
  <rect id="thick-hint-top-margin" inkscape:label="#thick-hint-top-margin" x="132" y="100" width="2" height="4" fill="#ff00ff" opacity="0.0"/>
  <rect id="thick-hint-bottom-margin" inkscape:label="#thick-hint-bottom-margin" x="138" y="100" width="2" height="4" fill="#ff00ff" opacity="0.0"/>
  <rect id="thick-hint-left-margin" inkscape:label="#thick-hint-left-margin" x="144" y="100" width="6" height="2" fill="#ff00ff" opacity="0.0"/>
  <rect id="thick-hint-right-margin" inkscape:label="#thick-hint-right-margin" x="154" y="100" width="6" height="2" fill="#ff00ff" opacity="0.0"/>
  <rect id="floating-center" inkscape:label="#floating-center" x="120" y="118" width="8" height="8" fill="#00ff00" opacity="0.0"/>
  <rect id="floating-hint-top-margin" inkscape:label="#floating-hint-top-margin" x="132" y="118" width="2" height="8" fill="#ff00ff" opacity="0.0"/>
  <rect id="floating-hint-bottom-margin" inkscape:label="#floating-hint-bottom-margin" x="138" y="118" width="2" height="8" fill="#ff00ff" opacity="0.0"/>
  <rect id="floating-hint-left-margin" inkscape:label="#floating-hint-left-margin" x="144" y="118" width="8" height="2" fill="#ff00ff" opacity="0.0"/>
  <rect id="floating-hint-right-margin" inkscape:label="#floating-hint-right-margin" x="156" y="118" width="8" height="2" fill="#ff00ff" opacity="0.0"/>"""
    return wrap_svg(200, 175, p, f"{main}\n{mask}\n{sbody}\n{extras}", defs=sdefs)


def build_plasmoidheading_svg(p: Palette) -> str:
    """Subtle Frost header & footer bands for Plasma popups (like Volume popup)."""
    r = 10
    c = 20
    header_fill = direct_fill(p, "ColorScheme-HeaderBackground", p.frost_fill)
    header = make_rounded_9slice(
        prefix="header-", x=10, y=10, r=r, c=c,
        fill_attr=header_fill,
        border_color=p.frost_border,
        rim_color=p.frost_rim,
        opacity=0.72,
        border_sides=(False, False, True, False),
        sharp_corners=(False, False, True, True),
        hints=(6, 8, 6, 8),
        include_stretch_hint=True,
    )
    footer = make_rounded_9slice(
        prefix="footer-", x=70, y=10, r=r, c=c,
        fill_attr=header_fill,
        border_color=p.frost_border,
        rim_color=None,
        opacity=0.68,
        border_sides=(True, False, False, False),
        sharp_corners=(True, True, False, False),
        hints=(6, 8, 6, 8),
        include_stretch_hint=True,
    )
    return wrap_svg(130, 60, p, f"{header}\n{footer}")


def build_button_svg(p: Palette) -> str:
    """Glaze buttons & toolbuttons with subtle top sheen & accent hover/focus rings."""
    r = 8
    c = 20
    bw = 2 * r + c
    normal_fill = direct_fill(p, "ColorScheme-ButtonBackground", p.glaze_bg)
    hover_fill = direct_fill(p, "ColorScheme-ButtonHover", p.glaze_hover_bg)
    focus_fill = direct_fill(p, "ColorScheme-ButtonFocus", p.accent_soft_fill)

    parts = [
        # Standard buttons
        make_rounded_9slice(
            "normal-", 10, 10, r, c,
            fill_attr=normal_fill,
            border_color=p.glaze_border,
            rim_color=p.glaze_rim,
            hints=(6, 10, 6, 10),
        ),
        make_rounded_9slice(
            "hover-", 10 + bw + 14, 10, r, c,
            fill_attr=hover_fill,
            border_color=p.glaze_hover_border,
            rim_color=p.glaze_hover_sheen,
            opacity=0.22 if p.adaptive else 1.0,
            hints=(6, 10, 6, 10),
        ),
        make_rounded_9slice(
            "focus-", 10 + 2 * (bw + 14), 10, r, c,
            fill_attr=focus_fill,
            border_color=p.accent,
            rim_color=p.glaze_rim,
            opacity=0.22 if p.adaptive else 1.0,
            hints=(6, 10, 6, 10),
        ),
        make_rounded_9slice(
            "pressed-", 10 + 3 * (bw + 14), 10, r, c,
            fill_attr=direct_fill(p, "ColorScheme-ViewBackground", p.glaze_press_bg),
            border_color=p.glaze_press_border,
            inner_top_shadow=p.well_inner_shadow,
            hints=(6, 10, 6, 10),
        ),
        make_rounded_9slice(
            "mask-", 10, 10 + bw + 18, r, c,
            fill_attr='fill="#000000"',
        ),
        # Toolbuttons (borderless until hover/focus/pressed)
        make_rounded_9slice(
            "toolbutton-hover-", 10 + bw + 14, 10 + bw + 18, r, c,
            fill_attr=f'fill="{p.accent_soft_fill}"' if not p.adaptive else focus_fill,
            border_color=p.glaze_hover_border,
            rim_color=p.glaze_hover_sheen,
            opacity=0.14 if p.adaptive else 1.0,
            hints=(5, 7, 5, 7),
        ),
        make_rounded_9slice(
            "toolbutton-focus-", 10 + 2 * (bw + 14), 10 + bw + 18, r, c,
            fill_attr=f'fill="{p.accent_soft_fill}"' if not p.adaptive else focus_fill,
            border_color=p.accent,
            opacity=0.18 if p.adaptive else 1.0,
            hints=(5, 7, 5, 7),
        ),
        make_rounded_9slice(
            "toolbutton-pressed-", 10 + 3 * (bw + 14), 10 + bw + 18, r, c,
            fill_attr=direct_fill(p, "ColorScheme-ViewBackground", p.glaze_press_bg),
            border_color=p.glaze_press_border,
            inner_top_shadow=p.well_inner_shadow,
            hints=(5, 7, 5, 7),
        ),
    ]
    sdefs, sbody = make_shadow_9slice(
        "shadow-", 10, 10 + 2 * (bw + 18), 6, c, p.shadow_rgb, p.shadow_alpha * 0.45, 6, "btnsh"
    )
    parts.append(sbody)
    return wrap_svg(230, 170, p, "\n".join(parts), defs=sdefs)


def build_lineedit_svg(p: Palette) -> str:
    """Tokamak Well input field: recessed surface, hairline border, soft inner top shadow."""
    r = 8
    c = 20
    bw = 2 * r + c
    parts = [
        make_rounded_9slice(
            "base-", 10, 10, r, c,
            fill_attr=direct_fill(p, "ColorScheme-ViewBackground", p.well_bg),
            border_color=p.well_border,
            inner_top_shadow=p.well_inner_shadow,
            hints=(6, 10, 6, 10),
        ),
        make_rounded_9slice(
            "hover-", 10 + bw + 14, 10, r, c,
            fill_attr='fill="none"',
            border_color=p.accent_soft_border,
            hints=(6, 10, 6, 10),
        ),
        make_rounded_9slice(
            "focus-", 10 + 2 * (bw + 14), 10, r, c,
            fill_attr='fill="none"',
            border_color=p.accent,
            hints=(6, 10, 6, 10),
        ),
    ]
    return wrap_svg(170, 60, p, "\n".join(parts))


def build_frame_svg(p: Palette) -> str:
    """Tokamak grouped Well / Pastel card containers (sunken, plain, raised)."""
    r = 10
    c = 20
    bw = 2 * r + c
    parts = [
        make_rounded_9slice(
            "sunken-", 10, 10, r, c,
            fill_attr=direct_fill(p, "ColorScheme-ViewBackground", p.well_bg),
            border_color=p.well_border,
            inner_top_shadow=p.well_inner_shadow,
            opacity=0.88 if p.adaptive else 1.0,
            hints=(8, 8, 8, 8),
        ),
        make_rounded_9slice(
            "plain-", 10 + bw + 14, 10, r, c,
            fill_attr='fill="none"',
            border_color=p.well_border,
            hints=(8, 8, 8, 8),
        ),
        make_rounded_9slice(
            "raised-", 10 + 2 * (bw + 14), 10, r, c,
            fill_attr=direct_fill(p, "ColorScheme-Background", p.pastel_bg),
            border_color=p.frost_border,
            rim_color=p.frost_rim,
            hints=(8, 8, 8, 8),
        ),
    ]
    return wrap_svg(180, 64, p, "\n".join(parts))


def build_viewitem_svg(p: Palette) -> str:
    """Glaze list & menu items (normal, hover, selected, selected+hover)."""
    r = 7
    c = 20
    bw = 2 * r + c
    accent_fill = direct_fill(p, "ColorScheme-Highlight", p.accent)
    hover_fill = direct_fill(p, "ColorScheme-Highlight", p.accent_soft_fill) if p.adaptive else f'fill="{p.accent_soft_fill}"'
    parts = [
        make_rounded_9slice(
            "normal-", 10, 10, r, c,
            fill_attr='fill="none"', hints=(4, 8, 4, 8),
        ),
        make_rounded_9slice(
            "hover-", 10 + bw + 12, 10, r, c,
            fill_attr=hover_fill,
            border_color=p.accent_soft_border,
            rim_color=p.glaze_hover_sheen,
            opacity=0.18 if p.adaptive else 1.0,
            hints=(4, 8, 4, 8),
        ),
        make_rounded_9slice(
            "selected-", 10 + 2 * (bw + 12), 10, r, c,
            fill_attr=accent_fill,
            rim_color="rgba(255,255,255,0.22)",
            hints=(4, 8, 4, 8),
        ),
        make_rounded_9slice(
            "selected+hover-", 10 + 3 * (bw + 12), 10, r, c,
            fill_attr=direct_fill(p, "ColorScheme-ViewHover", p.accent_hover),
            border_color="rgba(255,255,255,0.28)",
            rim_color="rgba(255,255,255,0.30)",
            hints=(4, 8, 4, 8),
        ),
    ]
    return wrap_svg(210, 60, p, "\n".join(parts))


def build_listitem_svg(p: Palette) -> str:
    """List/notification row items + crisp hairline separator."""
    r = 7
    c = 20
    bw = 2 * r + c
    hover_fill = direct_fill(p, "ColorScheme-Highlight", p.accent_soft_fill) if p.adaptive else f'fill="{p.accent_soft_fill}"'
    parts = [
        make_rounded_9slice("normal-", 10, 10, r, c, fill_attr='fill="none"', hints=(4, 6, 4, 6)),
        make_rounded_9slice(
            "hover-", 10 + bw + 12, 10, r, c,
            fill_attr=hover_fill, border_color=p.accent_soft_border,
            opacity=0.16 if p.adaptive else 1.0, hints=(4, 6, 4, 6),
        ),
        make_rounded_9slice(
            "pressed-", 10 + 2 * (bw + 12), 10, r, c,
            fill_attr=direct_fill(p, "ColorScheme-Highlight", p.accent),
            opacity=0.25 if p.adaptive else 0.92, hints=(4, 6, 4, 6),
        ),
        make_rounded_9slice(
            "section-", 10 + 3 * (bw + 12), 10, r, c,
            fill_attr=direct_fill(p, "ColorScheme-ViewBackground", p.well_bg),
            border_color=p.well_border, hints=(4, 6, 4, 6),
        ),
        f'  <rect id="separator" inkscape:label="#separator" x="10" y="60" width="40" height="1" fill="{p.well_border}"/>',
        '  <rect id="hint-stretch-borders" inkscape:label="#hint-stretch-borders" x="60" y="60" width="2" height="2" fill="#00ff00" opacity="0.0"/>',
    ]
    return wrap_svg(210, 72, p, "\n".join(parts))


def build_menubaritem_svg(p: Palette) -> str:
    r = 6
    c = 16
    bw = 2 * r + c
    hover_fill = direct_fill(p, "ColorScheme-Highlight", p.accent_soft_fill) if p.adaptive else f'fill="{p.accent_soft_fill}"'
    parts = [
        make_rounded_9slice("normal-", 10, 10, r, c, fill_attr='fill="none"', hints=(4, 8, 4, 8)),
        make_rounded_9slice(
            "hover-", 10 + bw + 10, 10, r, c,
            fill_attr=hover_fill, border_color=p.accent_soft_border,
            opacity=0.16 if p.adaptive else 1.0, hints=(4, 8, 4, 8),
        ),
        make_rounded_9slice(
            "pressed-", 10 + 2 * (bw + 10), 10, r, c,
            fill_attr=direct_fill(p, "ColorScheme-Highlight", p.accent),
            opacity=0.22 if p.adaptive else 0.90, hints=(4, 8, 4, 8),
        ),
    ]
    return wrap_svg(140, 52, p, "\n".join(parts))


def build_tasks_svg(p: Palette) -> str:
    """Task Manager items with Tokamak rounded Glaze plates & crisp accent focus pill indicator."""
    r = 7
    c = 20
    bw = 2 * r + c
    step = bw + 12

    accent_cls = direct_fill(p, "ColorScheme-Highlight", p.accent)
    hover_fill = direct_fill(p, "ColorScheme-Highlight", p.accent_soft_fill) if p.adaptive else f'fill="{p.accent_soft_fill}"'
    focus_bar_s = f'    <rect x="{10 + r}" y="{10 + 2*r + c - 3}" width="{c}" height="2.5" rx="1.25" {accent_cls}/>'
    focus_bar_n = f'    <rect x="{10 + r}" y="{10 + 0.5}" width="{c}" height="2.5" rx="1.25" {accent_cls}/>'

    parts: List[str] = []
    # Base (default) states + south/north/east/west aliases
    states = [
        ("normal-", 'fill="none"', None, None, "", 1.0),
        ("hover-", hover_fill, p.accent_soft_border, p.glaze_hover_sheen, "", 0.16 if p.adaptive else 1.0),
        ("focus-", direct_fill(p, "ColorScheme-Highlight", p.accent_soft_fill) if p.adaptive else f'fill="{p.accent_soft_fill}"', p.accent_soft_border, p.frost_rim, focus_bar_s, 0.22 if p.adaptive else 1.0),
        ("attention-", f'fill="{p.neutral}"', p.neutral, None, "", 0.30),
        ("minimized-", 'fill="none"', None, None, f'    <rect x="{10+r+6}" y="{10+2*r+c-3}" width="{c-12}" height="2" rx="1" fill="{p.muted}" opacity="0.55"/>', 1.0),
    ]
    # Draw base states cleanly
    for idx, (pfx, fl, bd, rm, extra, op) in enumerate(states):
        x0 = 10 + idx * step
        bar = ""
        if pfx == "focus-":
            bar = f'    <rect x="{x0 + r + 2}" y="{10 + 2*r + c - 3}" width="{c - 4}" height="2.5" rx="1.25" {accent_cls}/>'
        elif pfx == "minimized-":
            bar = f'    <rect x="{x0 + r + 6}" y="{10 + 2*r + c - 3}" width="{c - 12}" height="2" rx="1" fill="{p.muted}" opacity="0.55"/>'
        parts.append(
            make_rounded_9slice(
                pfx, x0, 10, r, c,
                fill_attr=fl, border_color=bd, rim_color=rm, opacity=op,
                extra_center_xml=bar,
                hints=(4, 6, 4, 6) if pfx == "normal-" else None,
            )
        )

    # North row for top panels
    y_n = 10 + bw + 18
    for idx, (pfx, fl, bd, rm, extra, op) in enumerate(states):
        x0 = 10 + idx * step
        bar = ""
        if pfx == "focus-":
            bar = f'    <rect x="{x0 + r + 2}" y="{y_n + 1}" width="{c - 4}" height="2.5" rx="1.25" {accent_cls}/>'
        parts.append(
            make_rounded_9slice(
                f"north-{pfx}", x0, y_n, r, c,
                fill_attr=fl, border_color=bd, rim_color=rm, opacity=op,
                extra_center_xml=bar,
            )
        )

    # Group expander arrows
    y_g = y_n + bw + 18
    parts.append(
        f'  <path id="group-expander-top" inkscape:label="#group-expander-top" d="M 12,{y_g+6} L 16,{y_g+2} L 20,{y_g+6}" fill="none" stroke="{p.ink}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>\n'
        f'  <path id="group-expander-bottom" inkscape:label="#group-expander-bottom" d="M 28,{y_g+2} L 32,{y_g+6} L 36,{y_g+2}" fill="none" stroke="{p.ink}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>\n'
        f'  <path id="group-expander-left" inkscape:label="#group-expander-left" d="M 48,{y_g+1} L 44,{y_g+5} L 48,{y_g+9}" fill="none" stroke="{p.ink}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>\n'
        f'  <path id="group-expander-right" inkscape:label="#group-expander-right" d="M 56,{y_g+1} L 60,{y_g+5} L 56,{y_g+9}" fill="none" stroke="{p.ink}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>\n'
        f'  <rect id="hint-stretch-borders" inkscape:label="#hint-stretch-borders" x="76" y="{y_g}" width="2" height="2" fill="#00ff00" opacity="0.0"/>'
    )
    return wrap_svg(260, int(y_g + 22), p, "\n".join(parts))


def build_tabbar_svg(p: Palette) -> str:
    """Raised merged card active tab (matching Tokamak's Devices/Applications tabs!)."""
    r = 9
    c = 20
    bw = 2 * r + c
    fill = direct_fill(p, "ColorScheme-ViewBackground", p.pastel_bg)
    parts = [
        make_rounded_9slice(
            "north-active-tab-", 10, 10, r, c,
            fill_attr=fill, border_color=p.frost_border, rim_color=p.frost_rim,
            border_sides=(True, True, False, True),
            sharp_corners=(False, False, True, True),
            hints=(6, 12, 6, 12),
        ),
        make_rounded_9slice(
            "south-active-tab-", 10 + bw + 14, 10, r, c,
            fill_attr=fill, border_color=p.frost_border, rim_color=None,
            border_sides=(False, True, True, True),
            sharp_corners=(True, True, False, False),
            hints=(6, 12, 6, 12),
        ),
        make_rounded_9slice(
            "east-active-tab-", 10 + 2 * (bw + 14), 10, r, c,
            fill_attr=fill, border_color=p.frost_border, rim_color=None,
            border_sides=(True, True, True, False),
            sharp_corners=(True, False, False, True),
            hints=(6, 12, 6, 12),
        ),
        make_rounded_9slice(
            "west-active-tab-", 10 + 3 * (bw + 14), 10, r, c,
            fill_attr=fill, border_color=p.frost_border, rim_color=None,
            border_sides=(True, False, True, True),
            sharp_corners=(False, True, True, False),
            hints=(6, 12, 6, 12),
        ),
    ]
    return wrap_svg(220, 60, p, "\n".join(parts))


def build_slider_svg(p: Palette) -> str:
    """Tokamak recessed Well groove, solid accent fill, and crisp circular white knob."""
    groove_fill = direct_fill(p, "ColorScheme-ViewBackground", p.well_bg)
    hl_fill = direct_fill(p, "ColorScheme-Highlight", p.accent)
    parts = [
        make_rounded_9slice(
            "groove-", 10, 10, 3, 16,
            fill_attr=groove_fill, border_color=p.well_border, inner_top_shadow=p.well_inner_shadow,
        ),
        make_rounded_9slice(
            "groove-highlight-", 46, 10, 3, 16,
            fill_attr=hl_fill,
        ),
    ]
    # Crisp circular white knob with subtle rim & soft shadow (exact Tokamak look!)
    knob_ring = "rgba(15,21,32,0.16)" if not p.is_dark else "rgba(0,0,0,0.45)"
    knob_xml = f"""  <g id="horizontal-slider-handle" inkscape:label="#horizontal-slider-handle">
    <circle cx="22" cy="54" r="9.5" fill="{rgba_css(p.shadow_rgb, p.shadow_alpha * 0.55)}" transform="translate(0,1)"/>
    <circle cx="22" cy="54" r="8.5" fill="#ffffff" stroke="{knob_ring}" stroke-width="0.9"/>
  </g>
  <g id="horizontal-slider-hover" inkscape:label="#horizontal-slider-hover">
    <circle cx="52" cy="54" r="10.5" fill="{p.accent_soft_fill}"/>
    <circle cx="52" cy="54" r="8.5" fill="#ffffff" stroke="{p.accent}" stroke-width="1.2"/>
  </g>
  <g id="horizontal-slider-focus" inkscape:label="#horizontal-slider-focus">
    <circle cx="82" cy="54" r="11" fill="none" stroke="{p.accent}" stroke-width="1.4" opacity="0.65"/>
    <circle cx="82" cy="54" r="8.5" fill="#ffffff" stroke="{p.accent}" stroke-width="1"/>
  </g>
  <g id="vertical-slider-handle" inkscape:label="#vertical-slider-handle">
    <circle cx="22" cy="84" r="9.5" fill="{rgba_css(p.shadow_rgb, p.shadow_alpha * 0.55)}" transform="translate(0,1)"/>
    <circle cx="22" cy="84" r="8.5" fill="#ffffff" stroke="{knob_ring}" stroke-width="0.9"/>
  </g>
  <g id="vertical-slider-hover" inkscape:label="#vertical-slider-hover">
    <circle cx="52" cy="84" r="10.5" fill="{p.accent_soft_fill}"/>
    <circle cx="52" cy="84" r="8.5" fill="#ffffff" stroke="{p.accent}" stroke-width="1.2"/>
  </g>
  <g id="vertical-slider-focus" inkscape:label="#vertical-slider-focus">
    <circle cx="82" cy="84" r="11" fill="none" stroke="{p.accent}" stroke-width="1.4" opacity="0.65"/>
    <circle cx="82" cy="84" r="8.5" fill="#ffffff" stroke="{p.accent}" stroke-width="1"/>
  </g>
  <rect id="hint-stretch-borders" inkscape:label="#hint-stretch-borders" x="98" y="10" width="2" height="2" fill="#00ff00" opacity="0.0"/>"""
    parts.append(knob_xml)
    return wrap_svg(112, 108, p, "\n".join(parts))


def build_bar_meter_svg(p: Palette, vertical: bool = False) -> str:
    """Progress bar matching Tokamak Volume OSD / Notification progress bar."""
    groove = direct_fill(p, "ColorScheme-ViewBackground", p.well_bg)
    hl = direct_fill(p, "ColorScheme-Highlight", p.accent)
    parts = [
        make_rounded_9slice("bar-inactive-", 10, 10, 3, 12, fill_attr=groove, border_color=p.well_border),
        make_rounded_9slice("bar-active-", 42, 10, 3, 12, fill_attr=hl),
        f'  <rect id="hint-bar-size" inkscape:label="#hint-bar-size" x="10" y="38" width="6" height="6" fill="#ff00ff" opacity="0.0"/>',
        '  <rect id="hint-bar-stretch" inkscape:label="#hint-bar-stretch" x="22" y="38" width="2" height="2" fill="#00ff00" opacity="0.0"/>',
    ]
    return wrap_svg(80, 52, p, "\n".join(parts))


def build_scrollbar_svg(p: Palette) -> str:
    """Minimalist rounded pill scrollbar."""
    thumb_base = p.faint
    parts = [
        make_rounded_9slice("slider-", 10, 10, 3, 12, fill_attr=f'fill="{thumb_base}"', opacity=0.45),
        make_rounded_9slice("mouseover-slider-", 40, 10, 3, 12, fill_attr=direct_fill(p, "ColorScheme-Highlight", p.accent), opacity=0.72),
        make_rounded_9slice("sunken-slider-", 70, 10, 3, 12, fill_attr=direct_fill(p, "ColorScheme-Highlight", p.accent), opacity=0.95),
        make_rounded_9slice("background-vertical-", 10, 38, 3, 12, fill_attr='fill="none"'),
        make_rounded_9slice("background-horizontal-", 40, 38, 3, 12, fill_attr='fill="none"'),
        '  <rect id="hint-scrollbar-size" inkscape:label="#hint-scrollbar-size" x="70" y="38" width="8" height="8" fill="#ff00ff" opacity="0.0"/>',
    ]
    return wrap_svg(102, 66, p, "\n".join(parts))


def build_radiobutton_svg(p: Palette) -> str:
    """Tokamak radio button: recessed well when off, solid accent ring with crisp white inner dot when on."""
    well = direct_fill(p, "ColorScheme-ViewBackground", p.well_bg)
    hl = direct_fill(p, "ColorScheme-Highlight", p.accent)
    normal_bd = "rgba(255,255,255,0.26)" if p.is_dark else "rgba(15,21,32,0.24)"
    body = f"""  <g id="normal" inkscape:label="#normal">
    <circle cx="12" cy="12" r="8" {well} stroke="{normal_bd}" stroke-width="1.2"/>
  </g>
  <g id="hover" inkscape:label="#hover">
    <circle cx="34" cy="12" r="8" {well} stroke="{p.accent}" stroke-width="1.2"/>
  </g>
  <g id="focus" inkscape:label="#focus">
    <circle cx="56" cy="12" r="9.5" fill="none" stroke="{p.accent}" stroke-width="1.2" opacity="0.55"/>
    <circle cx="56" cy="12" r="8" {well} stroke="{p.accent}" stroke-width="1"/>
  </g>
  <g id="checked" inkscape:label="#checked">
    <circle cx="78" cy="12" r="8" {hl}/>
    <circle cx="78" cy="12" r="3" fill="#ffffff"/>
  </g>
  <g id="symbol" inkscape:label="#symbol">
    <circle cx="100" cy="12" r="8" {hl}/>
    <circle cx="100" cy="12" r="3" fill="#ffffff"/>
  </g>
  <rect id="hint-size" inkscape:label="#hint-size" x="114" y="4" width="18" height="18" fill="#ff00ff" opacity="0.0"/>"""
    return wrap_svg(140, 28, p, body)


def build_checkmarks_svg(p: Palette) -> str:
    """Crisp rounded checkmark & radio dot."""
    hl = direct_fill(p, "ColorScheme-Highlight", p.accent)
    body = f"""  <g id="checkbox" inkscape:label="#checkbox">
    <rect x="2" y="2" width="16" height="16" rx="4.5" {hl}/>
    <path d="M 6,10.2 L 8.8,13 L 14,7.2" fill="none" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <g id="radiobutton" inkscape:label="#radiobutton">
    <circle cx="32" cy="10" r="8" {hl}/>
    <circle cx="32" cy="10" r="3" fill="#ffffff"/>
  </g>"""
    return wrap_svg(48, 22, p, body)


def build_pager_svg(p: Palette) -> str:
    hl = direct_fill(p, "ColorScheme-Highlight", p.accent)
    parts = [
        make_rounded_9slice("normal-", 6, 6, 3, 12, fill_attr=direct_fill(p, "ColorScheme-ViewBackground", p.well_bg), border_color=p.well_border),
        make_rounded_9slice("hover-", 34, 6, 3, 12, fill_attr=f'fill="{p.accent_soft_fill}"', border_color=p.accent_soft_border),
        make_rounded_9slice("active-", 62, 6, 3, 12, fill_attr=hl, rim_color="rgba(255,255,255,0.25)"),
        '  <rect id="hint-stretch-borders" inkscape:label="#hint-stretch-borders" x="88" y="6" width="2" height="2" fill="#00ff00" opacity="0.0"/>',
    ]
    return wrap_svg(96, 34, p, "\n".join(parts))


def build_toolbar_svg(p: Palette) -> str:
    return wrap_svg(
        60, 50, p,
        make_rounded_9slice(
            "", 8, 8, 6, 16,
            fill_attr=direct_fill(p, "ColorScheme-HeaderBackground", p.frost_fill),
            border_color=p.frost_border, rim_color=p.frost_rim,
            opacity=0.88,
            hints=(4, 6, 4, 6),
            include_stretch_hint=True,
        ),
    )


def build_arrows_svg(p: Palette) -> str:
    """Tokamak 1px round-end symbolic chevrons on pixel grid."""
    stroke = direct_fill(p, "ColorScheme-Text", p.ink).replace("fill=", "stroke=")
    s = stroke.replace('fill="none"', '')
    # use inline style color class cleanly
    cls = 'class="ColorScheme-Text" ' if p.adaptive else ''
    col = "currentColor" if p.adaptive else p.ink
    body = f"""  <g id="up-arrow" inkscape:label="#up-arrow" transform="translate(0,0)">
    <rect x="0" y="0" width="14" height="14" fill="none"/>
    <path {cls}d="M 3.5,8.5 L 7,5 L 10.5,8.5" fill="none" stroke="{col}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <g id="right-arrow" inkscape:label="#right-arrow" transform="translate(16,0)">
    <rect x="0" y="0" width="14" height="14" fill="none"/>
    <path {cls}d="M 5.5,3.5 L 9,7 L 5.5,10.5" fill="none" stroke="{col}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <g id="down-arrow" inkscape:label="#down-arrow" transform="translate(32,0)">
    <rect x="0" y="0" width="14" height="14" fill="none"/>
    <path {cls}d="M 3.5,5.5 L 7,9 L 10.5,5.5" fill="none" stroke="{col}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <g id="left-arrow" inkscape:label="#left-arrow" transform="translate(48,0)">
    <rect x="0" y="0" width="14" height="14" fill="none"/>
    <path {cls}d="M 8.5,3.5 L 5,7 L 8.5,10.5" fill="none" stroke="{col}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>
  </g>"""
    return wrap_svg(64, 14, p, body)


def build_line_svg(p: Palette) -> str:
    body = f"""  <rect id="horizontal-line" inkscape:label="#horizontal-line" x="4" y="8" width="40" height="1" fill="{p.well_border}"/>
  <rect id="vertical-line" inkscape:label="#vertical-line" x="8" y="14" width="1" height="40" fill="{p.well_border}"/>"""
    return wrap_svg(50, 60, p, body)


def build_glowbar_svg(p: Palette) -> str:
    hl = direct_fill(p, "ColorScheme-Highlight", p.accent)
    return wrap_svg(
        52, 52, p,
        make_rounded_9slice("", 8, 8, 4, 12, fill_attr=hl, opacity=0.75, hints=(2, 2, 2, 2)),
    )


def build_busywidget_svg(p: Palette) -> str:
    """Tokamak-inspired concentric orbital plasma rings spinner."""
    c1 = p.accent
    c2 = p.negative
    body = f"""  <g id="busywidget" inkscape:label="#busywidget" transform="translate(0,0)">
    <rect x="0" y="0" width="32" height="32" fill="none"/>
    <ellipse cx="16" cy="16" rx="11" ry="7.5" transform="rotate(-18 16 16)" fill="none" stroke="{c1}" stroke-width="1.5" stroke-dasharray="42 20" stroke-linecap="round"/>
    <ellipse cx="16" cy="16" rx="6.5" ry="10.5" transform="rotate(24 16 16)" fill="none" stroke="{c2}" stroke-width="1.4" stroke-dasharray="28 18" stroke-linecap="round" opacity="0.88"/>
  </g>
  <g id="22-22-busywidget" inkscape:label="#22-22-busywidget" transform="translate(36,5)">
    <rect x="0" y="0" width="22" height="22" fill="none"/>
    <circle cx="11" cy="11" r="8" fill="none" stroke="{c1}" stroke-width="1.5" stroke-dasharray="30 18" stroke-linecap="round"/>
    <circle cx="11" cy="11" r="4.5" fill="none" stroke="{c2}" stroke-width="1.3" stroke-dasharray="14 14" stroke-linecap="round" opacity="0.88"/>
  </g>
  <g id="16-16-busywidget" inkscape:label="#16-16-busywidget" transform="translate(64,8)">
    <rect x="0" y="0" width="16" height="16" fill="none"/>
    <circle cx="8" cy="8" r="5.5" fill="none" stroke="{c1}" stroke-width="1.4" stroke-dasharray="20 14" stroke-linecap="round"/>
  </g>
  <g id="paused" inkscape:label="#paused" transform="translate(86,5)">
    <rect x="0" y="0" width="22" height="22" fill="none"/>
    <rect x="7" y="6" width="3" height="10" rx="1" fill="{p.muted}"/>
    <rect x="12" y="6" width="3" height="10" rx="1" fill="{p.muted}"/>
  </g>"""
    return wrap_svg(114, 34, p, body)


def build_configuration_icons_svg(p: Palette) -> str:
    """Minimal 1px round-end Tokamak symbolic config icons (16x16, 12px drawing box, 2px margin)."""
    col = "currentColor" if p.adaptive else p.ink
    cls = 'class="ColorScheme-Text" ' if p.adaptive else ''
    st = f'fill="none" stroke="{col}" stroke-width="1.15" stroke-linecap="round" stroke-linejoin="round"'
    icons = {
        "close": f'<path {cls}d="M 4.5,4.5 L 11.5,11.5 M 11.5,4.5 L 4.5,11.5" {st}/>',
        "configure": f'<circle {cls}cx="8" cy="8" r="2.5" {st}/><circle {cls}cx="8" cy="8" r="5.5" {st} stroke-dasharray="2.5 2.5"/>',
        "add": f'<path {cls}d="M 8,3.5 L 8,12.5 M 3.5,8 L 12.5,8" {st}/>',
        "remove": f'<path {cls}d="M 3.5,8 L 12.5,8" {st}/>',
        "delete": f'<path {cls}d="M 4,5 L 12,5 M 6,5 L 6,3.5 L 10,3.5 L 10,5 M 5,5 L 5.5,12.5 L 10.5,12.5 L 11,5" {st}/>',
        "menu": f'<path {cls}d="M 3.5,4.5 L 12.5,4.5 M 3.5,8 L 12.5,8 M 3.5,11.5 L 12.5,11.5" {st}/>',
        "collapse": f'<path {cls}d="M 4.5,9.5 L 8,6 L 11.5,9.5" {st}/>',
        "restore": f'<path {cls}d="M 4.5,6.5 L 8,10 L 11.5,6.5" {st}/>',
        "maximize": f'<rect {cls}x="4" y="4" width="8" height="8" rx="1.2" {st}/>',
        "unmaximize": f'<rect {cls}x="3.5" y="5.5" width="7" height="7" rx="1" {st}/><path {cls}d="M 5.5,5.5 L 5.5,3.5 L 12.5,3.5 L 12.5,10.5 L 10.5,10.5" {st}/>',
        "move": f'<path {cls}d="M 8,2.5 L 8,13.5 M 2.5,8 L 13.5,8 M 6,4.5 L 8,2.5 L 10,4.5 M 6,11.5 L 8,13.5 L 10,11.5 M 4.5,6 L 2.5,8 L 4.5,10 M 11.5,6 L 13.5,8 L 11.5,10" {st}/>',
        "help": f'<circle {cls}cx="8" cy="8" r="5.5" {st}/><path {cls}d="M 6.5,6.3 C 6.5,5.2 9.5,5.2 9.5,6.5 C 9.5,7.6 8,7.9 8,9" {st}/><circle {cls}cx="8" cy="11" r="0.6" fill="{col}"/>',
        "rotate": f'<path {cls}d="M 12,8 A 4,4 0 1 1 10.5,4.9 M 12.2,3 L 10.5,5 L 12.8,5.6" {st}/>',
        "filter": f'<path {cls}d="M 3,4 L 13,4 L 9.2,8.5 L 9.2,12.5 L 6.8,11.5 L 6.8,8.5 Z" {st}/>',
        "size-vertical": f'<path {cls}d="M 8,3 L 8,13 M 5.5,5.5 L 8,3 L 10.5,5.5 M 5.5,10.5 L 8,13 L 10.5,10.5" {st}/>',
        "size-horizontal": f'<path {cls}d="M 3,8 L 13,8 M 5.5,5.5 L 3,8 L 5.5,10.5 M 10.5,5.5 L 13,8 L 10.5,10.5" {st}/>',
        "size-diagonal-tl2br": f'<path {cls}d="M 4,4 L 12,12 M 4,7 L 4,4 L 7,4 M 12,9 L 12,12 L 9,12" {st}/>',
        "size-diagonal-tr2bl": f'<path {cls}d="M 12,4 L 4,12 M 9,4 L 12,4 L 12,7 M 7,12 L 4,12 L 4,9" {st}/>',
        "status": f'<circle {cls}cx="8" cy="8" r="5.5" {st}/><path {cls}d="M 8,7.2 L 8,11" {st}/><circle {cls}cx="8" cy="5.2" r="0.6" fill="{col}"/>',
        "showbackground": f'<rect {cls}x="3" y="3.5" width="10" height="9" rx="1.5" {st}/><path {cls}d="M 4,10.5 L 6.8,7.8 L 9,10 L 10.6,8.5 L 12,10.5" {st}/>',
        "return-to-source": f'<path {cls}d="M 12,5 L 12,9.5 L 4,9.5 M 6.5,7 L 4,9.5 L 6.5,12" {st}/>',
    }
    chunks = []
    for i, (name, xml) in enumerate(icons.items()):
        x = (i % 7) * 20
        y = (i // 7) * 20
        chunks.append(
            f'  <g id="{name}" inkscape:label="#{name}" transform="translate({x},{y})">\n'
            f'    <rect x="0" y="0" width="16" height="16" fill="none"/>\n'
            f'    {xml}\n  </g>'
        )
    return wrap_svg(144, 64, p, "\n".join(chunks))


def build_actionbutton_svg(p: Palette) -> str:
    """Round Glaze action buttons used in Plasma edit/applet overlays."""
    chunks = []
    for row, sz in enumerate([24, 22, 16]):
        y = 6 + row * 30
        c = sz / 2
        rad = sz / 2 - 1
        for col_i, (state, fill, border) in enumerate([
            ("normal", p.glaze_bg, p.glaze_border),
            ("hover", p.glaze_hover_bg, p.glaze_hover_border),
            ("focus", p.accent_soft_fill, p.accent),
            ("pressed", p.glaze_press_bg, p.glaze_press_border),
        ]):
            x = 6 + col_i * 30
            eid = f"{sz}-{sz}-{state}"
            chunks.append(
                f'  <g id="{eid}" inkscape:label="#{eid}" transform="translate({x},{y})">\n'
                f'    <circle cx="{c}" cy="{c}" r="{rad}" fill="{fill}" stroke="{border}" stroke-width="1"/>\n'
                f'  </g>'
            )
    return wrap_svg(132, 96, p, "\n".join(chunks))


# ---------------------------------------------------------------------------
# Aurorae Window Decorations (Tokamak rounded Frost header + v ^ × controls!)
# ---------------------------------------------------------------------------

def build_aurorae_decoration_svg(p: Palette) -> str:
    r = 12
    c = 36
    pad = 16
    sdefs, sbody = make_shadow_9slice(
        "shadow_tmp-", 0, 0, pad, c, p.shadow_rgb, p.shadow_alpha * 0.9, pad, "aursh"
    )
    # Build Aurorae decoration frame WITH integrated 12px rounded top+bottom corners, Frost tint, and shadow bleed.
    # For Aurorae, each prefix (decoration, decoration-inactive) has its own 9-slice including shadow padding.
    def aur_frame(prefix: str, ox: float, oy: float, bg_fill: str, bg_op: float, border: str, rim: str, shadow_op: float) -> str:
        # Outer box size = (pad + r) + c + (pad + r)
        # We draw clean corner arcs + edges + outer shadow rectangles
        edge = pad + r  # total corner slice dimension
        total = 2 * edge + c
        # Shadow layer behind frame (using rounded rect clipped by slice? Simpler: exact full rounded rect inside a viewBox-safe group via clip-free concentric rounded rects!)
        def layered_rounded_shadow(sx: float, sy: float, sw: float, sh: float, sr: float, alpha: float) -> str:
            # 6 smooth concentric strokes simulate a crisp Gaussian window shadow with zero <filter>!
            out = []
            for k in range(1, 7):
                a = alpha * ((7 - k) / 18.0)
                ex = k * 2.2
                out.append(
                    f'      <rect x="{sx-ex:.1f}" y="{sy-ex+2.5:.1f}" width="{sw+2*ex:.1f}" height="{sh+2*ex:.1f}" '
                    f'rx="{sr+ex:.1f}" ry="{sr+ex:.1f}" fill="{rgba_css(p.shadow_rgb, a)}"/>'
                )
            return "\n".join(out)

        # Actually KSvg slices each ID independently; draw the complete rounded rect in each slice's clipPath OR direct exact coordinates
        inner_x = ox + pad
        inner_y = oy + pad
        inner_w = 2 * r + c
        inner_h = 2 * r + c
        shadow_xml = layered_rounded_shadow(inner_x, inner_y, inner_w, inner_h, r, shadow_op)
        # Unique clip IDs per slice (safe in KWin Aurorae & QtSvg)
        defs_local = []
        slices = [
            ("topleft", ox, oy, edge, edge),
            ("top", ox + edge, oy, c, edge),
            ("topright", ox + edge + c, oy, edge, edge),
            ("left", ox, oy + edge, edge, c),
            ("center", ox + edge, oy + edge, c, c),
            ("right", ox + edge + c, oy + edge, edge, c),
            ("bottomleft", ox, oy + edge + c, edge, edge),
            ("bottom", ox + edge, oy + edge + c, c, edge),
            ("bottomright", ox + edge + c, oy + edge + c, edge, edge),
        ]
        slice_xml = []
        for sname, sx, sy, sw, sh in slices:
            cid = f"{prefix}-{sname}-clip"
            defs_local.append(f'    <clipPath id="{cid}"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}"/></clipPath>')
            rim_line = (
                f'      <rect x="{inner_x+1}" y="{inner_y+1}" width="{inner_w-2}" height="{inner_h-2}" rx="{r-1}" ry="{r-1}" '
                f'fill="none" stroke="{rim}" stroke-width="1"/>'
            ) if rim else ""
            slice_xml.append(
                f'  <g id="{prefix}-{sname}" inkscape:label="#{prefix}-{sname}" clip-path="url(#{cid})">\n'
                f'{shadow_xml}\n'
                f'      <rect x="{inner_x}" y="{inner_y}" width="{inner_w}" height="{inner_h}" rx="{r}" ry="{r}" '
                f'fill="{bg_fill}" fill-opacity="{bg_op:.3f}"/>\n'
                f'      <rect x="{inner_x+0.5}" y="{inner_y+0.5}" width="{inner_w-1}" height="{inner_h-1}" rx="{r-0.5}" ry="{r-0.5}" '
                f'fill="none" stroke="{border}" stroke-width="1"/>\n'
                f'{rim_line}\n'
                f'  </g>'
            )
        return "\n".join(defs_local), "\n".join(slice_xml)

    d1, b1 = aur_frame("decoration", 8, 8, p.frost_fill, p.frost_alpha, p.frost_border, p.frost_rim, p.shadow_alpha)
    d2, b2 = aur_frame("decoration-inactive", 120, 8, p.pastel_sidebar, 0.94, p.well_border, p.frost_rim if not p.is_dark else "rgba(255,255,255,0.06)", p.shadow_alpha * 0.55)
    # Blur mask matching exact inner rounded rect (shifted directly by +112)
    mask_y_off = 112
    mask_x, mask_y = 8 + pad, 8 + pad + mask_y_off
    mask_w, mask_h = 2 * r + c, 2 * r + c
    mask_parts = []
    mask_defs = []
    edge = pad + r
    for sname, sx, sy, sw, sh in [
        ("topleft", 8, 8 + mask_y_off, edge, edge),
        ("top", 8 + edge, 8 + mask_y_off, c, edge),
        ("topright", 8 + edge + c, 8 + mask_y_off, edge, edge),
        ("left", 8, 8 + edge + mask_y_off, edge, c),
        ("center", 8 + edge, 8 + edge + mask_y_off, c, c),
        ("right", 8 + edge + c, 8 + edge + mask_y_off, edge, c),
        ("bottomleft", 8, 8 + edge + c + mask_y_off, edge, edge),
        ("bottom", 8 + edge, 8 + edge + c + mask_y_off, c, edge),
        ("bottomright", 8 + edge + c, 8 + edge + c + mask_y_off, edge, edge),
    ]:
        cid = f"mask-{sname}-clip"
        mask_defs.append(f'    <clipPath id="{cid}"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}"/></clipPath>')
        mask_parts.append(
            f'  <g id="mask-{sname}" inkscape:label="#mask-{sname}" clip-path="url(#{cid})">\n'
            f'    <rect x="{mask_x}" y="{mask_y}" width="{mask_w}" height="{mask_h}" rx="{r}" ry="{r}" fill="#000000"/>\n'
            f'  </g>'
        )
    # Maximized solid flat strip
    maximized = (
        f'  <rect id="decoration-maximized-center" inkscape:label="#decoration-maximized-center" x="120" y="128" width="40" height="40" fill="{p.frost_fill}" fill-opacity="0.96"/>\n'
        f'  <rect id="decoration-maximized-inactive-center" inkscape:label="#decoration-maximized-inactive-center" x="170" y="128" width="40" height="40" fill="{p.pastel_sidebar}" fill-opacity="0.98"/>'
    )
    all_defs = "\n".join([d1, d2] + mask_defs)
    all_body = "\n".join([b1, b2] + mask_parts + [maximized])
    return wrap_svg(230, 224, p, all_body, defs=all_defs)


def build_aurorae_button_svg(p: Palette, btn_type: str) -> str:
    """Tokamak minimalist 1px round-end window controls: v (min), ^ (max), × (close), etc."""
    glyph_map = {
        "close": '<path d="M 8,8 L 16,16 M 16,8 L 8,16" {st}/>',
        "minimize": '<path d="M 7.5,10.5 L 12,15 L 16.5,10.5" {st}/>',
        "maximize": '<path d="M 7.5,14 L 12,9.5 L 16.5,14" {st}/>',
        "restore": '<path d="M 8,11 L 12,7 L 16,11 M 8,13.5 L 12,17.5 L 16,13.5" {st}/>',
        "alldesktops": '<circle cx="12" cy="12" r="3" {st}/><circle cx="12" cy="12" r="6" {st} opacity="0.45"/>',
        "keepabove": '<path d="M 7.5,14.5 L 12,10 L 16.5,14.5 M 7.5,10 L 12,5.5 L 16.5,10" {st}/>',
        "keepbelow": '<path d="M 7.5,9.5 L 12,14 L 16.5,9.5 M 7.5,14 L 12,18.5 L 16.5,14" {st}/>',
        "shade": '<path d="M 7,8.5 L 17,8.5 M 8.5,14.5 L 12,11 L 15.5,14.5" {st}/>',
        "help": '<path d="M 9.8,9.8 C 9.8,8.2 14.2,8.2 14.2,10.1 C 14.2,11.6 12,12 12,13.4" {st}/><circle cx="12" cy="16" r="0.7" fill="{col}"/>',
    }
    raw = glyph_map[btn_type]

    def state_group(eid: str, x: int, bg: Optional[str], border: Optional[str], col: str, op: float = 1.0) -> str:
        st = f'fill="none" stroke="{col}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"'
        plate = (
            f'    <rect x="2" y="2" width="20" height="20" rx="6" fill="{bg}" stroke="{border}" stroke-width="1"/>\n'
            if bg else '    <rect x="0" y="0" width="24" height="24" fill="none"/>\n'
        )
        return (
            f'  <g id="{eid}" inkscape:label="#{eid}" transform="translate({x},0)" opacity="{op:.2f}">\n'
            f'{plate}'
            f'    {raw.format(st=st, col=col)}\n'
            f'  </g>'
        )

    hover_bg = rgba_css((201, 45, 100) if not p.is_dark else (255, 111, 156), 0.16) if btn_type == "close" else p.accent_soft_fill
    hover_bd = p.negative if btn_type == "close" else p.accent_soft_border
    hover_col = p.negative if btn_type == "close" else p.ink
    press_bg = p.negative if btn_type == "close" else p.accent

    groups = [
        state_group("active-center", 0, None, None, p.muted),
        state_group("hover-center", 28, hover_bg, hover_bd, hover_col),
        state_group("pressed-center", 56, press_bg, press_bg, "#ffffff"),
        state_group("inactive-center", 84, None, None, p.faint, 0.72),
        state_group("hover-inactive-center", 112, hover_bg, hover_bd, hover_col, 0.90),
        state_group("pressed-inactive-center", 140, press_bg, press_bg, "#ffffff", 0.95),
        state_group("deactivated-center", 168, None, None, p.faint, 0.35),
        state_group("deactivated-inactive-center", 196, None, None, p.faint, 0.25),
    ]
    return wrap_svg(220, 24, p, "\n".join(groups))


def generate_aurorae_theme(out_dir: Path, p: Palette) -> None:
    folder_name = "TokamakLight" if not p.is_dark else "TokamakDark"
    tdir = out_dir / "aurorae" / folder_name
    tdir.mkdir(parents=True, exist_ok=True)

    meta_desktop = f"""[Desktop Entry]
Name={p.name}
Comment=Tokamak-inspired rounded Frost window decoration with minimalist chevron controls
X-KDE-PluginInfo-Author={AUTHOR}
X-KDE-PluginInfo-Email=tokamak@example.com
X-KDE-PluginInfo-Name={folder_name}
X-KDE-PluginInfo-Version={VERSION}
X-KDE-PluginInfo-Website={WEBSITE}
X-KDE-PluginInfo-License=CC-BY-SA-4.0
X-KDE-PluginInfo-EnabledByDefault=true
"""
    meta_json = json.dumps({
        "KPlugin": {
            "Authors": [{"Name": AUTHOR}],
            "Description": f"{p.name} rounded Frost window decoration with minimalist chevron controls",
            "Id": folder_name,
            "License": "CC-BY-SA-4.0",
            "Name": p.name,
            "Version": VERSION,
            "Website": WEBSITE,
        }
    }, indent=2) + "\n"

    active_txt = f"{rgb_str(p.ink)},255"
    inactive_txt = f"{rgb_str(p.muted)},255"
    rc = f"""[General]
TitleAlignment=Center
TitleVerticalAlignment=Center
Animation=120
ActiveTextColor={active_txt}
InactiveTextColor={inactive_txt}
UseTextShadow=false
LeftButtons=M
RightButtons=IAX
Shadow=true
DecorationPosition=0

[Layout]
BorderLeft=0
BorderRight=0
BorderBottom=0
BorderTop=0
TitleEdgeTop=6
TitleEdgeBottom=6
TitleEdgeLeft=10
TitleEdgeRight=10
TitleEdgeTopMaximized=2
TitleEdgeBottomMaximized=2
TitleEdgeLeftMaximized=8
TitleEdgeRightMaximized=8
TitleBorderLeft=8
TitleBorderRight=8
TitleHeight=24
ButtonWidth=24
ButtonHeight=24
ButtonSpacing=4
ButtonMarginTop=0
ExplicitButtonSpacer=8
PaddingTop=16
PaddingBottom=16
PaddingRight=16
PaddingLeft=16
"""
    write_text(tdir / "metadata.desktop", meta_desktop)
    write_text(tdir / "metadata.json", meta_json)
    write_text(tdir / f"{folder_name}rc", rc)
    write_text(tdir / "decoration.svg", build_aurorae_decoration_svg(p))
    for bt in ["close", "minimize", "maximize", "restore", "alldesktops", "keepabove", "keepbelow", "shade", "help"]:
        write_text(tdir / f"{bt}.svg", build_aurorae_button_svg(p, bt))


# ---------------------------------------------------------------------------
# Plasma Style Assembly
# ---------------------------------------------------------------------------

def generate_plasma_style(out_dir: Path, p: Palette) -> None:
    sdir = out_dir / "desktoptheme" / p.slug
    sdir.mkdir(parents=True, exist_ok=True)

    desc = (
        "Adaptive Tokamak Plasma 6 style following your system color scheme & wallpaper accent"
        if p.adaptive else
        f"Tokamak-inspired {p.name} Plasma 6 style with Pastel, Wells, Frost (90% blur+contrast), and Glaze materials"
    )
    meta = {
        "KPlugin": {
            "Authors": [{"Name": AUTHOR}],
            "Category": "",
            "Description": desc,
            "EnabledByDefault": True,
            "Id": p.slug,
            "License": "CC-BY-SA-4.0",
            "Name": p.name,
            "Version": VERSION,
            "Website": WEBSITE,
        },
        "X-Plasma-API": "5.0",
    }
    write_text(sdir / "metadata.json", json.dumps(meta, indent=2) + "\n")

    ct, ci, cs = p.contrast_cfg
    plasmarc = f"""[Settings]
FallbackTheme=breeze-{'dark' if p.is_dark else 'light'}

[ContrastEffect]
enabled=true
contrast={ct}
intensity={ci}
saturation={cs}

[BlurBehindEffect]
enabled=true
"""
    write_text(sdir / "plasmarc", plasmarc)

    if not p.adaptive:
        write_text(sdir / "colors", generate_colors_file(p, include_effects=False))

    # Dialogs (Frost 90% over blur + contrast)
    write_text(sdir / "dialogs" / "background.svg", build_dialog_or_tooltip_svg(p, 12, p.frost_alpha, 16, 1.0))
    write_text(sdir / "solid" / "dialogs" / "background.svg", build_dialog_or_tooltip_svg(p, 12, 1.0, 16, 1.0, solid=True))
    write_text(sdir / "opaque" / "dialogs" / "background.svg", build_dialog_or_tooltip_svg(p, 2, 1.0, 8, 0.4, sharp=True, solid=True))

    # Panel & Tooltip fallbacks
    write_text(sdir / "widgets" / "panel-background.svg", build_panel_background_svg(p))
    write_text(sdir / "solid" / "widgets" / "panel-background.svg", build_panel_background_svg(p, solid=True))
    write_text(sdir / "opaque" / "widgets" / "panel-background.svg", build_panel_background_svg(p, solid=True, sharp=True))

    write_text(sdir / "widgets" / "tooltip.svg", build_dialog_or_tooltip_svg(p, 10, p.frost_alpha, 14, 0.90))
    write_text(sdir / "solid" / "widgets" / "tooltip.svg", build_dialog_or_tooltip_svg(p, 10, 1.0, 14, 0.90, solid=True))
    write_text(sdir / "opaque" / "widgets" / "tooltip.svg", build_dialog_or_tooltip_svg(p, 2, 1.0, 6, 0.4, sharp=True, solid=True))

    # Core widgets
    widgets = {
        "background.svg": build_widget_background_svg(p, translucent=False),
        "translucentbackground.svg": build_widget_background_svg(p, translucent=True),
        "plasmoidheading.svg": build_plasmoidheading_svg(p),
        "button.svg": build_button_svg(p),
        "lineedit.svg": build_lineedit_svg(p),
        "frame.svg": build_frame_svg(p),
        "viewitem.svg": build_viewitem_svg(p),
        "listitem.svg": build_listitem_svg(p),
        "menubaritem.svg": build_menubaritem_svg(p),
        "tasks.svg": build_tasks_svg(p),
        "tabbar.svg": build_tabbar_svg(p),
        "slider.svg": build_slider_svg(p),
        "bar_meter_horizontal.svg": build_bar_meter_svg(p, vertical=False),
        "bar_meter_vertical.svg": build_bar_meter_svg(p, vertical=True),
        "scrollbar.svg": build_scrollbar_svg(p),
        "radiobutton.svg": build_radiobutton_svg(p),
        "checkmarks.svg": build_checkmarks_svg(p),
        "pager.svg": build_pager_svg(p),
        "toolbar.svg": build_toolbar_svg(p),
        "arrows.svg": build_arrows_svg(p),
        "line.svg": build_line_svg(p),
        "glowbar.svg": build_glowbar_svg(p),
        "busywidget.svg": build_busywidget_svg(p),
        "configuration-icons.svg": build_configuration_icons_svg(p),
        "actionbutton.svg": build_actionbutton_svg(p),
    }
    for fname, content in widgets.items():
        write_text(sdir / "widgets" / fname, content)


# ---------------------------------------------------------------------------
# Plasma 6 Global Themes (Look and Feel)
# ---------------------------------------------------------------------------

def generate_look_and_feel(out_dir: Path, p: Palette) -> None:
    variant = "light" if not p.is_dark else "dark"
    pkg_id = f"org.tokamak.{variant}"
    scheme_id = "TokamakLight" if not p.is_dark else "TokamakDark"
    deco_id = "TokamakLight" if not p.is_dark else "TokamakDark"
    ldir = out_dir / "look-and-feel" / pkg_id
    ldir.mkdir(parents=True, exist_ok=True)

    meta = {
        "KPackageStructure": "Plasma/LookAndFeel",
        "KPlugin": {
            "Authors": [{"Name": AUTHOR}],
            "Description": f"Global Plasma 6 theme based on the Tokamak design specification ({p.name})",
            "Id": pkg_id,
            "License": "CC-BY-SA-4.0",
            "Name": p.name,
            "ServiceTypes": ["Plasma/LookAndFeel"],
            "Version": VERSION,
            "Website": WEBSITE,
        },
        "X-Plasma-APIVersion": "2",
    }
    write_text(ldir / "metadata.json", json.dumps(meta, indent=2) + "\n")

    defaults = f"""[kdeglobals][General]
ColorScheme={scheme_id}

[kdeglobals][Icons]
Theme={'breeze' if not p.is_dark else 'breeze-dark'}

[kdeglobals][KDE]
widgetStyle=Breeze

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=__aurorae__svg__{deco_id}

[plasmarc][Theme]
name={p.slug}
"""
    write_text(ldir / "contents" / "defaults", defaults)

    # Floating bottom Frost panel layout script inspired by Tokamak Desktop screenshots
    layout_js = """var panel = new Panel
panel.location = "bottom"
panel.height = 44
panel.floating = true
panel.hiding = "none"

panel.addWidget("org.kde.plasma.kickoff")
panel.addWidget("org.kde.plasma.pager")
panel.addWidget("org.kde.plasma.icontasks")
panel.addWidget("org.kde.plasma.marginsseparator")
panel.addWidget("org.kde.plasma.systemtray")
panel.addWidget("org.kde.plasma.digitalclock")
panel.addWidget("org.kde.plasma.showdesktop")
"""
    write_text(ldir / "contents" / "layouts" / "org.kde.plasma.desktop-layout.js", layout_js)

    # Hand-made preview image shipped in the committed `previews/` folder
    src_preview = ROOT / "previews" / f"{pkg_id}.png"
    if src_preview.exists():
        dest_dir = ldir / "contents" / "previews"
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_preview, dest_dir / "preview.png")


# ---------------------------------------------------------------------------
# Distribution Tarball
# ---------------------------------------------------------------------------

TARBALL_TOP = "tokamak-plasma-theme"
TARBALL_DIRS = ["color-schemes", "desktoptheme", "aurorae", "look-and-feel", "preview"]
TARBALL_FILES = ["install.sh", "README.md", "scripts/generate_theme.py"]


def create_tarball() -> Path:
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    tar_path = dist / f"{TARBALL_TOP}-{VERSION}.tar.gz"
    with tarfile.open(tar_path, "w:gz", format=tarfile.GNU_FORMAT) as tf:
        for rel in sorted(TARBALL_FILES):
            tf.add(ROOT / rel, arcname=f"{TARBALL_TOP}/{rel}")
        for d in sorted(TARBALL_DIRS):
            tf.add(ROOT / d, arcname=f"{TARBALL_TOP}/{d}")
    print(f"Tarball: {tar_path} ({tar_path.stat().st_size // 1024} KB)")
    return tar_path


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate the Tokamak KDE Plasma 6 theme suite.",
    )
    parser.add_argument(
        "--tarball",
        action="store_true",
        help="Pack the generated theme into dist/tokamak-plasma-theme-<version>.tar.gz",
    )
    args = parser.parse_args()

    print("Generating Tokamak KDE Plasma 6 theme suite...")
    # Clean generated subdirs cleanly
    for sub in ["color-schemes", "desktoptheme", "aurorae", "look-and-feel"]:
        target = ROOT / sub
        if target.exists():
            shutil.rmtree(target)

    # 1. Color Schemes
    write_text(ROOT / "color-schemes" / "TokamakLight.colors", generate_colors_file(LIGHT, True))
    write_text(ROOT / "color-schemes" / "TokamakDark.colors", generate_colors_file(DARK, True))

    # 2. Plasma Styles (Light, Dark, Adaptive)
    for pal in (LIGHT, DARK, ADAPTIVE):
        generate_plasma_style(ROOT, pal)

    # 3. Aurorae Window Decorations
    for pal in (LIGHT, DARK):
        generate_aurorae_theme(ROOT, pal)

    # 4. Global Themes (Look and Feel)
    for pal in (LIGHT, DARK):
        generate_look_and_feel(ROOT, pal)

    # 5. Summary counts
    svg_count = sum(1 for _ in ROOT.rglob("*.svg"))
    print(f"Done! Generated {svg_count} SVG assets across Light, Dark, and Adaptive themes.")

    # 6. Optional distribution tarball
    if args.tarball:
        create_tarball()


if __name__ == "__main__":
    main()
