"""
batten_svg.py — Lightweight zero-dependency Python SVG builder encoding
Prof. Christopher Batten's authentic technical & academic-paper diagram style
and the cbatten.gpl palette.

Emits clean, Inkscape-editable standard SVG 1.1 (no <foreignObject>, no drop shadows,
10px Inkscape grid metadata, semantic layers, markerUnits="userSpaceOnUse",
Times New Roman & Helvetica/Arial defaults, tight paper-grade packing, auto viewBox).
"""
from __future__ import annotations
import math
import os
import re
import sys
from dataclasses import dataclass, field
from typing import List, Optional, Sequence, Tuple, Dict, Any

# ---------------------------------------------------------------------------
# Authentic cbatten.gpl Palette + Empirical Cornell BRG / ECE Corpus Siblings (V4)
# ---------------------------------------------------------------------------
PALETTE: Dict[str, str] = {
    # Exact verbatim cbatten.gpl swatches:
    #   Tier A = primary block fill workhorse (paired with sturdy 1.05-1.30px Tier D borders on white canvas!)
    #   Tier B = ONLY Green B (#ccf59f) is used on diagrams (narrow clocked regs/optimal chips);
    #            Blue B / Yellow B / Orange B / Red B are reserved for cb-plot charts (0/93 in authentic SVGs!)
    #   Tier C = strokes, orthogonal signal wires, callout arrows, metric arrows ONLY
    #   Tier D = dark matching same-hue borders (89.8% of Prof. Batten's chromatic shapes!)
    "blue_a": "#e8f6ff", "blue_b": "#9be3f5", "blue_c": "#1bb7df", "blue_d": "#004455",
    "red_a": "#fed9d9", "red_b": "#f6a79d", "red_c": "#c51717", "red_d": "#800000",
    "green_a": "#ecffd7", "green_b": "#ccf59f", "green_c": "#5ca212", "green_d": "#2b5400",
    "orange_a": "#ffedd7", "orange_b": "#f5cd9e", "orange_c": "#df851b", "orange_d": "#9e5500",
    "yellow_a": "#fffbd7", "yellow_b": "#fce94f", "yellow_c": "#dcc500", "yellow_d": "#544300",
    # Empirical Prof. Batten muted Inkscape siblings (background-phs, ece4750, toolflow, T02/T04):
    # Used for 2-level same-hue nesting (parent Tier A -> darker desaturated Step-2 child) without neon Tier B!
    "green_a_soft": "#e6f8db",
    "green_nest":   "#bee3a9",
    "green_nest_d": "#2a4c13",
    "blue_a_soft":  "#dfeeff",
    "blue_nest":    "#b7cee9",
    "blue_nest_d":  "#143255",
    "yellow_warm":  "#f7f3cc",
    "yellow_nest":  "#decd87",
    "yellow_gold":  "#d5cd7c",
    "orange_nest":  "#f0cca4",
    "red_nest":     "#eeb5b5",
    "cornell_red":  "#b31b1b",
    # Control wire blue (observed across ECE 4750 datapaths; softer & far more legible than cyan Blue C)
    "ctrl_blue": "#4588d6",
    "ctrl_blue_deep": "#1b75bc",
    # Neutrals (including background-phs #f2f2f2/#5c5c5c caches and big.VLITTLE grayscale tiers)
    "white": "#ffffff",
    "black": "#000000",
    "gray_bg": "#f2f2f2",
    "gray_light": "#e6e6e6",
    "gray_tint": "#cccccc",
    "gray_mid": "#a6a6a6",
    "gray_divider": "#8c8c8c",
    "gray_stroke": "#5c5c5c",
    "gray_dark": "#404040",
    # Stage bands (white preferred for clean containers; Tier A / light gray optional)
    "band_white": "#ffffff",
    "band_blue": "#e8f6ff",
    "band_green": "#ecffd7",
    "band_yellow": "#fffbd7",
    "band_orange": "#ffedd7",
    "band_red": "#fed9d9",
    "band_gray": "#f2f2f2",
}

STYLES: Dict[str, Dict[str, str]] = {
    "neutral":       {"fill": PALETTE["white"],       "stroke": PALETTE["black"],        "text": PALETTE["black"]},
    "gray_bg":       {"fill": PALETTE["gray_bg"],     "stroke": PALETTE["black"],        "text": PALETTE["black"]},
    "gray_cache":    {"fill": PALETTE["gray_bg"],     "stroke": PALETTE["gray_stroke"],  "text": PALETTE["black"]},
    "gray":          {"fill": PALETTE["gray_light"],  "stroke": PALETTE["black"],        "text": PALETTE["black"]},
    "gray_tint":     {"fill": PALETTE["gray_tint"],   "stroke": PALETTE["black"],        "text": PALETTE["black"]},
    "gray_mid":      {"fill": PALETTE["gray_mid"],    "stroke": PALETTE["black"],        "text": PALETTE["black"]},
    # Primary Grouped Block Styles (V4 Authentic Workhorse = Tier A fill + sturdy Tier D dark border!)
    "green":         {"fill": PALETTE["green_a"],     "stroke": PALETTE["green_d"],      "text": PALETTE["black"]},
    "green_a":       {"fill": PALETTE["green_a"],     "stroke": PALETTE["green_d"],      "text": PALETTE["black"]},
    "sram":          {"fill": PALETTE["green_a"],     "stroke": PALETTE["green_d"],      "text": PALETTE["black"]},
    "blue":          {"fill": PALETTE["blue_a"],      "stroke": PALETTE["blue_d"],       "text": PALETTE["black"]},
    "blue_a":        {"fill": PALETTE["blue_a"],      "stroke": PALETTE["blue_d"],       "text": PALETTE["black"]},
    "control":       {"fill": PALETTE["blue_a"],      "stroke": PALETTE["blue_d"],       "text": PALETTE["black"]},
    "yellow":        {"fill": PALETTE["yellow_a"],    "stroke": PALETTE["yellow_d"],     "text": PALETTE["black"]},
    "yellow_a":      {"fill": PALETTE["yellow_a"],    "stroke": PALETTE["yellow_d"],     "text": PALETTE["black"]},
    "yellow_warm":   {"fill": PALETTE["yellow_warm"], "stroke": PALETTE["yellow_d"],     "text": PALETTE["black"]},
    "tool":          {"fill": PALETTE["yellow_warm"], "stroke": PALETTE["yellow_d"],     "text": PALETTE["black"]},
    "orange":        {"fill": PALETTE["orange_a"],    "stroke": PALETTE["orange_d"],     "text": PALETTE["black"]},
    "orange_a":      {"fill": PALETTE["orange_a"],    "stroke": PALETTE["orange_d"],     "text": PALETTE["black"]},
    "interface":     {"fill": PALETTE["orange_a"],    "stroke": PALETTE["orange_d"],     "text": PALETTE["black"]},
    "red":           {"fill": PALETTE["red_a"],       "stroke": PALETTE["red_d"],        "text": PALETTE["black"]},
    "red_a":         {"fill": PALETTE["red_a"],       "stroke": PALETTE["red_d"],        "text": PALETTE["black"]},
    "highlight":     {"fill": PALETTE["red_a"],       "stroke": PALETTE["red_d"],        "text": PALETTE["black"]},
    # Sole Authentic Tier-B Workhorse: Narrow Clocked Registers / Optimal Chips (Green B + Green D)
    "reg":           {"fill": PALETTE["green_b"],     "stroke": PALETTE["green_d"],      "text": PALETTE["black"]},
    "green_b":       {"fill": PALETTE["green_b"],     "stroke": PALETTE["green_d"],      "text": PALETTE["black"]},
    "reg_sage":      {"fill": PALETTE["green_nest"],  "stroke": PALETTE["green_nest_d"], "text": PALETTE["black"]},
    # Authentic Muted Step-2 Nested Child Styles (ONLY inside Tier A parent of same hue, or stateful imul!)
    "green_nest":    {"fill": PALETTE["green_nest"],  "stroke": PALETTE["green_nest_d"], "text": PALETTE["black"]},
    "blue_nest":     {"fill": PALETTE["blue_nest"],   "stroke": PALETTE["blue_nest_d"],  "text": PALETTE["black"]},
    "yellow_nest":   {"fill": PALETTE["yellow_nest"], "stroke": PALETTE["yellow_d"],     "text": PALETTE["black"]},
    "yellow_gold":   {"fill": PALETTE["yellow_gold"], "stroke": PALETTE["yellow_d"],     "text": PALETTE["black"]},
    "orange_nest":   {"fill": PALETTE["orange_nest"], "stroke": PALETTE["orange_d"],     "text": PALETTE["black"]},
    "red_nest":      {"fill": PALETTE["red_nest"],    "stroke": PALETTE["red_d"],        "text": PALETTE["black"]},
    # White Container with Hue-Matched Tier D Border (eliminates container-darker-than-blocks inversion!)
    "frame_green":   {"fill": PALETTE["white"],       "stroke": PALETTE["green_d"],      "text": PALETTE["black"]},
    "frame_blue":    {"fill": PALETTE["white"],       "stroke": PALETTE["blue_d"],       "text": PALETTE["black"]},
    "frame_yellow":  {"fill": PALETTE["white"],       "stroke": PALETTE["yellow_d"],     "text": PALETTE["black"]},
    "frame_orange":  {"fill": PALETTE["white"],       "stroke": PALETTE["orange_d"],     "text": PALETTE["black"]},
    "frame_red":     {"fill": PALETTE["white"],       "stroke": PALETTE["red_d"],        "text": PALETTE["black"]},
    # Legacy bg_* aliases (Tier A + black border)
    "bg_green":      {"fill": PALETTE["green_a"],     "stroke": PALETTE["black"],        "text": PALETTE["black"]},
    "bg_blue":       {"fill": PALETTE["blue_a"],      "stroke": PALETTE["black"],        "text": PALETTE["black"]},
    "bg_yellow":     {"fill": PALETTE["yellow_a"],    "stroke": PALETTE["black"],        "text": PALETTE["black"]},
    "bg_orange":     {"fill": PALETTE["orange_a"],    "stroke": PALETTE["black"],        "text": PALETTE["black"]},
    "bg_red":        {"fill": PALETTE["red_a"],       "stroke": PALETTE["black"],        "text": PALETTE["black"]},
    "accent_red":    {"fill": PALETTE["red_c"],       "stroke": PALETTE["red_d"],        "text": PALETTE["white"]},
    "accent_blue":   {"fill": PALETTE["blue_c"],      "stroke": PALETTE["blue_d"],       "text": PALETTE["white"]},
    "accent_green":  {"fill": PALETTE["green_c"],     "stroke": PALETTE["green_d"],      "text": PALETTE["white"]},
    "accent_orange": {"fill": PALETTE["orange_c"],    "stroke": PALETTE["orange_d"],     "text": PALETTE["white"]},
    # Paper-Hairline styles (Tier A fills + crisp #000000 black rules — for tables, matrices, and grids!)
    "paper":           {"fill": PALETTE["white"],       "stroke": PALETTE["black"], "text": PALETTE["black"]},
    "paper_gray":      {"fill": PALETTE["gray_bg"],     "stroke": PALETTE["black"], "text": PALETTE["black"]},
    "paper_gray_dark": {"fill": PALETTE["gray_tint"],   "stroke": PALETTE["black"], "text": PALETTE["black"]},
    "paper_green":     {"fill": PALETTE["green_a"],     "stroke": PALETTE["black"], "text": PALETTE["black"]},
    "paper_green_b":   {"fill": PALETTE["green_b"],     "stroke": PALETTE["black"], "text": PALETTE["black"]},
    "paper_blue":      {"fill": PALETTE["blue_a"],      "stroke": PALETTE["black"], "text": PALETTE["black"]},
    "paper_blue_nest": {"fill": PALETTE["blue_nest"],   "stroke": PALETTE["black"], "text": PALETTE["black"]},
    "paper_yellow":    {"fill": PALETTE["yellow_warm"], "stroke": PALETTE["black"], "text": PALETTE["black"]},
    "paper_orange":    {"fill": PALETTE["orange_a"],    "stroke": PALETTE["black"], "text": PALETTE["black"]},
    "paper_red":       {"fill": PALETTE["red_a"],       "stroke": PALETTE["black"], "text": PALETTE["black"]},
}

# Authentic Batten Chromatic Priority Ladder (V4 — Empirically Verified across 93 SVGs + 110 Lecture Pages + 12 BRG Papers):
#   0 (Baseline): Pure White ("paper") / Light Gray ("gray_cache" #f2f2f2) — canvas, outer containers, combinational logic
#   1 (Primary):  Green  (block="green" #ecffd7+#2b5400, reg="reg" #ccf59f, nest="green_nest" #bee3a9)
#   2 (Peer):     Blue   (block="blue"  #e8f6ff+#004455, nest="blue_nest" #b7cee9, ctrl wire="#4588d6")
#   3 (Tertiary): Yellow (block="yellow_warm" #f7f3cc+#544300 or "yellow" #fffbd7, nest="yellow_nest" #decd87; NEVER #fce94f!)
#   4 (Boundary): Orange (block="orange"#ffedd7+#9e5500, nest="orange_nest" #f0cca4)
#   5 (Alert):    Red    (block="red"   #fed9d9+#800000, wire="red_c" #c51717) <- delta / hazard / spotlight ONLY
COLOR_PRIORITY: Tuple[str, ...] = ("green", "blue", "yellow", "orange", "red")

ACCENT_LADDER: List[Dict[str, str]] = [
    {"name": "green",  "bg_style": "green_a",     "style": "green",       "nest_style": "green_nest",  "frame_style": "frame_green",  "paper_style": "paper_green",  "fill_a": "green_a",     "fill": "green_a",     "fill_nest": "green_nest",  "fill_b": "green_b",     "stroke": "green_d",  "wire": "green_c",   "label": "green_d"},
    {"name": "blue",   "bg_style": "blue_a",      "style": "blue",        "nest_style": "blue_nest",   "frame_style": "frame_blue",   "paper_style": "paper_blue",   "fill_a": "blue_a",      "fill": "blue_a",      "fill_nest": "blue_nest",   "fill_b": "blue_nest",   "stroke": "blue_d",   "wire": "ctrl_blue", "label": "ctrl_blue"},
    {"name": "yellow", "bg_style": "yellow_warm", "style": "yellow_warm", "nest_style": "yellow_nest", "frame_style": "frame_yellow", "paper_style": "paper_yellow", "fill_a": "yellow_warm", "fill": "yellow_warm", "fill_nest": "yellow_nest", "fill_b": "yellow_nest", "stroke": "yellow_d", "wire": "yellow_d",  "label": "yellow_d"},
    {"name": "orange", "bg_style": "orange_a",    "style": "orange",      "nest_style": "orange_nest", "frame_style": "frame_orange", "paper_style": "paper_orange", "fill_a": "orange_a",    "fill": "orange_a",    "fill_nest": "orange_nest", "fill_b": "orange_nest", "stroke": "orange_d", "wire": "orange_c",  "label": "orange_d"},
    {"name": "red",    "bg_style": "red_a",       "style": "red",         "nest_style": "red_nest",    "frame_style": "frame_red",    "paper_style": "paper_red",    "fill_a": "red_a",       "fill": "red_a",       "fill_nest": "red_nest",    "fill_b": "red_nest",    "stroke": "red_d",    "wire": "red_c",     "label": "red_d"},
]

def accent_tier(rank: int) -> Dict[str, str]:
    """Return the (style, fill, wire, label) tokens for 1-based Batten color priority rank (1=Green, 2=Blue, 3=Yellow, 4=Orange, 5=Red)."""
    idx = max(0, min(len(ACCENT_LADDER) - 1, rank - 1))
    return ACCENT_LADDER[idx]

# Authentic Batten default font stacks:
#   - "times": Default for academic papers (MICRO/HPCA/ISCA/ASPLOS/IEEE Micro) & formal toolflows
#   - "helvetica": Default for modern systems, SoC val/rdy diagrams, course handouts & slides
FONT_STACKS = {
    "times":     "'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', serif",
    "helvetica": "Helvetica, 'Helvetica Neue', Arial, 'Liberation Sans', sans-serif",
    "palatino":  "'Palatino Linotype', Palatino, 'Book Antiqua', Georgia, serif",
    "mono":      "Consolas, 'Courier New', 'DejaVu Sans Mono', monospace",
}
FONT_MODE_ALIASES = {
    "times": "times",
    "serif": "times",
    "paper": "times",
    "helvetica": "helvetica",
    "sans": "helvetica",
    "arial": "helvetica",
    "slide": "helvetica",
    "palatino": "palatino",
}

def xml_esc(s: Any) -> str:
    return (str(s)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&apos;"))

def resolve_color(c: Optional[str]) -> str:
    if c is None:
        return "none"
    key = c.strip().lower()
    return PALETTE.get(key, c)

def fmt(v: float) -> str:
    r = round(float(v), 2)
    return str(int(r)) if r == int(r) else f"{r:g}"

def snap(v: float, grid: float = 5.0) -> float:
    return round(v / grid) * grid

def est_text_width(text: str, fs: float = 11.0, bold: bool = False,
                   mono: bool = False, serif: bool = False) -> float:
    """Empirical glyph-width estimator calibrated for Times New Roman, Helvetica/Arial, and Consolas."""
    if not text:
        return 0.0
    if mono:
        return len(text) * fs * 0.58
    narrow = set("ilIjtf1!|.,:;`'()[] /")
    wide = set("mwMW@#%&QOGD")
    w = 0.0
    for ch in text:
        if ord(ch) > 0x2E80:
            w += 1.00
        elif ch in narrow:
            w += 0.31 if serif else 0.34
        elif ch in wide:
            w += 0.74 if serif else 0.78
        elif ch.isupper():
            w += 0.62 if serif else 0.66
        else:
            w += 0.48 if serif else 0.53
    factor = 1.06 if bold else 1.0
    return w * fs * factor

def est_multiline_size(lines: Sequence[str], fs: float = 11.0, line_height: float = 1.18,
                       bold: bool = False, mono: bool = False, serif: bool = False) -> Tuple[float, float]:
    if not lines:
        return (0.0, 0.0)
    w = max(est_text_width(ln, fs=fs, bold=bold, mono=mono, serif=serif) for ln in lines)
    h = fs + (len(lines) - 1) * (fs * line_height)
    return (w, h)

# ---------------------------------------------------------------------------
# Geometric Anchor Node returned by primitives
# ---------------------------------------------------------------------------
@dataclass
class Node:
    x: float
    y: float
    w: float
    h: float
    id: str = ""
    extra_ports: Dict[str, Tuple[float, float]] = field(default_factory=dict)

    @property
    def cx(self) -> float: return self.x + self.w / 2.0
    @property
    def cy(self) -> float: return self.y + self.h / 2.0
    @property
    def right_x(self) -> float: return self.x + self.w
    @property
    def bottom_y(self) -> float: return self.y + self.h
    @property
    def n(self) -> Tuple[float, float]: return (self.cx, self.y)
    @property
    def s(self) -> Tuple[float, float]: return (self.cx, self.y + self.h)
    @property
    def e(self) -> Tuple[float, float]: return (self.x + self.w, self.cy)
    @property
    def w_pt(self) -> Tuple[float, float]: return (self.x, self.cy)
    @property
    def nw(self) -> Tuple[float, float]: return (self.x, self.y)
    @property
    def ne(self) -> Tuple[float, float]: return (self.x + self.w, self.y)
    @property
    def sw(self) -> Tuple[float, float]: return (self.x, self.y + self.h)
    @property
    def se(self) -> Tuple[float, float]: return (self.x + self.w, self.y + self.h)

    def edge(self, side: str, frac: float = 0.5) -> Tuple[float, float]:
        """Return point along 'top'/'bottom'/'left'/'right' at normalized fraction frac in [0, 1]."""
        s = side.lower()
        if s in ("top", "n"):
            return (self.x + self.w * frac, self.y)
        if s in ("bottom", "s"):
            return (self.x + self.w * frac, self.y + self.h)
        if s in ("left", "w"):
            return (self.x, self.y + self.h * frac)
        return (self.x + self.w, self.y + self.h * frac)

    def left(self, dy: float = 0.0) -> Tuple[float, float]:
        return (self.x, self.cy + dy)
    def right(self, dy: float = 0.0) -> Tuple[float, float]:
        return (self.x + self.w, self.cy + dy)
    def top(self, dx: float = 0.0) -> Tuple[float, float]:
        return (self.cx + dx, self.y)
    def bottom(self, dx: float = 0.0) -> Tuple[float, float]:
        return (self.cx + dx, self.y + self.h)

    def port_left(self, idx: int, total: int) -> Tuple[float, float]:
        return (self.x, self.y + self.h * (idx + 1) / (total + 1))
    def port_right(self, idx: int, total: int) -> Tuple[float, float]:
        return (self.x + self.w, self.y + self.h * (idx + 1) / (total + 1))
    def port_top(self, idx: int, total: int) -> Tuple[float, float]:
        return (self.x + self.w * (idx + 1) / (total + 1), self.y)
    def port_bottom(self, idx: int, total: int) -> Tuple[float, float]:
        return (self.x + self.w * (idx + 1) / (total + 1), self.y + self.h)

    def port(self, name: str) -> Tuple[float, float]:
        return self.extra_ports[name]

# ---------------------------------------------------------------------------
# Main BattenDiagram Canvas
# ---------------------------------------------------------------------------
class BattenDiagram:
    def __init__(
        self,
        width: float = 680,
        height: float = 400,
        font_mode: str = "times",
        title: str = "",
        desc: str = "",
        grid: int = 10,
        arrow_style: str = "dart",  # V3 default: "dart" (sleek Inkscape Arrow1Mend) or "triangle"
    ):
        """
        font_mode:
          - "times" (default, alias "serif"/"paper"): Times New Roman — authentic IEEE/ACM paper style.
          - "helvetica" (alias "sans"/"arial"/"slide"): Helvetica/Arial — authentic modern systems/SoC/slide style.
          - "palatino": Optional classic Cornell ECE course handout serif.
        arrow_style:
          - "dart" (V3 default): Sleek Inkscape Arrow1Mend concave-notched feathered dart.
          - "triangle": Classic flat-backed TriangleOut arrowhead.
        """
        self.width = float(width)
        self.height = float(height)
        self.font_mode = FONT_MODE_ALIASES.get(font_mode.lower(), "times")
        self.is_serif = self.font_mode in ("times", "palatino")
        self.base_font = FONT_STACKS[self.font_mode]
        self.mono_font = FONT_STACKS["mono"]
        self.title = title
        self.desc = desc
        self.grid = grid
        self.arrow_style = arrow_style

        self.layers: Dict[str, List[str]] = {
            "bg": [],
            "containers": [],
            "wires": [],
            "blocks": [],
            "annotations": [],
        }
        self._markers: Dict[str, str] = {}
        self._bbox: List[float] = [math.inf, math.inf, -math.inf, -math.inf]
        self._uid = 0

    def _next_id(self, prefix: str) -> str:
        self._uid += 1
        return f"{prefix}_{self._uid}"

    def _track(self, x0: float, y0: float, x1: float, y1: float) -> None:
        self._bbox[0] = min(self._bbox[0], x0, x1)
        self._bbox[1] = min(self._bbox[1], y0, y1)
        self._bbox[2] = max(self._bbox[2], x0, x1)
        self._bbox[3] = max(self._bbox[3], y0, y1)

    def _ensure_arrow(self, color_hex: str, size: str = "md", start: bool = False,
                      arrow_style: Optional[str] = None) -> str:
        """Create crisp SVG 1.1 arrowhead (orient='auto', markerUnits='userSpaceOnUse').
        V3 default 'dart' matches Prof. Batten's sleek concave-notched Inkscape Arrow1Mend."""
        astyle = arrow_style or self.arrow_style
        c_clean = re.sub(r"[^a-zA-Z0-9]", "", color_hex.lower())
        suffix = "_start" if start else ""
        st_tag = "" if astyle == "dart" else f"_{astyle}"
        mid = f"arrow_{c_clean}_{size}{st_tag}{suffix}"
        if mid not in self._markers:
            if astyle == "dart":
                # Sleek tapered Inkscape Arrow1Mend proportions (~1.65-1.8x length:width, concave notch)
                dims = {
                    "xxs": (4.4, 2.8),
                    "xs":  (5.6, 3.5),
                    "sm":  (6.8, 4.1),
                    "md":  (8.0, 4.8),
                    "lg":  (10.2, 6.2),
                }[size]
                mw, mh = dims
                hy = mh / 2.0
                notch = mw * 0.24
                if start:
                    path_d = f"M {fmt(mw)},0 L 0,{fmt(hy)} L {fmt(mw)},{fmt(mh)} L {fmt(mw - notch)},{fmt(hy)} Z"
                    ref_x = "0.2"
                else:
                    path_d = f"M 0,0 L {fmt(mw)},{fmt(hy)} L 0,{fmt(mh)} L {fmt(notch)},{fmt(hy)} Z"
                    ref_x = fmt(mw - 0.2)
            else:
                dims = {"xxs": (3.8, 3.0), "xs": (4.8, 3.6), "sm": (5.8, 4.2), "md": (7.0, 5.2), "lg": (9.2, 7.0)}[size]
                mw, mh = dims
                hy = mh / 2.0
                if start:
                    path_d = f"M {fmt(mw)},0 L 0,{fmt(hy)} L {fmt(mw)},{fmt(mh)} z"
                    ref_x = "0"
                else:
                    path_d = f"M 0,0 L {fmt(mw)},{fmt(hy)} L 0,{fmt(mh)} z"
                    ref_x = fmt(mw)
            self._markers[mid] = (
                f'  <marker id="{mid}" viewBox="0 0 {fmt(mw)} {fmt(mh)}" '
                f'markerWidth="{fmt(mw)}" markerHeight="{fmt(mh)}" '
                f'refX="{ref_x}" refY="{fmt(hy)}" orient="auto" '
                f'markerUnits="userSpaceOnUse">\n'
                f'    <path d="{path_d}" fill="{color_hex}"/>\n'
                f'  </marker>'
            )
        return mid

    def add_raw(self, svg_snippet: str, layer: str = "blocks",
                bbox: Optional[Tuple[float, float, float, float]] = None) -> None:
        self.layers[layer].append(svg_snippet)
        if bbox:
            self._track(*bbox)

    # -----------------------------------------------------------------------
    # Text & Masked Labels
    # -----------------------------------------------------------------------
    def text(
        self,
        x: float,
        y: float,
        content: str,
        fs: float = 11.5,
        color: str = "black",
        anchor: str = "middle",
        bold: bool = False,
        italic: bool = False,
        mono: bool = False,
        strikethrough: bool = False,
        rotate: float = 0.0,
        line_height: float = 1.18,
        valign: str = "center",  # "center", "top", "bottom", "baseline"
        mask: bool = False,
        mask_pad: Tuple[float, float] = (2.5, 1.2),
        layer: str = "annotations",
    ) -> Tuple[float, float, float, float]:
        lines = str(content).split("\n")
        col = resolve_color(color)
        ff = self.mono_font if mono else self.base_font
        tw, th = est_multiline_size(lines, fs=fs, line_height=line_height,
                                    bold=bold, mono=mono, serif=(self.is_serif and not mono))
        step = fs * line_height

        if valign == "baseline":
            y0 = y
            top_y = y0 - fs * 0.78
        elif valign == "top":
            top_y = y
            y0 = y + fs * 0.78
        elif valign == "bottom":
            top_y = y - th
            y0 = top_y + fs * 0.78
        else:  # center
            top_y = y - th / 2.0
            y0 = y - ((len(lines) - 1) * step) / 2.0 + fs * 0.34

        if anchor == "middle":
            bx0, bx1 = x - tw / 2.0, x + tw / 2.0
        elif anchor == "end":
            bx0, bx1 = x - tw, x
        else:
            bx0, bx1 = x, x + tw
        by0, by1 = top_y, top_y + th

        attrs = [
            f'font-family="{ff}"',
            f'font-size="{fmt(fs)}"',
            f'fill="{col}"',
            f'text-anchor="{anchor}"',
        ]
        if bold:
            attrs.append('font-weight="bold"')
        if italic:
            attrs.append('font-style="italic"')

        elems = []
        if mask:
            px, py = mask_pad
            mx, my = bx0 - px, by0 - py
            mw, mh = (bx1 - bx0) + 2 * px, (by1 - by0) + 2 * py
            elems.append(f'<rect x="{fmt(mx)}" y="{fmt(my)}" width="{fmt(mw)}" height="{fmt(mh)}" fill="#ffffff" stroke="none"/>')

        for idx, ln in enumerate(lines):
            ly = y0 + idx * step
            elems.append(f'<text x="{fmt(x)}" y="{fmt(ly)}" {" ".join(attrs)}>{xml_esc(ln)}</text>')
            if strikethrough:
                lw = est_text_width(ln, fs=fs, bold=bold, mono=mono, serif=(self.is_serif and not mono))
                sx0 = x - lw / 2.0 if anchor == "middle" else (x - lw if anchor == "end" else x)
                sy = ly - fs * 0.30
                elems.append(f'<line x1="{fmt(sx0 - 1)}" y1="{fmt(sy)}" x2="{fmt(sx0 + lw + 1)}" y2="{fmt(sy)}" stroke="{col}" stroke-width="{fmt(max(0.8, fs * 0.08))}"/>')

        if rotate:
            inner = "\n    ".join(elems)
            snippet = f'<g transform="rotate({fmt(rotate)},{fmt(x)},{fmt(y)})">\n    {inner}\n  </g>'
            rad = math.radians(rotate)
            ca, sa = abs(math.cos(rad)), abs(math.sin(rad))
            rw = tw * ca + th * sa
            rh = tw * sa + th * ca
            self._track(x - rw / 2.0, y - rh / 2.0, x + rw / 2.0, y + rh / 2.0)
            out_bbox = (x - rw / 2.0, y - rh / 2.0, x + rw / 2.0, y + rh / 2.0)
        else:
            snippet = "\n  ".join(elems)
            self._track(bx0, by0, bx1, by1)
            out_bbox = (bx0, by0, bx1, by1)

        self.layers[layer].append(snippet)
        return out_bbox

    def math_text(
        self,
        x: float,
        y: float,
        markup: str,
        fs: float = 10.5,
        color: str = "black",
        anchor: str = "middle",
        bold: bool = False,
        italic_vars: bool = True,
        valign: str = "center",
        mask: bool = False,
        mask_pad: Tuple[float, float] = (2.5, 1.2),
        layer: str = "annotations",
    ) -> Tuple[float, float, float, float]:
        """Publication-grade native SVG 1.1 math text supporting _{sub}, ^{sup}, and italic math variables.
        Example: d.math_text(cx, cy, 'y = Σ_{i=1..K} g_{i}(x) · E_{i}(x)')
        Automatically keeps operators (min, max, softmax, Top, FFN, Attn, Σ) & digits upright while
        italicizing standalone math variable letters (x, y, g, t, E, W, K, N, L, i, j, k, u, v)."""
        col = resolve_color(color)
        ff = self.base_font
        upright_words = {
            "min", "max", "argmin", "argmax", "softmax", "log", "exp", "sin", "cos",
            "Top", "FFN", "Attn", "MHA", "MoE", "MLP", "RMSNorm", "Norm", "EP", "TP", "DP",
            "Dev", "Opt", "Pop", "Push", "All", "idle", "deg", "exact", "of", "in", "for",
            "sp", "r0", "r1", "r2", "R0", "R1", "R2", "RN", "PCB", "Cu", "OCS", "ICI", "HBM", "SRAM", "CAE",
        }
        tokens = re.split(r"(_\{[^}]+\}|\^\{[^}]+\})", str(markup))
        plain = re.sub(r"[_^]\{([^}]+)\}", r"\1", str(markup))
        has_sub = bool(re.search(r"_\{[^}]+\}", str(markup)))
        has_sup = bool(re.search(r"\^\{[^}]+\}", str(markup)))
        base_str = re.sub(r"[_^]\{[^}]+\}", "", str(markup))
        has_upper = any(c.isupper() or c.isdigit() for c in base_str)
        has_desc = any(c in "gjpqy" for c in base_str)
        tw = est_text_width(plain, fs=fs, bold=bold, serif=self.is_serif) * 0.94
        th = fs * 1.08

        if valign == "top":
            y0 = y + fs * 0.78
            by0 = y
        elif valign == "bottom":
            y0 = y - fs * 0.22
            by0 = y - th
        elif valign == "baseline":
            y0 = y
            by0 = y - fs * 0.78
        else:
            # Optical vertical centering accounting for subscripts/superscripts & descenders!
            # Prevents subscripted tokens (t_1, y_1, E_0) from crowding the bottom of tight boxes.
            if has_sub and not has_sup:
                y0 = y + fs * (0.24 if has_upper else 0.19)
            elif has_sup and not has_sub:
                y0 = y + fs * 0.40
            elif has_desc and not has_upper:
                y0 = y + fs * 0.25
            elif base_str.strip() in ("-", "–", "—", "−", "·", "="):
                y0 = y + fs * 0.26
            else:
                y0 = y + fs * 0.34
            by0 = y - th / 2.0

        if anchor == "middle":
            bx0, bx1 = x - tw / 2.0, x + tw / 2.0
        elif anchor == "end":
            bx0, bx1 = x - tw, x
        else:
            bx0, bx1 = x, x + tw
        by1 = by0 + th

        attrs = [
            f'font-family="{ff}"',
            f'font-size="{fmt(fs)}"',
            f'fill="{col}"',
            f'text-anchor="{anchor}"',
        ]
        if bold:
            attrs.append('font-weight="bold"')

        def _format_run(run_str: str) -> str:
            if not italic_vars or not run_str:
                return xml_esc(run_str)
            # Keep subfigure markers like '(a) ', '(b) ', '(c) ' upright, while italicizing math args like g(x)!
            parts = re.split(r"((?:^|\s)\([a-f]\)(?=\s))", run_str)
            out_parts = []
            for seg in parts:
                if not seg:
                    continue
                if re.fullmatch(r"(?:^|\s)\([a-f]\)", seg):
                    out_parts.append(xml_esc(seg))
                    continue
                chunks = re.findall(r"[A-Za-z0-9]+|[^A-Za-z0-9]+", seg)
                for ci, ch in enumerate(chunks):
                    if ch.isalpha() and len(ch) == 1 and ch not in upright_words:
                        out_parts.append(f'<tspan font-style="italic">{xml_esc(ch)}</tspan>')
                    elif (ch.startswith("'") and ci > 0 and chunks[ci - 1].isalpha()
                          and len(chunks[ci - 1]) == 1 and chunks[ci - 1].isupper()):
                        out_parts.append(f'<tspan dx="{fmt(fs * 0.14)}">{xml_esc(ch)}</tspan>')
                    else:
                        out_parts.append(xml_esc(ch))
            return "".join(out_parts)

        sub_fs = fmt(fs * 0.72)
        sub_dy = fmt(fs * 0.20)
        sup_dy = fmt(-fs * 0.33)
        pieces: List[str] = []
        pending_reset = 0.0
        for tok in tokens:
            if not tok:
                continue
            if tok.startswith("_{") and tok.endswith("}"):
                inner = tok[2:-1]
                dy_val = float(sub_dy) - pending_reset
                pieces.append(f'<tspan font-size="{sub_fs}" dy="{fmt(dy_val)}">{_format_run(inner)}</tspan>')
                pending_reset = float(sub_dy)
            elif tok.startswith("^{") and tok.endswith("}"):
                inner = tok[2:-1]
                dy_val = float(sup_dy) - pending_reset
                pieces.append(f'<tspan font-size="{sub_fs}" dy="{fmt(dy_val)}">{_format_run(inner)}</tspan>')
                pending_reset = float(sup_dy)
            else:
                if abs(pending_reset) > 1e-4:
                    pieces.append(f'<tspan dy="{fmt(-pending_reset)}">{_format_run(tok)}</tspan>')
                    pending_reset = 0.0
                else:
                    pieces.append(_format_run(tok))

        elems = []
        if mask:
            px, py = mask_pad
            elems.append(
                f'<rect x="{fmt(bx0 - px)}" y="{fmt(by0 - py)}" '
                f'width="{fmt((bx1 - bx0) + 2 * px)}" height="{fmt((by1 - by0) + 2 * py)}" '
                f'fill="#ffffff" stroke="none"/>'
            )
        elems.append(f'<text x="{fmt(x)}" y="{fmt(y0)}" {" ".join(attrs)}>{"".join(pieces)}</text>')
        self.layers[layer].append("\n  ".join(elems))
        self._track(bx0, by0, bx1, by1)
        return (bx0, by0, bx1, by1)

    # -----------------------------------------------------------------------
    # Containers, Stage Bands & Dividers
    # -----------------------------------------------------------------------
    def stage_band(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str = "",
        band: str = "gray",
        title_pos: str = "top",
        fs: float = 11.5,
    ) -> Node:
        fill = PALETTE.get(f"band_{band}", resolve_color(band))
        self.layers["bg"].append(
            f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" fill="{fill}" stroke="none"/>'
        )
        self._track(x, y, x + w, y + h)
        if title:
            if title_pos == "bottom-left":
                self.text(x + 6, y + h - 5, title, fs=fs, bold=False, anchor="start", valign="bottom", color="black", layer="annotations")
            else:
                ty = y + 12 if title_pos == "top" else y + h - 8
                self.text(x + w / 2.0, ty, title, fs=fs, bold=True, color="black", layer="annotations")
        return Node(x, y, w, h)

    def stage_divider(
        self,
        x: float,
        y0: float,
        y1: float,
        label: str = "",
        label_x: Optional[float] = None,
        label_y: Optional[float] = None,
        dashed: bool = True,
        color: str = "gray_divider",
        sw: float = 0.85,
        fs: float = 11.5,
    ) -> None:
        col = resolve_color(color)
        da = ' stroke-dasharray="4,3"' if dashed else ""
        self.layers["bg"].append(
            f'<line x1="{fmt(x)}" y1="{fmt(y0)}" x2="{fmt(x)}" y2="{fmt(y1)}" '
            f'stroke="{col}" stroke-width="{fmt(sw)}"{da}/>'
        )
        self._track(x, y0, x, y1)
        if label:
            lx = label_x if label_x is not None else x
            ly = label_y if label_y is not None else y1 + 13
            self.text(lx, ly, label, fs=fs, bold=True, color="black", layer="annotations")

    def container(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str = "",
        style: str = "neutral",
        dashed: bool = True,
        fill: Optional[str] = "none",
        stroke: Optional[str] = None,
        sw: float = 1.15,
        rx: float = 0.0,
        title_pos: str = "top-left",  # top-left, top-center, bottom-left, bottom-right, bottom-center, outside-left, outside-right
        pointer: bool = False,
        fs: float = 11.5,
        bold: bool = True,
        id: str = "",
    ) -> Node:
        st = STYLES.get(style, STYLES["neutral"])
        fc = resolve_color(fill) if fill is not None else st["fill"]
        sc = resolve_color(stroke) if stroke is not None else st["stroke"]
        da = ' stroke-dasharray="5,3.5"' if dashed else ""
        rx_attr = f' rx="{fmt(rx)}" ry="{fmt(rx)}"' if rx > 0 else ""
        gid = id or self._next_id("cont")

        self.layers["containers"].append(
            f'<g id="{xml_esc(gid)}" data-kind="container">\n'
            f'    <rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}"{rx_attr} '
            f'fill="{fc}" stroke="{sc}" stroke-width="{fmt(sw)}"{da}/>\n'
            f'  </g>'
        )
        self._track(x, y, x + w, y + h)

        if title:
            if title_pos == "top-left":
                self.text(x + 6, y + 4, title, fs=fs, bold=bold, anchor="start", valign="top", color=st["text"])
            elif title_pos == "top-center":
                self.text(x + w / 2.0, y + 4, title, fs=fs, bold=bold, anchor="middle", valign="top", color=st["text"])
            elif title_pos == "bottom-left":
                self.text(x + 6, y + h - 4, title, fs=fs, bold=bold, anchor="start", valign="bottom", color=st["text"])
            elif title_pos == "bottom-right":
                self.text(x + w - 6, y + h - 4, title, fs=fs, bold=bold, anchor="end", valign="bottom", color=st["text"])
            elif title_pos == "bottom-center":
                self.text(x + w / 2.0, y + h - 4, title, fs=fs, bold=bold, anchor="middle", valign="bottom", color=st["text"])
            elif title_pos == "outside-left":
                lx, ly = x - 12, y + 20
                if pointer:
                    self.layers["annotations"].append(
                        f'<line x1="{fmt(lx - 4)}" y1="{fmt(ly + 8)}" x2="{fmt(x - 2)}" y2="{fmt(ly + 20)}" '
                        f'stroke="{sc}" stroke-width="1.0"/>'
                    )
                self.text(lx, ly, title, fs=fs, bold=bold, anchor="end", valign="center", color=st["text"])
            elif title_pos == "outside-right":
                lx, ly = x + w + 20, y + h * 0.45
                if pointer:
                    self.layers["annotations"].append(
                        f'<line x1="{fmt(x + w + 2)}" y1="{fmt(ly - 2)}" x2="{fmt(lx - 4)}" y2="{fmt(ly)}" '
                        f'stroke="{sc}" stroke-width="1.0"/>'
                    )
                self.text(lx, ly, title, fs=fs, bold=bold, anchor="start", valign="center", color=st["text"])
        return Node(x, y, w, h, id=gid)

    # -----------------------------------------------------------------------
    # Core Blocks & Tight Auto-Sized Paper Primitives
    # -----------------------------------------------------------------------
    def box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str = "",
        style: str = "neutral",
        rx: float = 0.0,
        dashed: bool = False,
        sw: float = 0.85,
        fs: float = 11.5,
        bold: bool = False,
        italic: bool = False,
        mono: bool = False,
        sublabel: Optional[str] = None,
        sub_fs: float = 9.5,
        rotate_label: float = 0.0,
        line_height: float = 1.16,
        id: str = "",
        layer: str = "blocks",
        fill: Optional[str] = None,
        stroke: Optional[str] = None,
        allow_multiline: bool = False,
    ) -> Node:
        if label and not allow_multiline and not dashed:
            lbl_lines = [ln.strip() for ln in str(label).split("\n") if ln.strip()]
            total_lines = len(lbl_lines) + (len([ln for ln in str(sublabel).split("\n") if ln.strip()]) if sublabel else 0)
            total_chars = sum(len(ln) for ln in lbl_lines) + (len(str(sublabel).strip()) if sublabel else 0)
            if (total_lines >= 3 and total_chars >= 42) or (total_lines >= 4 and total_chars >= 36):
                print(
                    f"[cb-draw] Verbose leaf box '{lbl_lines[0][:28]}' ({total_lines} lines, {total_chars} chars): "
                    f"prefer 1-2 terse lines (<=4-6 words); move signals to wires, structure to primitives, "
                    f"or pass allow_multiline=True for intentional lists.",
                    file=sys.stderr,
                )
        st = STYLES.get(style, STYLES["neutral"])
        fc = resolve_color(fill) if fill is not None else st["fill"]
        sc = resolve_color(stroke) if stroke is not None else st["stroke"]
        da = ' stroke-dasharray="3.5,2.2"' if dashed else ""
        rx_attr = f' rx="{fmt(rx)}" ry="{fmt(rx)}"' if rx > 0 else ""
        gid = id or self._next_id("box")

        self.layers[layer].append(
            f'<g id="{xml_esc(gid)}" data-kind="node">\n'
            f'    <rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}"{rx_attr} '
            f'fill="{fc}" stroke="{sc}" stroke-width="{fmt(sw)}"{da}/>\n'
            f'  </g>'
        )
        self._track(x, y, x + w, y + h)

        if label and sublabel:
            self.text(x + w / 2.0, y + h * 0.37, label, fs=fs, bold=bold, italic=italic, mono=mono,
                      line_height=line_height, color=st["text"], rotate=rotate_label, layer=layer)
            self.text(x + w / 2.0, y + h * 0.72, sublabel, fs=sub_fs, bold=False, mono=True,
                      color="gray_dark", rotate=rotate_label, layer=layer)
        elif label:
            self.text(x + w / 2.0, y + h / 2.0, label, fs=fs, bold=bold, italic=italic, mono=mono,
                      line_height=line_height, color=st["text"], rotate=rotate_label, layer=layer)
        return Node(x, y, w, h, id=gid)

    def auto_box(
        self,
        x: float,
        y: float,
        label: str,
        pad_x: float = 8.0,
        pad_y: float = 5.0,
        min_w: float = 0.0,
        min_h: float = 0.0,
        center_x: bool = False,
        center_y: bool = False,
        snap_grid: float = 0.0,
        style: str = "neutral",
        rx: float = 0.0,
        dashed: bool = False,
        sw: float = 0.85,
        fs: float = 11.5,
        bold: bool = False,
        mono: bool = False,
        line_height: float = 1.16,
        id: str = "",
        layer: str = "blocks",
        allow_multiline: bool = False,
    ) -> Node:
        """Auto-sized leaf box that tightly hugs its text (authentic Batten paper padding: 5-10px!)."""
        lines = str(label).split("\n")
        tw, th = est_multiline_size(lines, fs=fs, line_height=line_height,
                                    bold=bold, mono=mono, serif=(self.is_serif and not mono))
        w = max(min_w, math.ceil(tw + 2 * pad_x))
        h = max(min_h, math.ceil(th + 2 * pad_y))
        if snap_grid > 0:
            w = max(min_w, math.ceil(w / snap_grid) * snap_grid)
            h = max(min_h, math.ceil(h / snap_grid) * snap_grid)
        bx = x - w / 2.0 if center_x else x
        by = y - h / 2.0 if center_y else y
        return self.box(bx, by, w, h, label=label, style=style, rx=rx, dashed=dashed,
                        sw=sw, fs=fs, bold=bold, mono=mono, line_height=line_height,
                        id=id, layer=layer, allow_multiline=allow_multiline)

    def tool_box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        verify: bool = False,
        style: str = "tool",
        fs: float = 12.0,
        bold: bool = False,
        rx: float = 5.0,
        sw: float = 1.0,
        id: str = "",
    ) -> Node:
        """Authentic Batten tool/process block: rounded Yellow A+D (dashed if verification/analysis)."""
        return self.box(x, y, w, h, label=label, style=style, rx=rx, dashed=verify,
                        sw=sw, fs=fs, bold=bold, id=id)

    def array_box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        ticks: int = 4,
        tick_len: float = 4.5,
        style: str = "neutral",
        sw: float = 1.0,
        fs: float = 10.5,
        bold: bool = False,
        id: str = "",
    ) -> Node:
        """Authentic Batten RF / Inst Buf / LSQ / SRAM array box with inner side entry ticks (XLOOPS Fig. 4 style)."""
        st = STYLES.get(style, STYLES["neutral"])
        gid = id or self._next_id("arr")
        parts = [
            f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" '
            f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>'
        ]
        for i in range(1, ticks + 1):
            ty = y + h * i / (ticks + 1)
            parts.append(f'<line x1="{fmt(x)}" y1="{fmt(ty)}" x2="{fmt(x + tick_len)}" y2="{fmt(ty)}" stroke="{st["stroke"]}" stroke-width="{fmt(sw * 0.85)}"/>')
            parts.append(f'<line x1="{fmt(x + w - tick_len)}" y1="{fmt(ty)}" x2="{fmt(x + w)}" y2="{fmt(ty)}" stroke="{st["stroke"]}" stroke-width="{fmt(sw * 0.85)}"/>')
        self.layers["blocks"].append(
            f'<g id="{xml_esc(gid)}" data-kind="array">\n    ' + "\n    ".join(parts) + "\n  </g>"
        )
        self._track(x, y, x + w, y + h)
        if label:
            self.text(x + w / 2.0, y + h / 2.0, label, fs=fs, bold=bold, line_height=1.12,
                      color=st["text"], layer="blocks")
        return Node(x, y, w, h, id=gid)

    def mini_queue(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        cells: int = 3,
        orient: str = "h",       # "h" (vertical dividers) or "v" (horizontal dividers)
        open_top: bool = False,
        open_left: bool = False,
        label: str = "",
        label_fs: float = 9.0,
        label_rotate: float = 0.0,
        style: str = "neutral",
        sw: float = 0.95,
        id: str = "",
    ) -> Node:
        """Compact segmented queue/FIFO (big.VLITTLE UopQ/DataQ/SAQ, XLOOPS IDQ)."""
        st = STYLES.get(style, STYLES["neutral"])
        gid = id or self._next_id("queue")
        parts = []
        if open_top:
            # Open-top U-bracket queue (like IDQ in XLOOPS Fig. 4, SAQ in big.VLITTLE Fig. 1)
            parts.append(
                f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" fill="{st["fill"]}" stroke="none"/>'
            )
            parts.append(
                f'<path d="M {fmt(x)},{fmt(y)} L {fmt(x)},{fmt(y+h)} L {fmt(x+w)},{fmt(y+h)} L {fmt(x+w)},{fmt(y)}" '
                f'fill="none" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>'
            )
        elif open_left:
            parts.append(
                f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" fill="{st["fill"]}" stroke="none"/>'
            )
            parts.append(
                f'<path d="M {fmt(x)},{fmt(y)} L {fmt(x+w)},{fmt(y)} L {fmt(x+w)},{fmt(y+h)} L {fmt(x)},{fmt(y+h)}" '
                f'fill="none" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>'
            )
        else:
            parts.append(
                f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" '
                f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>'
            )

        if orient == "h":
            cw = w / max(1, cells)
            for i in range(1, cells):
                lx = x + i * cw
                parts.append(f'<line x1="{fmt(lx)}" y1="{fmt(y)}" x2="{fmt(lx)}" y2="{fmt(y+h)}" stroke="{st["stroke"]}" stroke-width="{fmt(sw * 0.85)}"/>')
        else:
            ch = h / max(1, cells)
            for i in range(1, cells):
                ly = y + i * ch
                parts.append(f'<line x1="{fmt(x)}" y1="{fmt(ly)}" x2="{fmt(x+w)}" y2="{fmt(ly)}" stroke="{st["stroke"]}" stroke-width="{fmt(sw * 0.85)}"/>')

        self.layers["blocks"].append(
            f'<g id="{xml_esc(gid)}" data-kind="queue">\n    ' + "\n    ".join(parts) + "\n  </g>"
        )
        self._track(x, y, x + w, y + h)
        if label:
            # Draw a subtle background mask matching queue fill so divider lines never cut across the label
            lw = est_text_width(label, fs=label_fs, serif=self.is_serif)
            lh = label_fs * 1.05
            if abs(label_rotate) in (90.0, 270.0):
                mw = min(w - 2.0, lh + 1.5)
                mh = min(h - 2.0, lw + 2.5)
            else:
                mw = min(w - 2.0, lw + 2.5)
                mh = min(h - 2.0, lh)
            mx = x + w / 2.0 - mw / 2.0
            my = y + h / 2.0 - mh / 2.0
            self.layers["blocks"].append(
                f'<rect x="{fmt(mx)}" y="{fmt(my)}" width="{fmt(mw)}" height="{fmt(mh)}" fill="{st["fill"]}" stroke="none"/>'
            )
            self.text(x + w / 2.0, y + h / 2.0, label, fs=label_fs, rotate=label_rotate, color=st["text"], layer="blocks")
        return Node(x, y, w, h, id=gid)

    def register(
        self,
        x: float,
        y: float,
        w: float = 14.0,
        h: float = 42.0,
        label: str = "",
        label_pos: str = "top",  # top, bottom, inside
        clk_pos: str = "bottom", # bottom, bottom-right, left, right, none
        style: str = "reg",
        sw: float = 1.0,
        fs: float = 9.5,
        id: str = "",
    ) -> Node:
        """Authentic Batten register with crisp clock triangle (supports vertical OR horizontal pipeline regs)."""
        st = STYLES.get(style, STYLES["reg"])
        gid = id or self._next_id("reg")
        parts = [
            f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" '
            f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>'
        ]
        if clk_pos == "bottom":
            tri_w = min(w * 0.72, 10.0)
            tri_h = min(h * 0.22, 6.5)
            cx = x + w / 2.0
            by = y + h
            parts.append(
                f'<path d="M {fmt(cx - tri_w/2)},{fmt(by)} L {fmt(cx)},{fmt(by - tri_h)} '
                f'L {fmt(cx + tri_w/2)},{fmt(by)}" fill="none" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>'
            )
        elif clk_pos == "bottom-right":
            tri_w = min(w * 0.45, 8.5)
            tri_h = min(h * 0.22, 6.0)
            cx = x + w * 0.70
            by = y + h
            parts.append(
                f'<path d="M {fmt(cx - tri_w/2)},{fmt(by)} L {fmt(cx)},{fmt(by - tri_h)} '
                f'L {fmt(cx + tri_w/2)},{fmt(by)}" fill="none" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>'
            )
        elif clk_pos == "left":
            tri_h = min(h * 0.72, 9.0)
            tri_w = min(w * 0.30, 6.0)
            cy = y + h / 2.0
            parts.append(
                f'<path d="M {fmt(x)},{fmt(cy - tri_h/2)} L {fmt(x + tri_w)},{fmt(cy)} '
                f'L {fmt(x)},{fmt(cy + tri_h/2)}" fill="none" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>'
            )
        elif clk_pos == "right":
            tri_h = min(h * 0.72, 9.0)
            tri_w = min(w * 0.30, 6.0)
            cy = y + h / 2.0
            rx = x + w
            parts.append(
                f'<path d="M {fmt(rx)},{fmt(cy - tri_h/2)} L {fmt(rx - tri_w)},{fmt(cy)} '
                f'L {fmt(rx)},{fmt(cy + tri_h/2)}" fill="none" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>'
            )

        self.layers["blocks"].append(
            f'<g id="{xml_esc(gid)}" data-kind="register">\n    ' + "\n    ".join(parts) + "\n  </g>"
        )
        self._track(x, y, x + w, y + h)

        if label:
            if label_pos == "top":
                self.text(x + w / 2.0, y - 3.5, label, fs=fs, valign="bottom", color="black")
            elif label_pos == "bottom":
                self.text(x + w / 2.0, y + h + 3.5, label, fs=fs, valign="top", color="black")
            else:
                self.text(x + w / 2.0, y + h / 2.0, label, fs=fs, valign="center", color="black", layer="blocks")
        return Node(x, y, w, h, id=gid)

    def sram(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        clk: bool = True,
        clk_side: str = "bottom-right",
        stack: int = 1,
        stack_offset: float = 3.5,
        style: str = "sram",
        sw: float = 1.0,
        fs: float = 11.5,
        bold: bool = True,
        id: str = "",
    ) -> Node:
        """Authentic Batten Green A + Green D SRAM / RegFile / Memory Array (supports 3D stack)."""
        st = STYLES.get(style, STYLES["sram"])
        gid = id or self._next_id("sram")
        parts = []
        for k in range(stack - 1, 0, -1):
            ox, oy = x + k * stack_offset, y + k * stack_offset
            parts.append(
                f'<rect x="{fmt(ox)}" y="{fmt(oy)}" width="{fmt(w)}" height="{fmt(h)}" '
                f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>'
            )
            self._track(ox, oy, ox + w, oy + h)

        parts.append(
            f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" '
            f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>'
        )
        if clk:
            tw, th = 10.0, 6.5
            cx = (x + w - 12.0) if clk_side == "bottom-right" else (x + w / 2.0)
            by = y + h
            parts.append(
                f'<path d="M {fmt(cx - tw/2)},{fmt(by)} L {fmt(cx)},{fmt(by - th)} '
                f'L {fmt(cx + tw/2)},{fmt(by)}" fill="none" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>'
            )
        self.layers["blocks"].append(
            f'<g id="{xml_esc(gid)}" data-kind="sram">\n    ' + "\n    ".join(parts) + "\n  </g>"
        )
        self._track(x, y, x + w, y + h)
        if label:
            self.text(x + w / 2.0, y + h / 2.0, label, fs=fs, bold=bold, color=st["text"], layer="blocks")
        return Node(x, y, w, h, id=gid)

    def stacked_box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        copies: int = 2,
        offset: float = 3.5,
        style: str = "neutral",
        rx: float = 0.0,
        sw: float = 1.0,
        fs: float = 10.5,
        bold: bool = False,
        id: str = "",
    ) -> Node:
        """Generic 3D offset stacked module (replicated cores, banks, tag/data arrays)."""
        st = STYLES.get(style, STYLES["neutral"])
        gid = id or self._next_id("stack")
        rx_attr = f' rx="{fmt(rx)}" ry="{fmt(rx)}"' if rx > 0 else ""
        parts = []
        for k in range(copies - 1, -1, -1):
            ox, oy = x + k * offset, y + k * offset
            parts.append(
                f'<rect x="{fmt(ox)}" y="{fmt(oy)}" width="{fmt(w)}" height="{fmt(h)}"{rx_attr} '
                f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>'
            )
            self._track(ox, oy, ox + w, oy + h)
        self.layers["blocks"].append(
            f'<g id="{xml_esc(gid)}" data-kind="stack">\n    ' + "\n    ".join(parts) + "\n  </g>"
        )
        if label:
            self.text(x + w / 2.0, y + h / 2.0, label, fs=fs, bold=bold, line_height=1.12,
                      color=st["text"], layer="blocks")
        return Node(x, y, w, h, id=gid)

    def mux(
        self,
        x: float,
        y: float,
        w: float = 14.0,
        h: float = 42.0,
        inputs: int = 2,
        facing: str = "right",  # right or left
        taper: float = 7.0,
        style: str = "neutral",
        sw: float = 1.0,
        label: str = "",
        fs: float = 9.0,
        id: str = "",
    ) -> Node:
        """Horizontal trapezoid multiplexer with exact .port('in0'), .port('out'), .port('sel_top/bot')."""
        st = STYLES.get(style, STYLES["neutral"])
        gid = id or self._next_id("mux")
        t = min(taper, h * 0.25)
        if facing == "right":
            pts = [(x, y), (x + w, y + t), (x + w, y + h - t), (x, y + h)]
            out_pt = (x + w, y + h / 2.0)
            in_pts = [(x, y + h * (i + 1) / (inputs + 1)) for i in range(inputs)]
            sel_top = (x + w / 2.0, y + t / 2.0)
            sel_bot = (x + w / 2.0, y + h - t / 2.0)
        else:
            pts = [(x, y + t), (x + w, y), (x + w, y + h), (x, y + h - t)]
            out_pt = (x, y + h / 2.0)
            in_pts = [(x + w, y + h * (i + 1) / (inputs + 1)) for i in range(inputs)]
            sel_top = (x + w / 2.0, y + t / 2.0)
            sel_bot = (x + w / 2.0, y + h - t / 2.0)

        pstr = " ".join(f"{fmt(px)},{fmt(py)}" for px, py in pts)
        self.layers["blocks"].append(
            f'<g id="{xml_esc(gid)}" data-kind="mux">\n'
            f'    <polygon points="{pstr}" fill="{st["fill"]}" stroke="{st["stroke"]}" '
            f'stroke-width="{fmt(sw)}" stroke-linejoin="miter"/>\n'
            f'  </g>'
        )
        self._track(x, y, x + w, y + h)
        if label:
            self.text(x + w / 2.0, y + h / 2.0, label, fs=fs, color=st["text"], layer="blocks")
        extra = {"out": out_pt, "sel_top": sel_top, "sel_bot": sel_bot}
        for i, pt in enumerate(in_pts):
            extra[f"in{i}"] = pt
        return Node(x, y, w, h, id=gid, extra_ports=extra)

    def vertical_mux(
        self,
        x: float,
        y: float,
        w: float = 26.0,
        h: float = 10.0,
        inputs: int = 2,
        facing: str = "down",  # "down" (wide top -> narrow bottom) or "up" (wide bottom -> narrow top)
        taper: float = 5.0,
        style: str = "neutral",
        sw: float = 0.95,
        id: str = "",
    ) -> Node:
        """Vertical trapezoid mux (XLOOPS & big.VLITTLE style) with exact in0..inN, out, sel_left/right ports."""
        st = STYLES.get(style, STYLES["neutral"])
        gid = id or self._next_id("vmux")
        t = min(taper, w * 0.25)
        if facing == "down":
            pts = [(x, y), (x + w, y), (x + w - t, y + h), (x + t, y + h)]
            in_pts = [(x + w * (i + 1) / (inputs + 1), y) for i in range(inputs)]
            out_pt = (x + w / 2.0, y + h)
        else:
            pts = [(x + t, y), (x + w - t, y), (x + w, y + h), (x, y + h)]
            in_pts = [(x + w * (i + 1) / (inputs + 1), y + h) for i in range(inputs)]
            out_pt = (x + w / 2.0, y)
        pstr = " ".join(f"{fmt(px)},{fmt(py)}" for px, py in pts)
        self.layers["blocks"].append(
            f'<g id="{xml_esc(gid)}" data-kind="mux">\n'
            f'    <polygon points="{pstr}" fill="{st["fill"]}" stroke="{st["stroke"]}" '
            f'stroke-width="{fmt(sw)}" stroke-linejoin="miter"/>\n'
            f'  </g>'
        )
        self._track(x, y, x + w, y + h)
        extra = {
            "out": out_pt,
            "sel_left": (x + t / 2.0, y + h / 2.0),
            "sel_right": (x + w - t / 2.0, y + h / 2.0),
        }
        for i, pt in enumerate(in_pts):
            extra[f"in{i}"] = pt
        return Node(x, y, w, h, id=gid, extra_ports=extra)

    def alu(
        self,
        x: float,
        y: float,
        w: float = 34.0,
        h: float = 68.0,
        label: str = "alu",
        facing: str = "right",
        style: str = "neutral",
        sw: float = 1.1,
        fs: float = 11.5,
        bold: bool = False,
        id: str = "",
    ) -> Node:
        """Horizontal notched trapezoid ALU/Adder with exact in_top, in_bot, out, ctrl ports."""
        st = STYLES.get(style, STYLES["neutral"])
        gid = id or self._next_id("alu")
        taper = h * 0.18
        notch_d = w * 0.24
        notch_h = h * 0.14
        cy = y + h / 2.0
        if facing == "right":
            pts = [
                (x, y), (x + w, y + taper), (x + w, y + h - taper), (x, y + h),
                (x, cy + notch_h), (x + notch_d, cy), (x, cy - notch_h),
            ]
            in_top, in_bot = (x, y + h * 0.22), (x, y + h * 0.78)
            out_pt = (x + w, cy)
            ctrl_top, ctrl_bot = (x + w * 0.55, y + taper * 0.55), (x + w * 0.55, y + h - taper * 0.55)
            tx = x + w * 0.58
        else:
            pts = [
                (x + w, y), (x, y + taper), (x, y + h - taper), (x + w, y + h),
                (x + w, cy + notch_h), (x + w - notch_d, cy), (x + w, cy - notch_h),
            ]
            in_top, in_bot = (x + w, y + h * 0.22), (x + w, y + h * 0.78)
            out_pt = (x, cy)
            ctrl_top, ctrl_bot = (x + w * 0.45, y + taper * 0.55), (x + w * 0.45, y + h - taper * 0.55)
            tx = x + w * 0.42

        pstr = " ".join(f"{fmt(px)},{fmt(py)}" for px, py in pts)
        self.layers["blocks"].append(
            f'<g id="{xml_esc(gid)}" data-kind="alu">\n'
            f'    <polygon points="{pstr}" fill="{st["fill"]}" stroke="{st["stroke"]}" '
            f'stroke-width="{fmt(sw)}" stroke-linejoin="miter"/>\n'
            f'  </g>'
        )
        self._track(x, y, x + w, y + h)
        if label:
            self.text(tx, cy, label, fs=fs, bold=bold, color=st["text"], layer="blocks")
        return Node(x, y, w, h, id=gid, extra_ports={
            "in_top": in_top, "in_bot": in_bot, "out": out_pt,
            "ctrl_top": ctrl_top, "ctrl_bot": ctrl_bot,
        })

    def vertical_alu(
        self,
        x: float,
        y: float,
        w: float = 54.0,
        h: float = 30.0,
        label: str = "SLFU",
        facing: str = "down",  # "down" (notched top -> narrow bottom)
        style: str = "neutral",
        sw: float = 1.0,
        fs: float = 10.5,
        bold: bool = False,
        id: str = "",
    ) -> Node:
        """Top-to-bottom notched ALU/FU trapezoid (XLOOPS SLFU/LLFU, HammerBlade IMUL/FPU style)."""
        st = STYLES.get(style, STYLES["neutral"])
        gid = id or self._next_id("valu")
        taper = w * 0.20
        notch_w = w * 0.14
        notch_d = min(h * 0.32, 10.0)
        cx = x + w / 2.0
        if facing == "down":
            pts = [
                (x, y), (cx - notch_w, y), (cx, y + notch_d), (cx + notch_w, y), (x + w, y),
                (x + w - taper, y + h), (x + taper, y + h),
            ]
            in_left, in_right = (x + w * 0.24, y), (x + w * 0.76, y)
            out_pt = (cx, y + h)
            ty = y + notch_d * 0.45 + (h - notch_d * 0.45) * 0.52
        else:
            pts = [
                (x + taper, y), (x + w - taper, y), (x + w, y + h),
                (cx + notch_w, y + h), (cx, y + h - notch_d), (cx - notch_w, y + h), (x, y + h),
            ]
            in_left, in_right = (x + w * 0.24, y + h), (x + w * 0.76, y + h)
            out_pt = (cx, y)
            ty = y + (h - notch_d * 0.45) * 0.48

        pstr = " ".join(f"{fmt(px)},{fmt(py)}" for px, py in pts)
        self.layers["blocks"].append(
            f'<g id="{xml_esc(gid)}" data-kind="alu">\n'
            f'    <polygon points="{pstr}" fill="{st["fill"]}" stroke="{st["stroke"]}" '
            f'stroke-width="{fmt(sw)}" stroke-linejoin="miter"/>\n'
            f'  </g>'
        )
        self._track(x, y, x + w, y + h)
        if label:
            self.text(cx, ty, label, fs=fs, bold=bold, color=st["text"], layer="blocks")
        return Node(x, y, w, h, id=gid, extra_ports={
            "in_left": in_left, "in_right": in_right, "out": out_pt,
        })

    def compact_list_box(
        self,
        x: float,
        y: float,
        w: float,
        title: str,
        rows: Sequence[Tuple[str, str]],
        left_col_w: Optional[float] = None,
        arrow_w: float = 16.0,
        pad_x: float = 7.0,
        pad_y: float = 5.0,
        row_gap: float = 4.0,
        style: str = "neutral",
        sw: float = 1.0,
        title_fs: float = 11.5,
        fs: float = 10.5,
        id: str = "",
    ) -> Node:
        """Dense academic framework card with bold header + inline `left -> right` rows (PyMTL3 Fig. 1b style).
        Wrap right-side substrings in ~~text~~ to render crisp strikethrough (e.g., '~~Placeholder~~\\nComponent')."""
        st = STYLES.get(style, STYLES["neutral"])
        gid = id or self._next_id("listcard")
        serif = self.is_serif
        if left_col_w is None:
            left_col_w = max(est_text_width(r[0], fs=fs, serif=serif) for r in rows) + 4.0 if rows else 40.0

        line_h = fs * 1.12
        # Pre-compute exact height
        cur_y = y + pad_y
        if title:
            cur_y += title_fs * 1.25
        row_layouts = []
        for ltxt, rtxt in rows:
            llines = str(ltxt).split("\n")
            rlines = str(rtxt).split("\n")
            nlines = max(len(llines), len(rlines))
            rh = fs + (nlines - 1) * line_h
            row_layouts.append((cur_y, rh, llines, rlines))
            cur_y += rh + row_gap
        h = (cur_y - row_gap + pad_y) - y

        self.layers["blocks"].append(
            f'<g id="{xml_esc(gid)}" data-kind="listcard">\n'
            f'    <rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" '
            f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>\n'
            f'  </g>'
        )
        self._track(x, y, x + w, y + h)

        if title:
            self.text(x + w / 2.0, y + pad_y, title, fs=title_fs, bold=True, valign="top", color=st["text"], layer="blocks")

        ax0 = x + pad_x + left_col_w + 3.0
        ax1 = ax0 + arrow_w
        right_cx = (ax1 + 4.0 + x + w - pad_x) / 2.0
        for ry, rh, llines, rlines in row_layouts:
            mid_y = ry + rh / 2.0
            self.text(x + pad_x, mid_y, "\n".join(llines), fs=fs, anchor="start", valign="center",
                      line_height=1.12, color=st["text"], layer="blocks")
            self.wire([(ax0, mid_y), (ax1, mid_y)], arrow_end=True, color=st["stroke"],
                      sw=0.9, arrow_size="xs", layer="blocks")
            # Render right-side lines with optional ~~strikethrough~~ support
            total_rh = fs + (len(rlines) - 1) * line_h
            r_top = mid_y - total_rh / 2.0
            for i, rl in enumerate(rlines):
                strike = rl.startswith("~~") and rl.endswith("~~") and len(rl) > 4
                clean_rl = rl[2:-2] if strike else rl
                self.text(right_cx, r_top + i * line_h + fs * 0.5, clean_rl, fs=fs, anchor="middle",
                          valign="center", strikethrough=strike, color=st["text"], layer="blocks")
        return Node(x, y, w, h, id=gid)

    def zoom_callout(
        self,
        src_p1: Tuple[float, float],
        src_p2: Tuple[float, float],
        dst_p1: Tuple[float, float],
        dst_p2: Tuple[float, float],
        color: str = "black",
        sw: float = 0.85,
        dashed: bool = False,
    ) -> None:
        """Crisp diagonal zoom projection lines linking an overview tile to an exploded detail view."""
        col = resolve_color(color)
        da = ' stroke-dasharray="3.5,2.5"' if dashed else ""
        for (a, b) in ((src_p1, dst_p1), (src_p2, dst_p2)):
            self.layers["annotations"].append(
                f'<line x1="{fmt(a[0])}" y1="{fmt(a[1])}" x2="{fmt(b[0])}" y2="{fmt(b[1])}" '
                f'stroke="{col}" stroke-width="{fmt(sw)}"{da}/>'
            )
            self._track(a[0], a[1], b[0], b[1])

    def subpanel_caption(self, cx: float, y: float, label: str, fs: float = 11.5, bold: bool = False) -> Tuple[float, float, float, float]:
        """Centered academic subfigure caption such as '(a) System Overview' or '(b) PE Microarchitecture'."""
        return self.text(cx, y, label, fs=fs, bold=bold, anchor="middle", valign="top", color="black", layer="annotations")

    def fifo(
        self,
        x: float,
        y: float,
        w: float = 22.0,
        h: float = 14.0,
        cells: int = 3,
        style: str = "reg",
        sw: float = 0.95,
        id: str = "",
    ) -> Node:
        """Segmented green FIFO/Queue icon."""
        return self.mini_queue(x, y, w, h, cells=cells, orient="h", style=style, sw=sw, id=id)

    def bitstruct_bar(
        self,
        x: float,
        y: float,
        w: float = 22.0,
        h: float = 150.0,
        fields: Sequence[Tuple[str, float]] = (),
        side_label: str = "",
        label_side: str = "left",
        style: str = "interface",
        sw: float = 1.0,
        fs: float = 9.5,
        id: str = "",
    ) -> Node:
        """Authentic Orange A + Orange D vertical message pack/unpack rail."""
        st = STYLES.get(style, STYLES["interface"])
        gid = id or self._next_id("bitstruct")
        self.layers["blocks"].append(
            f'<g id="{xml_esc(gid)}" data-kind="bitstruct">\n'
            f'    <rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" '
            f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>\n'
            f'  </g>'
        )
        self._track(x, y, x + w, y + h)
        extra: Dict[str, Tuple[float, float]] = {}
        for fname, frac in fields:
            fy = y + h * frac
            self.text(x + w / 2.0, fy, fname, fs=fs, color="black", rotate=-90, layer="blocks")
            extra[f"{fname}_left"] = (x, fy)
            extra[f"{fname}_right"] = (x + w, fy)
        if side_label:
            if label_side == "left":
                self.text(x - 12, y + h / 2.0, side_label, fs=fs + 0.5, bold=True, color="black", rotate=-90)
            else:
                self.text(x + w + 12, y + h / 2.0, side_label, fs=fs + 0.5, bold=True, color="black", rotate=-90)
        return Node(x, y, w, h, id=gid, extra_ports=extra)

    def fsm_state(
        self,
        cx: float,
        cy: float,
        r: float = 24.0,
        label: str = "",
        style: str = "neutral",
        sw: float = 1.0,
        fs: float = 10.5,
        bold: bool = False,
        id: str = "",
    ) -> Node:
        st = STYLES.get(style, STYLES["neutral"])
        gid = id or self._next_id("state")
        self.layers["blocks"].append(
            f'<g id="{xml_esc(gid)}" data-kind="state">\n'
            f'    <circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" '
            f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{fmt(sw)}"/>\n'
            f'  </g>'
        )
        self._track(cx - r, cy - r, cx + r, cy + r)
        if label:
            self.text(cx, cy, label, fs=fs, bold=bold, color=st["text"], layer="blocks")
        return Node(cx - r, cy - r, 2 * r, 2 * r, id=gid)

    # -----------------------------------------------------------------------
    # Wires, Control Wires, Junction Dots, Val/Rdy Bundles & Lassos
    # -----------------------------------------------------------------------
    def wire(
        self,
        pts: Sequence[Tuple[float, float]],
        arrow_end: bool = True,
        arrow_start: bool = False,
        color: str = "black",
        sw: float = 0.90,
        dashed: bool = False,
        arrow_size: Optional[str] = None,
        arrow_style: Optional[str] = None,
        label: Optional[str] = None,
        label_pos: Any = "mid",
        label_dx: float = 0.0,
        label_dy: float = -6.5,
        label_fs: float = 10.0,
        label_color: Optional[str] = None,
        label_anchor: str = "middle",
        mask_label: bool = False,
        bit_width: Optional[str] = None,
        bit_width_seg: int = 0,
        bit_width_pos: Optional[Tuple[float, float]] = None,
        layer: str = "wires",
    ) -> None:
        if len(pts) < 2:
            return
        col = resolve_color(color)
        sz = arrow_size or ("lg" if sw >= 1.8 else ("sm" if sw <= 0.95 else "md"))
        attrs = [
            'fill="none"',
            f'stroke="{col}"',
            f'stroke-width="{fmt(sw)}"',
            'stroke-linejoin="miter"',
        ]
        if dashed:
            attrs.append('stroke-dasharray="3.5,2.5"')
        if arrow_end:
            attrs.append(f'marker-end="url(#{self._ensure_arrow(col, sz, start=False, arrow_style=arrow_style)})"')
        if arrow_start:
            attrs.append(f'marker-start="url(#{self._ensure_arrow(col, sz, start=True, arrow_style=arrow_style)})"')

        clean_pts = [pts[0]]
        for pt in pts[1:]:
            if abs(pt[0] - clean_pts[-1][0]) > 1e-4 or abs(pt[1] - clean_pts[-1][1]) > 1e-4:
                clean_pts.append(pt)
        if len(clean_pts) < 2:
            return
        d = "M " + " L ".join(f"{fmt(px)},{fmt(py)}" for px, py in clean_pts)
        self.layers[layer].append(f'<path d="{d}" {" ".join(attrs)}/>')
        for px, py in clean_pts:
            self._track(px - sw, py - sw, px + sw, py + sw)

        if bit_width is not None:
            idx = min(bit_width_seg, len(clean_pts) - 2)
            ax, ay = clean_pts[idx]
            bx, by = clean_pts[idx + 1]
            if bit_width_pos is not None:
                mx, my = bit_width_pos
            else:
                mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
            self.layers["annotations"].append(
                f'<line x1="{fmt(mx - 3.5)}" y1="{fmt(my + 4.5)}" x2="{fmt(mx + 3.5)}" y2="{fmt(my - 4.5)}" '
                f'stroke="{col}" stroke-width="0.95"/>'
            )
            if abs(bx - ax) >= abs(by - ay):
                self.text(mx, my - 9.5, bit_width, fs=label_fs, color=label_color or col)
            else:
                self.text(mx - 7.5, my, bit_width, fs=label_fs, anchor="end", color=label_color or col)

        if label:
            if isinstance(label_pos, tuple):
                lx, ly = label_pos
            elif label_pos == "start":
                lx, ly = clean_pts[0][0] + label_dx, clean_pts[0][1] + label_dy
            elif label_pos == "end":
                lx, ly = clean_pts[-1][0] + label_dx, clean_pts[-1][1] + label_dy
            else:
                best_i = max(range(len(clean_pts) - 1),
                             key=lambda i: math.hypot(clean_pts[i+1][0] - clean_pts[i][0], clean_pts[i+1][1] - clean_pts[i][1]))
                lx = (clean_pts[best_i][0] + clean_pts[best_i + 1][0]) / 2.0 + label_dx
                ly = (clean_pts[best_i][1] + clean_pts[best_i + 1][1]) / 2.0 + label_dy
            self.text(lx, ly, label, fs=label_fs, color=label_color or col,
                      anchor=label_anchor, mask=mask_label, layer="annotations")

    def ctrl_wire(
        self,
        pts: Sequence[Tuple[float, float]],
        label: Optional[str] = None,
        arrow_end: bool = True,
        sw: float = 0.9,
        dashed: bool = False,
        label_pos: Any = "start",
        label_dx: float = 0.0,
        label_dy: float = 0.0,
        label_fs: float = 9.5,
        label_anchor: str = "middle",
    ) -> None:
        """Authentic Batten blue control wire + blue control label."""
        self.wire(
            pts, arrow_end=arrow_end, color="ctrl_blue", sw=sw, dashed=dashed,
            arrow_size="sm", label=label, label_pos=label_pos,
            label_dx=label_dx, label_dy=label_dy, label_fs=label_fs,
            label_color="ctrl_blue", label_anchor=label_anchor,
        )

    def dot(self, x: float, y: float, color: str = "black", r: float = 2.0) -> None:
        col = resolve_color(color)
        self.layers["wires"].append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(r)}" fill="{col}"/>')
        self._track(x - r, y - r, x + r, y + r)

    # -----------------------------------------------------------------------
    # V3 Sleek Routing: Handle Connectors, Smooth Inkscape S-Curves & Callout Arrows
    # -----------------------------------------------------------------------
    def scurve(
        self,
        p1: Tuple[float, float],
        p2: Tuple[float, float],
        orient: str = "h",          # "h" (horizontal tangents) or "v" (vertical tangents)
        tension: float = 0.50,
        arrow_end: bool = True,
        arrow_start: bool = False,
        color: str = "black",
        sw: float = 0.90,
        dashed: bool = False,
        arrow_size: str = "sm",
        arrow_style: Optional[str] = None,
        label: Optional[str] = None,
        label_pos: Optional[Tuple[float, float]] = None,
        label_fs: float = 9.8,
        label_color: Optional[str] = None,
        mask_label: bool = False,
        layer: str = "wires",
    ) -> None:
        """Smooth Inkscape cubic Bezier S-curve (authentic XLOOPS GPP->LLFU fan-out & T08 designer curve)."""
        x1, y1 = p1
        x2, y2 = p2
        col = resolve_color(color)
        if orient == "v":
            dy = (y2 - y1) * tension
            c1, c2 = (x1, y1 + dy), (x2, y2 - dy)
        else:
            dx = (x2 - x1) * tension
            c1, c2 = (x1 + dx, y1), (x2 - dx, y2)
        d_str = f"M {fmt(x1)},{fmt(y1)} C {fmt(c1[0])},{fmt(c1[1])} {fmt(c2[0])},{fmt(c2[1])} {fmt(x2)},{fmt(y2)}"
        attrs = ['fill="none"', f'stroke="{col}"', f'stroke-width="{fmt(sw)}"']
        if dashed:
            attrs.append('stroke-dasharray="3.5,2.5"')
        if arrow_end:
            attrs.append(f'marker-end="url(#{self._ensure_arrow(col, arrow_size, start=False, arrow_style=arrow_style)})"')
        if arrow_start:
            attrs.append(f'marker-start="url(#{self._ensure_arrow(col, arrow_size, start=True, arrow_style=arrow_style)})"')
        self.layers[layer].append(f'<path d="{d_str}" {" ".join(attrs)}/>')
        self._track(min(x1, x2) - sw, min(y1, y2) - sw, max(x1, x2) + sw, max(y1, y2) + sw)
        if label:
            lx, ly = label_pos if label_pos else ((x1 + x2) / 2.0, (y1 + y2) / 2.0 - 6.0)
            self.text(lx, ly, label, fs=label_fs, color=label_color or col, mask=mask_label, layer="annotations")

    def connect(
        self,
        p1: Tuple[float, float],
        p2: Tuple[float, float],
        route: str = "auto",        # "auto", "direct", "hv", "vh", "hvh", "vhv", "scurve"
        mid: Optional[float] = None,
        orient: str = "h",
        **kwargs: Any,
    ) -> None:
        """Handle-to-handle connector eliminating raw manual jog arithmetic."""
        x1, y1 = p1
        x2, y2 = p2
        if route == "scurve":
            self.scurve(p1, p2, orient=orient, **kwargs)
            return
        if route == "auto":
            if abs(x1 - x2) < 1e-3 or abs(y1 - y2) < 1e-3:
                pts = [p1, p2]
            elif abs(x2 - x1) >= abs(y2 - y1):
                mx = mid if mid is not None else (x1 + x2) / 2.0
                pts = [p1, (mx, y1), (mx, y2), p2]
            else:
                my = mid if mid is not None else (y1 + y2) / 2.0
                pts = [p1, (x1, my), (x2, my), p2]
        elif route == "direct":
            pts = [p1, p2]
        elif route == "hv":
            pts = [p1, (x2, y1), p2]
        elif route == "vh":
            pts = [p1, (x1, y2), p2]
        elif route == "hvh":
            mx = mid if mid is not None else (x1 + x2) / 2.0
            pts = [p1, (mx, y1), (mx, y2), p2]
        elif route == "vhv":
            my = mid if mid is not None else (y1 + y2) / 2.0
            pts = [p1, (x1, my), (x2, my), p2]
        else:
            pts = [p1, p2]
        self.wire(pts, **kwargs)

    def callout_arrow(
        self,
        src: Tuple[float, float],
        dst: Tuple[float, float],
        c1: Optional[Tuple[float, float]] = None,
        c2: Optional[Tuple[float, float]] = None,
        dot_r: float = 2.4,
        color: str = "black",
        sw: float = 1.35,
        arrow_size: str = "md",
        layer: str = "annotations",
    ) -> None:
        """Authentic UE-CGRA Fig. 6 organic curved zoom/section callout arrow:
        starts with a crisp filled origin dot ● and sweeps with a sleek cubic Bezier + feathered dart."""
        x1, y1 = src
        x2, y2 = dst
        col = resolve_color(color)
        dx, dy = x2 - x1, y2 - y1
        if c1 is None:
            c1 = (x1 + dx * 0.45, y1 + dy * 0.08)
        if c2 is None:
            c2 = (x1 + dx * 0.55, y2 - dy * 0.08)
        d_str = f"M {fmt(x1)},{fmt(y1)} C {fmt(c1[0])},{fmt(c1[1])} {fmt(c2[0])},{fmt(c2[1])} {fmt(x2)},{fmt(y2)}"
        mid = self._ensure_arrow(col, arrow_size, start=False, arrow_style="dart")
        parts = []
        if dot_r > 0:
            parts.append(f'<circle cx="{fmt(x1)}" cy="{fmt(y1)}" r="{fmt(dot_r)}" fill="{col}"/>')
        parts.append(
            f'<path d="{d_str}" fill="none" stroke="{col}" stroke-width="{fmt(sw)}" marker-end="url(#{mid})"/>'
        )
        self.layers[layer].append("\n  ".join(parts))
        self._track(min(x1, x2, c1[0], c2[0]) - dot_r, min(y1, y2, c1[1], c2[1]) - dot_r,
                    max(x1, x2, c1[0], c2[0]) + dot_r, max(y1, y2, c1[1], c2[1]) + dot_r)

    # -----------------------------------------------------------------------
    # V3 Batten Micro-Glyph Kit (Visual Structure Inside Modules!)
    # -----------------------------------------------------------------------
    def micro_alu(
        self,
        x: float,
        y: float,
        w: float = 18.0,
        h: float = 14.0,
        facing: str = "down",
        fill: str = "gray_light",
        stroke: str = "black",
        sw: float = 0.75,
        layer: str = "blocks",
    ) -> Node:
        """Tiny sleek ALU chevron icon tucked inside core/compute blocks (HammerBlade Fig. 2 style)."""
        fc, sc = resolve_color(fill), resolve_color(stroke)
        taper = w * 0.22
        nw = w * 0.16
        nd = h * 0.36
        cx = x + w / 2.0
        if facing == "down":
            pts = [(x, y), (cx - nw, y), (cx, y + nd), (cx + nw, y), (x + w, y),
                   (x + w - taper, y + h), (x + taper, y + h)]
        else:
            pts = [(x + taper, y), (x + w - taper, y), (x + w, y + h),
                   (cx + nw, y + h), (cx, y + h - nd), (cx - nw, y + h), (x, y + h)]
        pstr = " ".join(f"{fmt(px)},{fmt(py)}" for px, py in pts)
        self.layers[layer].append(
            f'<polygon points="{pstr}" fill="{fc}" stroke="{sc}" stroke-width="{fmt(sw)}" stroke-linejoin="miter"/>'
        )
        self._track(x, y, x + w, y + h)
        return Node(x, y, w, h)

    def micro_regfile(
        self,
        x: float,
        y: float,
        w: float = 16.0,
        h: float = 14.0,
        rows: int = 4,
        fill: str = "gray_light",
        stroke: str = "black",
        sw: float = 0.7,
        layer: str = "blocks",
    ) -> Node:
        """Tiny hatched regfile/memory icon tucked inside cores (HammerBlade Fig. 2 style)."""
        fc, sc = resolve_color(fill), resolve_color(stroke)
        parts = [f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" fill="{fc}" stroke="{sc}" stroke-width="{fmt(sw)}"/>']
        for i in range(1, rows):
            ry = y + h * i / rows
            parts.append(
                f'<line x1="{fmt(x + 1)}" y1="{fmt(ry)}" x2="{fmt(x + w - 1)}" y2="{fmt(ry)}" '
                f'stroke="#666666" stroke-width="{fmt(sw * 0.75)}" stroke-dasharray="1.8,1.2"/>'
            )
        self.layers[layer].append('<g data-kind="micro-rf">\n    ' + "\n    ".join(parts) + "\n  </g>")
        self._track(x, y, x + w, y + h)
        return Node(x, y, w, h)

    def micro_grid(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        rows: int = 4,
        cols: int = 4,
        cell_fill: str = "white",
        stroke: str = "black",
        highlight_cells: Optional[Dict[Tuple[int, int], str]] = None,
        cell_labels: Optional[Dict[Tuple[int, int], str]] = None,
        fs: float = 8.0,
        sw: float = 0.65,
        layer: str = "blocks",
    ) -> Node:
        """Compact tile/PE/matrix miniature grid (UE-CGRA embedded 4x4 PEs, tensor/weight matrices)."""
        hl = highlight_cells or {}
        lbls = cell_labels or {}
        cw, ch = w / max(1, cols), h / max(1, rows)
        sc = resolve_color(stroke)
        parts = []
        for r in range(rows):
            for c in range(cols):
                cx0, cy0 = x + c * cw, y + r * ch
                fc = resolve_color(hl.get((r, c), cell_fill))
                parts.append(
                    f'<rect x="{fmt(cx0)}" y="{fmt(cy0)}" width="{fmt(cw)}" height="{fmt(ch)}" '
                    f'fill="{fc}" stroke="{sc}" stroke-width="{fmt(sw)}"/>'
                )
        self.layers[layer].append('<g data-kind="micro-grid">\n    ' + "\n    ".join(parts) + "\n  </g>")
        for (r, c), txt in lbls.items():
            self.text(x + (c + 0.5) * cw, y + (r + 0.5) * ch, txt, fs=fs, color="black", layer=layer)
        self._track(x, y, x + w, y + h)
        return Node(x, y, w, h)

    def micro_tokens(
        self,
        x: float,
        y: float,
        n: int = 4,
        cell_w: float = 12.0,
        cell_h: float = 13.0,
        orient: str = "h",
        highlights: Optional[Dict[int, str]] = None,
        labels: Optional[Sequence[str]] = None,
        stroke: str = "black",
        fs: float = 8.5,
        sw: float = 0.75,
        layer: str = "blocks",
    ) -> Node:
        """Crisp token/vector strip encoding ML tokens, slots, or bitfields visually."""
        hl = highlights or {}
        sc = resolve_color(stroke)
        parts = []
        for i in range(n):
            cx0 = x + (i * cell_w if orient == "h" else 0.0)
            cy0 = y + (0.0 if orient == "h" else i * cell_h)
            fc = resolve_color(hl.get(i, "white"))
            parts.append(
                f'<rect x="{fmt(cx0)}" y="{fmt(cy0)}" width="{fmt(cell_w)}" height="{fmt(cell_h)}" '
                f'fill="{fc}" stroke="{sc}" stroke-width="{fmt(sw)}"/>'
            )
        self.layers[layer].append('<g data-kind="micro-tokens">\n    ' + "\n    ".join(parts) + "\n  </g>")
        if labels:
            for i, lb in enumerate(labels[:n]):
                if not lb:
                    continue
                cx = x + (i + 0.5) * cell_w if orient == "h" else x + cell_w / 2.0
                cy = y + cell_h / 2.0 if orient == "h" else y + (i + 0.5) * cell_h
                self.math_text(cx, cy, lb, fs=fs, color="black", layer=layer)
        tw = n * cell_w if orient == "h" else cell_w
        th = cell_h if orient == "h" else n * cell_h
        self._track(x, y, x + tw, y + th)
        return Node(x, y, tw, th)

    def metric_table(
        self,
        x: float,
        y: float,
        headers: Sequence[str],
        rows: Sequence[Sequence[str]],
        col_widths: Sequence[float],
        row_h: float = 17.0,
        highlight_cells: Optional[Dict[Tuple[int, int], str]] = None,
        fs: float = 9.8,
        sw: float = 0.75,
        layer: str = "blocks",
    ) -> Node:
        """Crisp booktabs-inspired hairline academic comparison table (clean black rules, restrained shading)."""
        hl = highlight_cells or {}
        total_w = sum(col_widths)
        total_h = (1 + len(rows)) * row_h
        all_rows = [list(headers)] + [list(r) for r in rows]
        parts = []
        for r_idx, row in enumerate(all_rows):
            ry = y + r_idx * row_h
            cx = x
            for c_idx, val in enumerate(row):
                cw = col_widths[c_idx]
                default_fill = "gray_bg" if r_idx == 0 else "white"
                fc = resolve_color(hl.get((r_idx, c_idx), default_fill))
                parts.append(
                    f'<rect x="{fmt(cx)}" y="{fmt(ry)}" width="{fmt(cw)}" height="{fmt(row_h)}" '
                    f'fill="{fc}" stroke="#b3b3b3" stroke-width="0.5"/>'
                )
                cx += cw
        # Crisp booktabs outer & header black rules
        parts.append(f'<line x1="{fmt(x)}" y1="{fmt(y)}" x2="{fmt(x + total_w)}" y2="{fmt(y)}" stroke="#000000" stroke-width="{fmt(sw * 1.4)}"/>')
        parts.append(f'<line x1="{fmt(x)}" y1="{fmt(y + row_h)}" x2="{fmt(x + total_w)}" y2="{fmt(y + row_h)}" stroke="#000000" stroke-width="{fmt(sw * 1.1)}"/>')
        parts.append(f'<line x1="{fmt(x)}" y1="{fmt(y + total_h)}" x2="{fmt(x + total_w)}" y2="{fmt(y + total_h)}" stroke="#000000" stroke-width="{fmt(sw * 1.4)}"/>')
        self.layers[layer].append('<g data-kind="table">\n    ' + "\n    ".join(parts) + "\n  </g>")
        for r_idx, row in enumerate(all_rows):
            ry = y + (r_idx + 0.5) * row_h
            cx = x
            for c_idx, val in enumerate(row):
                cw = col_widths[c_idx]
                self.text(cx + cw / 2.0, ry, str(val), fs=fs, bold=(r_idx == 0), color="black", layer=layer)
                cx += cw
        self._track(x, y, x + total_w, y + total_h)
        return Node(x, y, total_w, total_h)

    def val_rdy(
        self,
        p1: Tuple[float, float],
        p2: Tuple[float, float],
        pitch: float = 4.5,
        label: str = "",
        lasso: bool = True,
        lasso_t: float = 0.5,
        label_xy: Optional[Tuple[float, float]] = None,
        label_anchor: str = "start",
        color: str = "black",
        sw: float = 1.0,
        fs: float = 10.5,
    ) -> None:
        """Authentic Batten 3-arrow Latency-Insensitive Val/Rdy bundle (2 forward, 1 backward)
        plus optional dashed oval channel lasso and dashed leader line."""
        x1, y1 = p1
        x2, y2 = p2
        horiz = abs(x2 - x1) >= abs(y2 - y1)
        if horiz:
            offsets = [-pitch, 0.0, pitch]
            self.wire([(x1, y1 + offsets[0]), (x2, y2 + offsets[0])], arrow_end=True, color=color, sw=sw, arrow_size="xs")
            self.wire([(x1, y1 + offsets[1]), (x2, y2 + offsets[1])], arrow_end=True, color=color, sw=sw, arrow_size="xs")
            self.wire([(x2, y2 + offsets[2]), (x1, y1 + offsets[2])], arrow_end=True, color=color, sw=sw, arrow_size="xs")
            cx = x1 + (x2 - x1) * lasso_t
            cy = (y1 + y2) / 2.0
            rx, ry = 4.0, pitch + 4.0
        else:
            offsets = [-pitch, 0.0, pitch]
            self.wire([(x1 + offsets[0], y1), (x2 + offsets[0], y2)], arrow_end=True, color=color, sw=sw, arrow_size="xs")
            self.wire([(x1 + offsets[1], y1), (x2 + offsets[1], y2)], arrow_end=True, color=color, sw=sw, arrow_size="xs")
            self.wire([(x2 + offsets[2], y2), (x1 + offsets[2], y1)], arrow_end=True, color=color, sw=sw, arrow_size="xs")
            cx = (x1 + x2) / 2.0
            cy = y1 + (y2 - y1) * lasso_t
            rx, ry = pitch + 4.0, 4.0

        if lasso and label:
            self.layers["annotations"].append(
                f'<ellipse cx="{fmt(cx)}" cy="{fmt(cy)}" rx="{fmt(rx)}" ry="{fmt(ry)}" '
                f'fill="none" stroke="#404040" stroke-width="0.75" stroke-dasharray="2,1.6"/>'
            )
            self._track(cx - rx, cy - ry, cx + rx, cy + ry)
            if label_xy is not None:
                lx, ly = label_xy
                if horiz:
                    sy = cy - ry if ly < cy else cy + ry
                    lpts = [(cx, sy), (cx, ly), (lx, ly)]
                    tx = lx + 3 if label_anchor == "start" else lx - 3
                else:
                    sx = cx - rx if lx < cx else cx + rx
                    lpts = [(sx, cy), (lx, cy), (lx, ly)]
                    tx = lx + 3 if label_anchor == "start" else lx - 3
                dedup = [lpts[0]]
                for pt in lpts[1:]:
                    if abs(pt[0] - dedup[-1][0]) > 1e-4 or abs(pt[1] - dedup[-1][1]) > 1e-4:
                        dedup.append(pt)
                ld = "M " + " L ".join(f"{fmt(px)},{fmt(py)}" for px, py in dedup)
                self.layers["annotations"].append(
                    f'<path d="{ld}" fill="none" stroke="#404040" stroke-width="0.75" stroke-dasharray="2,1.6"/>'
                )
                self.text(tx, ly, label, fs=fs, anchor=label_anchor, color="black")
        elif label:
            lx, ly = label_xy if label_xy else (cx, cy - pitch - 7)
            self.text(lx, ly, label, fs=fs, anchor=label_anchor, color="black")

    def glossary(
        self,
        x: float,
        y: float,
        items: Sequence[Tuple[str, str]],
        title: str = "",
        fs: float = 10.0,
        key_w: float = 28.0,
        line_h: float = 13.0,
        border: bool = False,
    ) -> Node:
        """Compact abbreviation glossary tucked into structural corner pockets (borderless by default!)."""
        cy = y
        max_x = x + key_w + 40
        if title:
            tb = self.text(x, cy, title, fs=fs + 0.5, bold=True, anchor="start", valign="top")
            max_x = max(max_x, tb[2])
            cy += line_h + 1
        for k, v in items:
            self.text(x, cy, k, fs=fs, bold=False, anchor="start", valign="top")
            vb = self.text(x + key_w, cy, f"= {v}", fs=fs, anchor="start", valign="top")
            max_x = max(max_x, vb[2])
            cy += line_h
        h = cy - y
        w = max_x - x
        if border:
            self.layers["containers"].append(
                f'<rect x="{fmt(x - 5)}" y="{fmt(y - 3)}" width="{fmt(w + 10)}" height="{fmt(h + 5)}" '
                f'fill="#ffffff" stroke="#8c8c8c" stroke-width="0.75" stroke-dasharray="3,2"/>'
            )
            self._track(x - 5, y - 3, x + w + 5, y + h + 2)
        return Node(x, y, w, h)

    # -----------------------------------------------------------------------
    # Serialization with Tight Auto-ViewBox & Inkscape Compatibility
    # -----------------------------------------------------------------------
    def to_svg(self, auto_fit: bool = True, pad: float = 8.0, bg: str = "#ffffff") -> str:
        if auto_fit and math.isfinite(self._bbox[0]):
            vx = math.floor(self._bbox[0] - pad)
            vy = math.floor(self._bbox[1] - pad)
            vw = math.ceil((self._bbox[2] - self._bbox[0]) + 2 * pad)
            vh = math.ceil((self._bbox[3] - self._bbox[1]) + 2 * pad)
        else:
            vx, vy, vw, vh = 0, 0, self.width, self.height

        lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<svg xmlns="http://www.w3.org/2000/svg"',
            '     xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"',
            '     xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"',
            f'     viewBox="{fmt(vx)} {fmt(vy)} {fmt(vw)} {fmt(vh)}" width="{fmt(vw)}" height="{fmt(vh)}" role="img">',
        ]
        if self.title:
            lines.append(f"  <title>{xml_esc(self.title)}</title>")
        if self.desc:
            lines.append(f"  <desc>{xml_esc(self.desc)}</desc>")

        lines.append(
            f'  <sodipodi:namedview pagecolor="#ffffff" bordercolor="#666666" inkscape:document-units="px" showgrid="true">\n'
            f'    <inkscape:grid type="xygrid" spacingx="{self.grid}" spacingy="{self.grid}" empspacing="5" snapvisiblegridlinesonly="true"/>\n'
            f'  </sodipodi:namedview>'
        )

        if self._markers:
            lines.append("  <defs>")
            for mdef in self._markers.values():
                lines.append("  " + mdef)
            lines.append("  </defs>")

        if bg and bg != "none":
            lines.append(
                f'  <rect id="canvas-bg" x="{fmt(vx)}" y="{fmt(vy)}" width="{fmt(vw)}" height="{fmt(vh)}" fill="{bg}" stroke="none"/>'
            )

        layer_labels = {
            "bg": "Background & Stage Dividers",
            "containers": "Containers & Frames",
            "wires": "Wires & Buses",
            "blocks": "Modules & Primitives",
            "annotations": "Labels & Annotations",
        }
        for key in ("bg", "containers", "wires", "blocks", "annotations"):
            items = self.layers[key]
            if not items:
                continue
            lines.append(
                f'  <g id="layer-{key}" inkscape:groupmode="layer" inkscape:label="{xml_esc(layer_labels[key])}">'
            )
            for it in items:
                lines.append("    " + it)
            lines.append("  </g>")

        lines.append("</svg>")
        return "\n".join(lines) + "\n"

    def save(self, out_path: str, auto_fit: bool = True, pad: float = 8.0, bg: str = "#ffffff") -> str:
        svg_text = self.to_svg(auto_fit=auto_fit, pad=pad, bg=bg)
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(svg_text)
        return out_path
