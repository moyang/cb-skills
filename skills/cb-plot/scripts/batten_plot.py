#!/usr/bin/env python3
"""
batten_plot.py — Zero-dependency pure Python SVG 1.1 publication plotting engine
in Prof. Christopher Batten's authentic Cornell/BRG academic paper visual style.

Features:
  - Authentic cbatten.gpl palette + strict Batten Color Priority Ladder:
      0. Neutral White/Gray (baseline) -> 1. Green -> 2. Blue -> 3. Yellow -> 4. Orange -> 5. Red (alert/proposed)
  - True-to-print column widths: single-col (340-400 px), double-col (640-720 px)
  - Authentic Times New Roman ("times", default for papers) or Helvetica/Arial ("helvetica", slides/modern)
  - Clean Inkscape-editable SVG 1.1 layers (bg, grid, data, axes, annotations, legend)
  - Grayscale-safe native SVG 1.1 <pattern> hatches (///, \\\\, xxx, ..., ---, |||) + distinct markers
  - Core architecture/systems/ML plot idioms:
      * Grouped bar charts with gmean separator, baseline rule, and clipped tall-bar (~) breaks
      * Stacked normalized/raw execution-time, stall, energy & area breakdowns with hatches
      * Multi-series line/scaling sweeps with error bars, shaded bands, and log10 axes
      * Scatter & automatic Pareto frontier hulls + iso-power / iso-EDP / roofline contours
      * Annotated design-space heatmaps with cbatten ramps
      * Multi-panel layouts (1xN, 2xN, custom) with shared compact frameless top/bottom legend
      * Direct on-plot callout arrows (Inkscape feathered darts) + shaded realistic regions
      * Rich math_text (10^{3}, μm^{2}, L_{1}, italic math variables)
"""
from __future__ import annotations

import math
import os
import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union

# ---------------------------------------------------------------------------
# Authentic cbatten.gpl Palette + Strict Color Priority Ladder
# ---------------------------------------------------------------------------
PALETTE: Dict[str, str] = {
    # Blue
    "blue_a": "#e8f6ff", "blue_b": "#9be3f5", "blue_c": "#1bb7df", "blue_d": "#004455",
    # Red
    "red_a": "#fed9d9", "red_b": "#f6a79d", "red_c": "#c51717", "red_d": "#800000",
    # Green
    "green_a": "#ecffd7", "green_b": "#ccf59f", "green_c": "#5ca212", "green_d": "#2b5400",
    # Orange
    "orange_a": "#ffedd7", "orange_b": "#f5cd9e", "orange_c": "#df851b", "orange_d": "#9e5500",
    # Yellow
    "yellow_a": "#fffbd7", "yellow_b": "#fce94f", "yellow_c": "#dcc500", "yellow_d": "#544300",
    # Neutrals & control wire
    "white": "#ffffff",
    "black": "#000000",
    "gray_bg": "#f5f5f5",
    "gray_light": "#e6e6e6",
    "gray_grid": "#cccccc",
    "gray_mid": "#b3b3b3",
    "gray_divider": "#8c8c8c",
    "gray_dark": "#404040",
    "ctrl_blue": "#1b75bc",
}

COLOR_PRIORITY: Tuple[str, ...] = ("green", "blue", "yellow", "orange", "red")

# Built-in named plot palettes strictly aligned to cbatten.gpl & Color Priority Ladder
PLOT_PALETTES: Dict[str, List[str]] = {
    # Multi-hue categorical bars (Green -> Blue -> Yellow -> Orange -> Red)
    "priority":        ["green_b", "blue_b", "yellow_b", "orange_b", "red_b", "gray_mid"],
    # Baseline gray first, then Green -> Blue -> Yellow -> Orange -> Red
    "priority_base":   ["gray_light", "green_b", "blue_b", "yellow_b", "orange_b", "red_b"],
    # Stronger saturation fills (useful for thin bars or dense multi-series)
    "priority_vivid":  ["green_c", "ctrl_blue", "yellow_c", "orange_c", "red_c", "gray_dark"],
    # Classic XLOOPS Fig. 5 / 9 monotonic Green architecture progression
    "green_ramp":      ["white", "green_a", "green_b", "green_c", "green_d"],
    # Monotonic Blue progression
    "blue_ramp":       ["white", "blue_a", "blue_b", "blue_c", "blue_d"],
    # Baseline neutral + Green ramp + Blue highlight
    "gray_green":      ["gray_light", "green_a", "green_b", "green_c", "blue_b", "ctrl_blue"],
    # Stacked breakdown (productive -> memory -> control -> sync -> stall/bottleneck -> idle)
    "breakdown":       ["green_b", "blue_b", "yellow_b", "orange_b", "red_b", "gray_light", "white"],
    # Crisp dark-ink line/marker priority cycle (readable on white paper & B&W print)
    "lines":           ["green_c", "ctrl_blue", "yellow_d", "orange_c", "red_c", "gray_dark"],
}

DEFAULT_HATCHES: Tuple[str, ...] = ("", "///", "...", "\\\\\\", "xxx", "---", "|||")
DEFAULT_MARKERS: Tuple[str, ...] = ("circle", "square", "triangle", "diamond", "inv_triangle", "cross", "star")
DEFAULT_DASHES: Tuple[str, ...] = ("solid", "dashed", "dotted", "dashdot")

DASH_ARRAYS: Dict[str, str] = {
    "solid": "",
    "-": "",
    "dashed": "4,2.5",
    "--": "4,2.5",
    "short_dash": "2.5,2",
    "dotted": "1.2,2.0",
    ":": "1.2,2.0",
    "dashdot": "4.5,2,1.2,2",
    "-.": "4.5,2,1.2,2",
}

FONT_STACKS: Dict[str, str] = {
    "times":     "'Times New Roman', Times, 'Liberation Serif', 'Nimbus Roman', serif",
    "helvetica": "Helvetica, 'Helvetica Neue', Arial, 'Liberation Sans', sans-serif",
    "palatino":  "'Palatino Linotype', Palatino, 'Book Antiqua', Georgia, serif",
    "mono":      "Consolas, 'Courier New', 'DejaVu Sans Mono', monospace",
}
FONT_MODE_ALIASES: Dict[str, str] = {
    "times": "times", "serif": "times", "paper": "times",
    "helvetica": "helvetica", "sans": "helvetica", "arial": "helvetica", "slide": "helvetica",
    "palatino": "palatino",
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def xml_esc(s: Any) -> str:
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


def resolve_color(c: Optional[str]) -> str:
    if c is None:
        return "none"
    key = c.strip().lower()
    return PALETTE.get(key, c)


def fmt(v: float) -> str:
    r = round(float(v), 2)
    return str(int(r)) if r == int(r) else f"{r:g}"


def hex_luminance(hx: str) -> float:
    hx = resolve_color(hx).lstrip("#")
    if len(hx) == 3:
        hx = "".join(ch * 2 for ch in hx)
    if len(hx) != 6:
        return 255.0
    r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
    return 0.299 * r + 0.587 * g + 0.114 * b


def _interp_hex(c0: str, c1: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    h0 = resolve_color(c0).lstrip("#")
    h1 = resolve_color(c1).lstrip("#")
    r = round(int(h0[0:2], 16) * (1 - t) + int(h1[0:2], 16) * t)
    g = round(int(h0[2:4], 16) * (1 - t) + int(h1[2:4], 16) * t)
    b = round(int(h0[4:6], 16) * (1 - t) + int(h1[4:6], 16) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def cbatten_cmap_color(t: float, cmap: str = "green") -> str:
    """Map normalized t in [0, 1] onto an authentic discrete/smooth cbatten.gpl ramp."""
    t = max(0.0, min(1.0, t))
    ramps = {
        "green":  ["white", "green_a", "green_b", "green_c", "green_d"],
        "blue":   ["white", "blue_a", "blue_b", "blue_c", "blue_d"],
        "yellow": ["white", "yellow_a", "yellow_b", "yellow_c", "yellow_d"],
        "orange": ["white", "orange_a", "orange_b", "orange_c", "orange_d"],
        "red":    ["white", "red_a", "red_b", "red_c", "red_d"],
        "diverging": ["blue_c", "blue_b", "blue_a", "white", "red_a", "red_b", "red_c"],
        "green_red": ["green_c", "green_b", "green_a", "white", "red_a", "red_b", "red_c"],
    }
    stops = ramps.get(cmap, ramps["green"])
    # Quantize to authentic cbatten stops when cmap has <=5 stops or snap cleanly
    idx_f = t * (len(stops) - 1)
    i0 = int(math.floor(idx_f))
    i1 = min(len(stops) - 1, i0 + 1)
    frac = idx_f - i0
    # Use discrete authentic cbatten.gpl hexes (keeps 100% palette compliance!)
    return resolve_color(stops[i0 if frac < 0.5 else i1])


def strip_math_markup(text: str) -> str:
    s = re.sub(r"[_^]\{([^}]*)\}", r"\1", str(text))
    s = re.sub(r"\*([^*]+)\*", r"\1", s)
    return s


def est_text_width(text: str, fs: float = 9.0, bold: bool = False,
                   mono: bool = False, serif: bool = True) -> float:
    """Empirical glyph-width estimator calibrated for Times New Roman, Helvetica/Arial, and Consolas."""
    plain = strip_math_markup(text)
    if not plain:
        return 0.0
    if mono:
        return len(plain) * fs * 0.58
    narrow = set("ilIjtf1!|.,:;`'()[] /−-")
    wide = set("mwMW@#%&QOGD×")
    w = 0.0
    for ch in plain:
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
    # Slightly reduce estimate if superscripts/subscripts are present
    sup_sub_chars = sum(len(m.group(1)) for m in re.finditer(r"[_^]\{([^}]*)\}", str(text)))
    if sup_sub_chars > 0:
        w -= sup_sub_chars * 0.14
    factor = 1.06 if bold else 1.0
    return max(0.0, w * fs * factor)


def format_tick_num(v: float, fmt_spec: Optional[str] = None) -> str:
    """Format tick numbers cleanly with true Unicode minus U+2212."""
    if fmt_spec:
        if callable(fmt_spec):
            s = str(fmt_spec(v))
        else:
            s = fmt_spec.format(v)
    else:
        if abs(v) < 1e-12:
            s = "0"
        elif abs(v) >= 1e5 or (0 < abs(v) < 1e-3):
            exp = int(math.floor(math.log10(abs(v))))
            mant = v / (10 ** exp)
            if abs(mant - 1.0) < 1e-6:
                s = f"10^{{{exp}}}"
            elif abs(mant + 1.0) < 1e-6:
                s = f"−10^{{{exp}}}"
            else:
                s = f"{mant:g}×10^{{{exp}}}"
        elif abs(v - round(v)) < 1e-9:
            s = str(int(round(v)))
        else:
            s = f"{v:.4g}"
    return s.replace("-", "−")


def nice_linear_ticks(vmin: float, vmax: float, target_n: int = 5) -> List[float]:
    if vmax <= vmin:
        return [vmin]
    span = vmax - vmin
    raw_step = span / max(1, target_n - 1)
    mag = 10.0 ** math.floor(math.log10(raw_step))
    norm = raw_step / mag
    if norm <= 1.25:
        step = 1.0 * mag
    elif norm <= 2.25:
        step = 2.0 * mag
    elif norm <= 3.0:
        step = 2.5 * mag
    elif norm <= 6.5:
        step = 5.0 * mag
    else:
        step = 10.0 * mag
    start = math.ceil((vmin - 1e-12 * span) / step) * step
    ticks: List[float] = []
    cur = start
    while cur <= vmax + 1e-9 * span and len(ticks) < 30:
        ticks.append(0.0 if abs(cur) < 1e-12 * span else round(cur, 10))
        cur += step
    return ticks


def nice_log_ticks(vmin: float, vmax: float) -> Tuple[List[float], List[float]]:
    """Return (major_powers_of_10, minor_ticks) within [vmin, vmax]."""
    vmin = max(vmin, 1e-12)
    vmax = max(vmax, vmin * 1.1)
    e0 = int(math.floor(math.log10(vmin)))
    e1 = int(math.ceil(math.log10(vmax)))
    majors: List[float] = []
    minors: List[float] = []
    # Skip every other decade if range > 7 decades
    step = 1 if (e1 - e0) <= 6 else 2
    for e in range(e0, e1 + 1):
        val = 10.0 ** e
        if vmin * (1 - 1e-9) <= val <= vmax * (1 + 1e-9) and ((e - e0) % step == 0):
            majors.append(val)
        if step == 1:
            for m in range(2, 10):
                mv = m * (10.0 ** e)
                if vmin < mv < vmax:
                    minors.append(mv)
    if len(majors) < 2:
        majors = [10.0 ** e for e in range(e0, e1 + 1) if vmin * 0.999 <= 10.0 ** e <= vmax * 1.001]
    return majors, minors


def compute_pareto_frontier(
    xs: Sequence[float],
    ys: Sequence[float],
    mode: str = "max_max",
) -> List[Tuple[float, float]]:
    """Compute sorted Pareto-optimal frontier points.
    mode:
      - 'max_max': maximize X and maximize Y (e.g. Performance vs. Energy Efficiency)
      - 'min_max': minimize X and maximize Y (e.g. Power/Area vs. Performance)
      - 'max_min': maximize X and minimize Y (e.g. Throughput vs. Latency)
      - 'min_min': minimize X and minimize Y (e.g. Area vs. Energy)
    """
    pts = list(zip(xs, ys))
    if not pts:
        return []
    want_max_x = mode.startswith("max")
    want_max_y = mode.endswith("max")
    # Sort so we sweep from best X toward worse X
    pts.sort(key=lambda p: (-p[0] if want_max_x else p[0], -p[1] if want_max_y else p[1]))
    frontier: List[Tuple[float, float]] = []
    best_y = -math.inf if want_max_y else math.inf
    for px, py in pts:
        if (want_max_y and py > best_y) or (not want_max_y and py < best_y):
            frontier.append((px, py))
            best_y = py
    # Return sorted by ascending X for clean left-to-right path drawing
    frontier.sort(key=lambda p: p[0])
    return frontier


def geom_mean(values: Sequence[float]) -> float:
    pos = [v for v in values if v > 0]
    if not pos:
        return 0.0
    return math.exp(sum(math.log(v) for v in pos) / len(pos))


# ---------------------------------------------------------------------------
# SVG Marker Shape Builder (Grayscale-Safe Distinct Geometries)
# ---------------------------------------------------------------------------
def marker_svg(
    shape: str,
    cx: float,
    cy: float,
    r: float,
    fill: str,
    stroke: str = "#000000",
    sw: float = 0.65,
) -> str:
    sh = (shape or "circle").lower()
    if sh in ("o", "circle"):
        return (
            f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{fmt(sw)}"/>'
        )
    if sh in ("s", "square"):
        s = r * 1.72
        return (
            f'<rect x="{fmt(cx - s/2)}" y="{fmt(cy - s/2)}" width="{fmt(s)}" height="{fmt(s)}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{fmt(sw)}"/>'
        )
    if sh in ("^", "triangle", "triangle_up"):
        h = r * 1.25
        w = r * 1.15
        pts = f"{fmt(cx)},{fmt(cy - h)} {fmt(cx - w)},{fmt(cy + h * 0.78)} {fmt(cx + w)},{fmt(cy + h * 0.78)}"
        return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{fmt(sw)}"/>'
    if sh in ("v", "inv_triangle", "triangle_down"):
        h = r * 1.25
        w = r * 1.15
        pts = f"{fmt(cx)},{fmt(cy + h)} {fmt(cx - w)},{fmt(cy - h * 0.78)} {fmt(cx + w)},{fmt(cy - h * 0.78)}"
        return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{fmt(sw)}"/>'
    if sh in ("d", "diamond"):
        d = r * 1.28
        pts = f"{fmt(cx)},{fmt(cy - d)} {fmt(cx + d)},{fmt(cy)} {fmt(cx)},{fmt(cy + d)} {fmt(cx - d)},{fmt(cy)}"
        return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{fmt(sw)}"/>'
    if sh in ("x", "cross"):
        d = r * 0.95
        col = stroke if fill in ("none", "#ffffff") else fill
        return (
            f'<path d="M {fmt(cx - d)},{fmt(cy - d)} L {fmt(cx + d)},{fmt(cy + d)} '
            f'M {fmt(cx + d)},{fmt(cy - d)} L {fmt(cx - d)},{fmt(cy + d)}" '
            f'fill="none" stroke="{col}" stroke-width="{fmt(max(1.2, sw + 0.55))}" stroke-linecap="round"/>'
        )
    if sh in ("+", "plus"):
        d = r * 1.15
        col = stroke if fill in ("none", "#ffffff") else fill
        return (
            f'<path d="M {fmt(cx - d)},{fmt(cy)} L {fmt(cx + d)},{fmt(cy)} '
            f'M {fmt(cx)},{fmt(cy - d)} L {fmt(cx)},{fmt(cy + d)}" '
            f'fill="none" stroke="{col}" stroke-width="{fmt(max(1.2, sw + 0.55))}" stroke-linecap="round"/>'
        )
    if sh in ("*", "star"):
        ro = r * 1.38
        ri = r * 0.58
        pts_list = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            rr = ro if k % 2 == 0 else ri
            pts_list.append(f"{fmt(cx + rr * math.cos(ang))},{fmt(cy + rr * math.sin(ang))}")
        return f'<polygon points="{" ".join(pts_list)}" fill="{fill}" stroke="{stroke}" stroke-width="{fmt(sw)}"/>'
    return marker_svg("circle", cx, cy, r, fill, stroke, sw)


# ---------------------------------------------------------------------------
# Axes Subplot Class
# ---------------------------------------------------------------------------
class Axes:
    def __init__(
        self,
        fig: "BattenPlot",
        x: float,
        y: float,
        w: float,
        h: float,
        xscale: str = "linear",
        yscale: str = "linear",
        boxed: bool = False,
        grid: str = "y",
        spine_lw: float = 0.85,
        tick_len: float = 3.2,
        tick_lw: float = 0.7,
        tick_fs: float = 9.5,
        label_fs: float = 10.5,
        title_fs: float = 10.5,
        panel_id: str = "",
    ):
        self.fig = fig
        self.x = float(x)
        self.y = float(y)
        self.w = float(w)
        self.h = float(h)
        self.xscale = xscale.lower()
        self.yscale = yscale.lower()
        self.boxed = boxed
        self.grid = grid.lower() if grid else "none"
        self.spine_lw = spine_lw
        self.tick_len = tick_len
        self.tick_lw = tick_lw
        self.tick_fs = tick_fs
        self.label_fs = label_fs
        self.title_fs = title_fs
        self.panel_id = panel_id or fig._next_id("ax")

        self._xlim: Optional[Tuple[float, float]] = None
        self._ylim: Optional[Tuple[float, float]] = None
        self._xticks: Optional[List[float]] = None
        self._xticklabels: Optional[List[str]] = None
        self._yticks: Optional[List[float]] = None
        self._yticklabels: Optional[List[str]] = None
        self._x_fmt: Optional[Any] = None
        self._y_fmt: Optional[Any] = None
        self._x_rotate: float = 0.0
        self._x_bold_indices: set[int] = set()
        self._xlabel: str = ""
        self._ylabel: str = ""
        self._xlabel_pad: float = 4.0
        self._ylabel_pad: float = 5.0
        self._title: str = ""
        self._title_pos: str = "top"  # "top" or "bottom"
        self._title_pad: float = 5.0
        self._title_bold: bool = False
        self._show_yticks: bool = True
        self._show_xticks: bool = True
        self._minor_ticks: bool = True

        # Collected data bounds & deferred draw commands
        self._data_x: List[float] = []
        self._data_y: List[float] = []
        self._ops: List[Tuple[str, Dict[str, Any]]] = []
        self._legend_items: List[Dict[str, Any]] = []
        self._line_idx = 0
        self._scatter_idx = 0
        self._chart_kinds: set[str] = set()
        self._bar_baseline_ok: bool = False
        self._finalized: bool = False

    # -- Configuration setters (chainable) --
    def set_xlim(self, xmin: float, xmax: float) -> "Axes":
        self._xlim = (float(xmin), float(xmax))
        return self

    def set_ylim(self, ymin: float, ymax: float) -> "Axes":
        self._ylim = (float(ymin), float(ymax))
        return self

    def set_xscale(self, scale: str) -> "Axes":
        self.xscale = scale.lower()
        return self

    def set_yscale(self, scale: str) -> "Axes":
        self.yscale = scale.lower()
        return self

    def set_xticks(self, ticks: Sequence[float], labels: Optional[Sequence[str]] = None,
                   rotate: Optional[float] = None) -> "Axes":
        self._xticks = [float(t) for t in ticks]
        if labels is not None:
            self._xticklabels = [str(lb) for lb in labels]
        if rotate is not None:
            self._x_rotate = float(rotate)
        return self

    def set_yticks(self, ticks: Sequence[float], labels: Optional[Sequence[str]] = None) -> "Axes":
        self._yticks = [float(t) for t in ticks]
        if labels is not None:
            self._yticklabels = [str(lb) for lb in labels]
        return self

    def set_xformat(self, fmt_spec: Any) -> "Axes":
        self._x_fmt = fmt_spec
        return self

    def set_yformat(self, fmt_spec: Any) -> "Axes":
        self._y_fmt = fmt_spec
        return self

    def set_xlabel(self, label: str, pad: float = 4.0) -> "Axes":
        self._xlabel = label
        self._xlabel_pad = pad
        return self

    def set_ylabel(self, label: str, pad: float = 5.0) -> "Axes":
        self._ylabel = label
        self._ylabel_pad = pad
        return self

    def set_title(self, title: str, pos: str = "top", pad: float = 5.0, bold: bool = False) -> "Axes":
        self._title = title
        self._title_pos = pos
        self._title_pad = pad
        self._title_bold = bold
        return self

    def hide_yticks(self) -> "Axes":
        self._show_yticks = False
        return self

    # -- Coordinate transforms (valid after _resolve_limits) --
    def tx(self, vx: float) -> float:
        x0, x1 = self._xlim  # type: ignore
        if self.xscale == "log":
            lx0, lx1 = math.log10(max(x0, 1e-12)), math.log10(max(x1, 1e-12))
            lv = math.log10(max(vx, 1e-12))
            frac = (lv - lx0) / max(1e-12, lx1 - lx0)
        else:
            frac = (vx - x0) / max(1e-12, x1 - x0)
        return self.x + frac * self.w

    def ty(self, vy: float) -> float:
        y0, y1 = self._ylim  # type: ignore
        if self.yscale == "log":
            ly0, ly1 = math.log10(max(y0, 1e-12)), math.log10(max(y1, 1e-12))
            lv = math.log10(max(vy, 1e-12))
            frac = (lv - ly0) / max(1e-12, ly1 - ly0)
        else:
            frac = (vy - y0) / max(1e-12, y1 - y0)
        return self.y + self.h - frac * self.h

    # -- Plot Primitives --
    def grouped_bars(
        self,
        categories: Sequence[str],
        series: Sequence[Union[Dict[str, Any], Tuple[str, Sequence[float]]]],
        *,
        y_min: Optional[float] = None,
        y_max: Optional[float] = None,
        group_width: float = 0.78,
        bar_gap: float = 0.0,
        gmean_index: Optional[int] = None,
        gmean_gap: float = 0.45,
        gmean_divider: bool = True,
        gmean_bold: bool = True,
        baseline: Optional[float] = None,
        baseline_ls: str = "solid",
        baseline_color: str = "black",
        clip_cap: bool = True,
        clip_fmt: str = "{:.1f}",
        value_labels: bool = False,
        value_fmt: str = "{:.2f}",
        value_fs: float = 8.5,
        value_rotate: float = 0.0,
        border_lw: float = 0.65,
        x_rotate: float = 0.0,
        palette: Optional[Union[str, Sequence[str]]] = None,
        use_hatches: bool = False,
        baseline_ok: bool = False,
    ) -> "Axes":
        """Draw a Batten-style grouped bar chart with crisp black bar outlines, optional gmean divider, and clipped outlier breaks."""
        self._chart_kinds.add("bar")
        self._bar_baseline_ok = self._bar_baseline_ok or baseline_ok
        n_cat = len(categories)
        norm_series: List[Dict[str, Any]] = []
        pal_list = (
            list(palette) if isinstance(palette, (list, tuple))
            else PLOT_PALETTES.get(palette or self.fig.palette, PLOT_PALETTES["priority"])
        )
        for idx, s in enumerate(series):
            if isinstance(s, tuple):
                lbl, vals = s[0], list(s[1])
                d: Dict[str, Any] = {"label": lbl, "values": vals}
            else:
                d = dict(s)
                d["values"] = list(d["values"])
            d.setdefault("color", pal_list[idx % len(pal_list)])
            d.setdefault("hatch", DEFAULT_HATCHES[idx % len(DEFAULT_HATCHES)] if use_hatches else "")
            d.setdefault("border", "black")
            d.setdefault("errors", None)
            norm_series.append(d)
            if d.get("label"):
                self._legend_items.append({
                    "label": d["label"],
                    "kind": "bar",
                    "fill": resolve_color(d["color"]),
                    "stroke": resolve_color(d["border"]),
                    "hatch": d["hatch"],
                })

        # Compute X centers (with optional extra gap before gmean)
        gi = None
        if gmean_index is not None:
            gi = gmean_index if gmean_index >= 0 else n_cat + gmean_index
        centers: List[float] = []
        for i in range(n_cat):
            extra = gmean_gap if (gi is not None and i >= gi) else 0.0
            centers.append(float(i) + extra)

        x_lo = -0.58
        x_hi = centers[-1] + 0.58 if centers else 0.58
        self._data_x.extend([x_lo, x_hi])
        all_vals = [v for s in norm_series for v in s["values"] if v is not None]
        if y_min is not None:
            self._data_y.append(y_min)
        elif self.yscale == "linear":
            self._data_y.append(0.0)
        if y_max is not None:
            self._data_y.append(y_max)
        elif all_vals:
            self._data_y.append(max(all_vals))
        if all_vals and self.yscale == "log":
            self._data_y.append(min(v for v in all_vals if v > 0))

        if y_min is not None or y_max is not None:
            lo = y_min if y_min is not None else (0.0 if self.yscale == "linear" else min(v for v in all_vals if v > 0))
            hi = y_max if y_max is not None else (max(all_vals) * 1.12 if all_vals else 1.0)
            self._ylim = (lo, hi)

        self._xlim = (x_lo, x_hi)
        self._xticks = centers
        self._xticklabels = [str(c) for c in categories]
        self._x_rotate = float(x_rotate)
        if gi is not None and gmean_bold:
            self._x_bold_indices.add(gi)

        self._ops.append(("grouped_bars", {
            "centers": centers,
            "series": norm_series,
            "group_width": group_width,
            "bar_gap": bar_gap,
            "gmean_index": gi,
            "gmean_gap": gmean_gap,
            "gmean_divider": gmean_divider,
            "baseline": baseline,
            "baseline_ls": baseline_ls,
            "baseline_color": baseline_color,
            "clip_cap": clip_cap,
            "clip_fmt": clip_fmt,
            "value_labels": value_labels,
            "value_fmt": value_fmt,
            "value_fs": value_fs,
            "value_rotate": value_rotate,
            "border_lw": border_lw,
        }))
        return self

    def stacked_bars(
        self,
        categories: Sequence[str],
        segments: Sequence[Union[Dict[str, Any], Tuple[str, Sequence[float]]]],
        *,
        y_min: float = 0.0,
        y_max: Optional[float] = None,
        bar_width: float = 0.62,
        normalize: bool = False,
        normalize_scale: float = 100.0,
        gmean_index: Optional[int] = None,
        gmean_gap: float = 0.42,
        gmean_divider: bool = True,
        gmean_bold: bool = True,
        segment_labels: bool = False,
        segment_fmt: str = "{:.0f}%",
        min_label_h: float = 12.0,
        label_fs: float = 8.2,
        total_labels: bool = False,
        total_fmt: str = "{:.2f}",
        border_lw: float = 0.6,
        x_rotate: float = 0.0,
        palette: Optional[Union[str, Sequence[str]]] = "breakdown",
        use_hatches: bool = True,
    ) -> "Axes":
        """Draw a stacked breakdown bar chart (execution time, stalls, energy, area) with grayscale-safe hatches."""
        self._chart_kinds.add("bar")
        n_cat = len(categories)
        pal_list = (
            list(palette) if isinstance(palette, (list, tuple))
            else PLOT_PALETTES.get(palette or "breakdown", PLOT_PALETTES["breakdown"])
        )
        norm_segs: List[Dict[str, Any]] = []
        for idx, s in enumerate(segments):
            if isinstance(s, tuple):
                d: Dict[str, Any] = {"label": s[0], "values": list(s[1])}
            else:
                d = dict(s)
                d["values"] = list(d["values"])
            d.setdefault("color", pal_list[idx % len(pal_list)])
            d.setdefault("hatch", DEFAULT_HATCHES[idx % len(DEFAULT_HATCHES)] if use_hatches else "")
            d.setdefault("border", "black")
            norm_segs.append(d)

        totals = [sum(seg["values"][i] for seg in norm_segs) for i in range(n_cat)]
        if normalize:
            for seg in norm_segs:
                seg["values"] = [
                    (seg["values"][i] / totals[i] * normalize_scale) if totals[i] > 0 else 0.0
                    for i in range(n_cat)
                ]
            totals = [normalize_scale if t > 0 else 0.0 for t in totals]

        for d in norm_segs:
            if d.get("label"):
                self._legend_items.append({
                    "label": d["label"],
                    "kind": "bar",
                    "fill": resolve_color(d["color"]),
                    "stroke": resolve_color(d["border"]),
                    "hatch": d["hatch"],
                })

        gi = None
        if gmean_index is not None:
            gi = gmean_index if gmean_index >= 0 else n_cat + gmean_index
        centers: List[float] = []
        for i in range(n_cat):
            extra = gmean_gap if (gi is not None and i >= gi) else 0.0
            centers.append(float(i) + extra)

        x_lo = -0.56
        x_hi = centers[-1] + 0.56 if centers else 0.56
        self._xlim = (x_lo, x_hi)
        ymax_eff = y_max if y_max is not None else (normalize_scale if normalize else (max(totals) * 1.1 if totals else 1.0))
        self._ylim = (y_min, ymax_eff)
        self._xticks = centers
        self._xticklabels = [str(c) for c in categories]
        self._x_rotate = float(x_rotate)
        if gi is not None and gmean_bold:
            self._x_bold_indices.add(gi)

        self._ops.append(("stacked_bars", {
            "centers": centers,
            "segments": norm_segs,
            "totals": totals,
            "bar_width": bar_width,
            "gmean_index": gi,
            "gmean_gap": gmean_gap,
            "gmean_divider": gmean_divider,
            "segment_labels": segment_labels,
            "segment_fmt": segment_fmt,
            "min_label_h": min_label_h,
            "label_fs": label_fs,
            "total_labels": total_labels,
            "total_fmt": total_fmt,
            "border_lw": border_lw,
        }))
        return self

    def line(
        self,
        x: Sequence[float],
        y: Sequence[float],
        *,
        label: str = "",
        color: Optional[str] = None,
        lw: float = 1.35,
        ls: str = "solid",
        marker: Optional[str] = "auto",
        marker_size: float = 3.0,
        marker_fill: Optional[str] = None,
        marker_edge: str = "black",
        marker_edge_lw: float = 0.6,
        error_y: Optional[Sequence[float]] = None,
        band: Optional[Tuple[Sequence[float], Sequence[float]]] = None,
        band_fill: Optional[str] = None,
        band_opacity: float = 0.22,
        clip: bool = True,
    ) -> "Axes":
        """Draw a crisp multi-series scaling/sweep curve with distinct grayscale-safe markers."""
        self._chart_kinds.add("line")
        idx = self._line_idx
        self._line_idx += 1
        line_pal = PLOT_PALETTES["lines"]
        col = resolve_color(color or line_pal[idx % len(line_pal)])
        mk = DEFAULT_MARKERS[idx % len(DEFAULT_MARKERS)] if marker == "auto" else marker
        mfill = resolve_color(marker_fill) if marker_fill else col
        medge = resolve_color(marker_edge)

        xs = [float(v) for v in x]
        ys = [float(v) for v in y]
        self._data_x.extend(xs)
        self._data_y.extend(ys)
        if band is not None:
            self._data_y.extend(float(v) for v in band[0])
            self._data_y.extend(float(v) for v in band[1])
        if error_y is not None:
            for vy, ey in zip(ys, error_y):
                self._data_y.extend([vy - ey, vy + ey])

        if label:
            self._legend_items.append({
                "label": label,
                "kind": "line",
                "stroke": col,
                "fill": mfill,
                "marker": mk,
                "marker_edge": medge,
                "ls": ls,
                "lw": lw,
            })

        self._ops.append(("line", {
            "x": xs, "y": ys, "color": col, "lw": lw, "ls": ls,
            "marker": mk, "marker_size": marker_size, "marker_fill": mfill,
            "marker_edge": medge, "marker_edge_lw": marker_edge_lw,
            "error_y": list(error_y) if error_y is not None else None,
            "band": ([float(v) for v in band[0]], [float(v) for v in band[1]]) if band else None,
            "band_fill": resolve_color(band_fill) if band_fill else col,
            "band_opacity": band_opacity,
            "clip": clip,
        }))
        return self

    def scatter(
        self,
        x: Sequence[float],
        y: Sequence[float],
        *,
        label: str = "",
        color: Optional[str] = None,
        marker: Optional[str] = "auto",
        size: float = 3.4,
        edge: str = "black",
        edge_lw: float = 0.65,
        point_labels: Optional[Sequence[str]] = None,
        label_offsets: Optional[Sequence[Tuple[float, float]]] = None,
        label_fs: float = 8.5,
        pareto: Optional[str] = None,
        pareto_color: Optional[str] = None,
        pareto_ls: str = "dotted",
        pareto_lw: float = 1.0,
        connect: bool = False,
        connect_ls: str = "solid",
        connect_lw: float = 1.0,
    ) -> "Axes":
        """Draw a scatter / design-space trade-off series with optional direct labels and automatic Pareto frontier."""
        self._chart_kinds.add("scatter")
        idx = self._scatter_idx
        self._scatter_idx += 1
        pal = PLOT_PALETTES["lines"]
        col = resolve_color(color or pal[idx % len(pal)])
        mk = DEFAULT_MARKERS[idx % len(DEFAULT_MARKERS)] if marker == "auto" else (marker or "circle")
        ecol = resolve_color(edge)

        xs = [float(v) for v in x]
        ys = [float(v) for v in y]
        self._data_x.extend(xs)
        self._data_y.extend(ys)

        if label:
            self._legend_items.append({
                "label": label,
                "kind": "line" if connect else "marker",
                "stroke": col,
                "fill": col,
                "marker": mk,
                "marker_edge": ecol,
                "ls": connect_ls if connect else "none",
                "lw": connect_lw,
            })

        self._ops.append(("scatter", {
            "x": xs, "y": ys, "color": col, "marker": mk, "size": size,
            "edge": ecol, "edge_lw": edge_lw,
            "point_labels": list(point_labels) if point_labels else None,
            "label_offsets": list(label_offsets) if label_offsets else None,
            "label_fs": label_fs,
            "pareto": pareto,
            "pareto_color": resolve_color(pareto_color) if pareto_color else col,
            "pareto_ls": pareto_ls,
            "pareto_lw": pareto_lw,
            "connect": connect,
            "connect_ls": connect_ls,
            "connect_lw": connect_lw,
        }))
        return self

    def pareto_hull(
        self,
        xs: Sequence[float],
        ys: Sequence[float],
        *,
        mode: str = "max_max",
        label: str = "",
        color: str = "gray_dark",
        ls: str = "dashed",
        lw: float = 1.0,
    ) -> "Axes":
        """Draw a combined Pareto frontier across multiple scatter series."""
        pts = compute_pareto_frontier([float(v) for v in xs], [float(v) for v in ys], mode=mode)
        col = resolve_color(color)
        if label:
            self._legend_items.append({
                "label": label, "kind": "line", "stroke": col, "fill": "none",
                "marker": None, "ls": ls, "lw": lw,
            })
        self._ops.append(("pareto_hull", {"pts": pts, "color": col, "ls": ls, "lw": lw}))
        return self

    def iso_lines(
        self,
        levels: Sequence[float],
        *,
        mode: str = "power",
        label_fmt: Optional[str] = None,
        color: str = "gray_mid",
        ls: str = "dashed",
        lw: float = 0.7,
        fs: float = 8.2,
        text_color: str = "gray_dark",
    ) -> "Axes":
        """Draw iso-power (y = x / P), iso-ratio (y = k * x), or iso-product (x * y = k) contours."""
        self._ops.append(("iso_lines", {
            "levels": [float(lv) for lv in levels],
            "mode": mode,
            "label_fmt": label_fmt,
            "color": resolve_color(color),
            "ls": ls,
            "lw": lw,
            "fs": fs,
            "text_color": resolve_color(text_color),
        }))
        return self

    def roofline(
        self,
        peak_compute: float,
        peak_bw: float,
        *,
        label_compute: Optional[str] = None,
        label_bw: Optional[str] = None,
        color: str = "gray_dark",
        lw: float = 1.25,
        ls: str = "dashed",
        fs: float = 8.0,
        ridge_dot: bool = True,
    ) -> "Axes":
        """Draw a computer architecture Roofline model ceiling: y = min(peak_compute, peak_bw * x)."""
        self._ops.append(("roofline", {
            "peak_compute": float(peak_compute),
            "peak_bw": float(peak_bw),
            "label_compute": label_compute,
            "label_bw": label_bw,
            "color": resolve_color(color),
            "lw": lw,
            "ls": ls,
            "fs": fs,
            "ridge_dot": ridge_dot,
        }))
        return self

    def shade_x(
        self,
        x0: float,
        x1: float,
        *,
        label: str = "",
        fill: str = "green_a",
        opacity: float = 0.55,
        border: Optional[str] = None,
        label_y_frac: float = 0.90,
        fs: float = 8.0,
        text_color: str = "black",
    ) -> "Axes":
        self._ops.append(("shade_x", {
            "x0": float(x0), "x1": float(x1), "label": label,
            "fill": resolve_color(fill), "opacity": opacity,
            "border": resolve_color(border) if border else None,
            "label_y_frac": label_y_frac, "fs": fs, "text_color": resolve_color(text_color),
        }))
        return self

    def shade_y(
        self,
        y0: float,
        y1: float,
        *,
        label: str = "",
        fill: str = "green_a",
        opacity: float = 0.55,
        border: Optional[str] = None,
        label_x_frac: float = 0.96,
        fs: float = 8.0,
        text_color: str = "black",
    ) -> "Axes":
        self._ops.append(("shade_y", {
            "y0": float(y0), "y1": float(y1), "label": label,
            "fill": resolve_color(fill), "opacity": opacity,
            "border": resolve_color(border) if border else None,
            "label_x_frac": label_x_frac, "fs": fs, "text_color": resolve_color(text_color),
        }))
        return self

    def hline(
        self,
        y: float,
        *,
        label: str = "",
        color: str = "black",
        lw: float = 0.85,
        ls: str = "dashed",
        label_x_frac: float = 0.98,
        label_dy: float = -3.5,
        fs: float = 7.8,
        anchor: str = "end",
    ) -> "Axes":
        self._ops.append(("hline", {
            "y": float(y), "label": label, "color": resolve_color(color),
            "lw": lw, "ls": ls, "label_x_frac": label_x_frac,
            "label_dy": label_dy, "fs": fs, "anchor": anchor,
        }))
        return self

    def vline(
        self,
        x: float,
        *,
        label: str = "",
        color: str = "gray_divider",
        lw: float = 0.8,
        ls: str = "dashed",
        label_y_frac: float = 0.94,
        label_dx: float = 3.5,
        fs: float = 7.8,
        anchor: str = "start",
    ) -> "Axes":
        self._ops.append(("vline", {
            "x": float(x), "label": label, "color": resolve_color(color),
            "lw": lw, "ls": ls, "label_y_frac": label_y_frac,
            "label_dx": label_dx, "fs": fs, "anchor": anchor,
        }))
        return self

    def span_arrow(
        self,
        p0: Tuple[float, float],
        p1: Tuple[float, float],
        label: str = "",
        *,
        color: str = "black",
        lw: float = 0.85,
        fs: float = 8.8,
        bold: bool = False,
        label_dx: float = 4.0,
        label_dy: float = 0.0,
        anchor: str = "start",
        mask: bool = True,
    ) -> "Axes":
        """Draw a crisp double-headed delta/speedup arrow bridging two data points (p0 <-> p1)."""
        self._ops.append(("span_arrow", {
            "p0": (float(p0[0]), float(p0[1])),
            "p1": (float(p1[0]), float(p1[1])),
            "label": label,
            "color": resolve_color(color),
            "lw": lw, "fs": fs, "bold": bold,
            "label_dx": label_dx, "label_dy": label_dy,
            "anchor": anchor, "mask": mask,
        }))
        return self

    def annotate(
        self,
        text: str,
        xy: Tuple[float, float],
        xytext: Optional[Tuple[float, float]] = None,
        *,
        arrow: bool = True,
        color: str = "black",
        arrow_color: Optional[str] = None,
        fs: float = 8.8,
        bold: bool = False,
        anchor: Optional[str] = None,
        mask: bool = True,
        mask_color: str = "white",
        curve: float = 0.0,
        lw: float = 0.8,
    ) -> "Axes":
        """Place a direct on-plot insight annotation in data coordinates."""
        self._ops.append(("annotate", {
            "text": text,
            "xy": (float(xy[0]), float(xy[1])),
            "xytext": (float(xytext[0]), float(xytext[1])) if xytext else (float(xy[0]), float(xy[1])),
            "arrow": arrow and xytext is not None,
            "color": resolve_color(color),
            "arrow_color": resolve_color(arrow_color or color),
            "fs": fs, "bold": bold, "anchor": anchor,
            "mask": mask, "mask_color": resolve_color(mask_color),
            "curve": curve, "lw": lw,
        }))
        return self

    def heatmap(
        self,
        matrix: Sequence[Sequence[float]],
        x_labels: Sequence[str],
        y_labels: Sequence[str],
        *,
        cmap: str = "green",
        vmin: Optional[float] = None,
        vmax: Optional[float] = None,
        annotate: bool = True,
        fmt_spec: str = "{:.1f}",
        cell_fs: float = 7.5,
        border_lw: float = 0.5,
        x_rotate: float = 0.0,
    ) -> "Axes":
        """Draw an annotated design-space heatmap with authentic cbatten.gpl ramps."""
        self._chart_kinds.add("heatmap")
        self.boxed = False
        self.grid = "none"
        nrows = len(matrix)
        ncols = len(matrix[0]) if nrows else 0
        flat = [float(v) for row in matrix for v in row]
        lo = float(vmin) if vmin is not None else (min(flat) if flat else 0.0)
        hi = float(vmax) if vmax is not None else (max(flat) if flat else 1.0)
        self._xlim = (0.0, float(ncols))
        self._ylim = (0.0, float(nrows))
        self._xticks = [c + 0.5 for c in range(ncols)]
        self._xticklabels = [str(lb) for lb in x_labels]
        self._yticks = [nrows - 0.5 - r for r in range(nrows)]
        self._yticklabels = [str(lb) for lb in y_labels]
        self._x_rotate = float(x_rotate)
        self._ops.append(("heatmap", {
            "matrix": [[float(v) for v in row] for row in matrix],
            "cmap": cmap, "vmin": lo, "vmax": hi, "annotate": annotate,
            "fmt_spec": fmt_spec, "cell_fs": cell_fs, "border_lw": border_lw,
        }))
        return self

    # -- Internal limit resolution & rendering --
    def _resolve_limits(self) -> None:
        if self._xlim is None:
            if self._data_x:
                lo, hi = min(self._data_x), max(self._data_x)
                if self.xscale == "log":
                    lo = max(lo, 1e-12)
                    self._xlim = (lo * 0.75, hi * 1.35)
                else:
                    pad = max(1e-6, (hi - lo) * 0.06)
                    self._xlim = (lo - pad, hi + pad)
            else:
                self._xlim = (0.0, 1.0)
        if self._ylim is None:
            if self._data_y:
                lo, hi = min(self._data_y), max(self._data_y)
                if self.yscale == "log":
                    pos = [v for v in self._data_y if v > 0]
                    lo = min(pos) if pos else 1.0
                    self._ylim = (10 ** math.floor(math.log10(lo)), 10 ** math.ceil(math.log10(max(hi, lo * 10))))
                else:
                    if "bar" in self._chart_kinds and lo >= 0:
                        lo = 0.0
                    pad = max(1e-6, (hi - lo) * 0.08)
                    self._ylim = (lo if ("bar" in self._chart_kinds and lo == 0.0) else lo - pad, hi + pad)
            else:
                self._ylim = (0.0, 1.0)

    def _finalize(self) -> None:
        if self._finalized:
            return
        self._finalized = True
        self._resolve_limits()
        fig = self.fig
        clip_id = fig._ensure_clip(self.x, self.y, self.w, self.h)

        # Resolve ticks
        if self._xticks is None:
            if self.xscale == "log":
                x_maj, x_min = nice_log_ticks(*self._xlim)  # type: ignore
            else:
                x_maj = nice_linear_ticks(*self._xlim, target_n=6)  # type: ignore
                x_min = []
        else:
            x_maj = self._xticks
            x_min = []

        if self._yticks is None:
            if self.yscale == "log":
                y_maj, y_min = nice_log_ticks(*self._ylim)  # type: ignore
            else:
                y_maj = nice_linear_ticks(*self._ylim, target_n=5)  # type: ignore
                y_min = []
        else:
            y_maj = self._yticks
            y_min = []

        # 1. Background regions (shade_x / shade_y — vertical/horizontal open bands, NEVER painting over axes spines!)
        for kind, kw in self._ops:
            if kind == "shade_x":
                px0 = max(self.x, min(self.x + self.w, self.tx(kw["x0"])))
                px1 = max(self.x, min(self.x + self.w, self.tx(kw["x1"])))
                rx, rw = min(px0, px1), abs(px1 - px0)
                fig.layers["bg"].append(
                    f'<rect x="{fmt(rx)}" y="{fmt(self.y)}" width="{fmt(rw)}" height="{fmt(self.h)}" '
                    f'fill="{kw["fill"]}" fill-opacity="{fmt(kw["opacity"])}" stroke="none"/>'
                )
                if kw["border"]:
                    # Vertical boundary dashed rules only (leaves X-axis spine pure black and open L-axis top clean!)
                    fig.layers["bg"].append(
                        f'<line x1="{fmt(rx)}" y1="{fmt(self.y)}" x2="{fmt(rx)}" y2="{fmt(self.y + self.h)}" '
                        f'stroke="{kw["border"]}" stroke-width="0.65" stroke-dasharray="3,2"/>'
                    )
                    fig.layers["bg"].append(
                        f'<line x1="{fmt(rx + rw)}" y1="{fmt(self.y)}" x2="{fmt(rx + rw)}" y2="{fmt(self.y + self.h)}" '
                        f'stroke="{kw["border"]}" stroke-width="0.65" stroke-dasharray="3,2"/>'
                    )
                if kw["label"]:
                    ly = self.y + self.h * (1.0 - kw["label_y_frac"])
                    fig.math_text(rx + rw / 2.0, ly, kw["label"], fs=kw["fs"], color=kw["text_color"],
                                  anchor="middle", valign="middle", layer="annotations", data_kind="annotation")
            elif kind == "shade_y":
                py0 = max(self.y, min(self.y + self.h, self.ty(kw["y0"])))
                py1 = max(self.y, min(self.y + self.h, self.ty(kw["y1"])))
                ry, rh = min(py0, py1), abs(py1 - py0)
                fig.layers["bg"].append(
                    f'<rect x="{fmt(self.x)}" y="{fmt(ry)}" width="{fmt(self.w)}" height="{fmt(rh)}" '
                    f'fill="{kw["fill"]}" fill-opacity="{fmt(kw["opacity"])}" stroke="none"/>'
                )
                if kw["border"]:
                    fig.layers["bg"].append(
                        f'<line x1="{fmt(self.x)}" y1="{fmt(ry)}" x2="{fmt(self.x + self.w)}" y2="{fmt(ry)}" '
                        f'stroke="{kw["border"]}" stroke-width="0.65" stroke-dasharray="3,2"/>'
                    )
                    fig.layers["bg"].append(
                        f'<line x1="{fmt(self.x)}" y1="{fmt(ry + rh)}" x2="{fmt(self.x + self.w)}" y2="{fmt(ry + rh)}" '
                        f'stroke="{kw["border"]}" stroke-width="0.65" stroke-dasharray="3,2"/>'
                    )
                if kw["label"]:
                    lx = self.x + self.w * kw["label_x_frac"]
                    fig.math_text(lx, ry + rh / 2.0, kw["label"], fs=kw["fs"], color=kw["text_color"],
                                  anchor="end", valign="middle", layer="annotations", data_kind="annotation")

        # 2. Gridlines (strictly behind data!)
        grid_elems: List[str] = []
        if self.grid in ("y", "xy", "both"):
            for vy in y_maj:
                py = self.ty(vy)
                if self.y + 0.5 < py < self.y + self.h - 0.5:
                    grid_elems.append(
                        f'<line x1="{fmt(self.x)}" y1="{fmt(py)}" x2="{fmt(self.x + self.w)}" y2="{fmt(py)}" '
                        f'stroke="{PALETTE["gray_grid"]}" stroke-width="0.55" stroke-dasharray="2.5,2.5"/>'
                    )
        if self.grid in ("x", "xy", "both"):
            for vx in x_maj:
                px = self.tx(vx)
                if self.x + 0.5 < px < self.x + self.w - 0.5:
                    grid_elems.append(
                        f'<line x1="{fmt(px)}" y1="{fmt(self.y)}" x2="{fmt(px)}" y2="{fmt(self.y + self.h)}" '
                        f'stroke="{PALETTE["gray_grid"]}" stroke-width="0.55" stroke-dasharray="2.5,2.5"/>'
                    )
        if grid_elems:
            fig.layers["grid"].append(f'<g data-kind="grid" id="{self.panel_id}_grid">\n    ' + "\n    ".join(grid_elems) + "\n  </g>")

        # 3. Iso-lines, Roofline, Reference hline/vline (on grid layer)
        for kind, kw in self._ops:
            if kind == "iso_lines":
                self._draw_iso_lines(kw, clip_id)
            elif kind == "roofline":
                self._draw_roofline(kw, clip_id)
            elif kind == "hline":
                py = self.ty(kw["y"])
                if self.y <= py <= self.y + self.h:
                    da = DASH_ARRAYS.get(kw["ls"], kw["ls"])
                    da_attr = f' stroke-dasharray="{da}"' if da else ""
                    fig.layers["grid"].append(
                        f'<line x1="{fmt(self.x)}" y1="{fmt(py)}" x2="{fmt(self.x + self.w)}" y2="{fmt(py)}" '
                        f'stroke="{kw["color"]}" stroke-width="{fmt(kw["lw"])}"{da_attr} data-kind="refline"/>'
                    )
                    if kw["label"]:
                        lx = self.x + self.w * kw["label_x_frac"]
                        fig.math_text(lx, py + kw["label_dy"], kw["label"], fs=kw["fs"],
                                      color=kw["color"], anchor=kw["anchor"], valign="bottom",
                                      mask=True, layer="annotations", data_kind="annotation")
            elif kind == "vline":
                px = self.tx(kw["x"])
                if self.x <= px <= self.x + self.w:
                    da = DASH_ARRAYS.get(kw["ls"], kw["ls"])
                    da_attr = f' stroke-dasharray="{da}"' if da else ""
                    fig.layers["grid"].append(
                        f'<line x1="{fmt(px)}" y1="{fmt(self.y)}" x2="{fmt(px)}" y2="{fmt(self.y + self.h)}" '
                        f'stroke="{kw["color"]}" stroke-width="{fmt(kw["lw"])}"{da_attr} data-kind="refline"/>'
                    )
                    if kw["label"]:
                        ly = self.y + self.h * (1.0 - kw["label_y_frac"])
                        fig.math_text(px + kw["label_dx"], ly, kw["label"], fs=kw["fs"],
                                      color=kw["color"], anchor=kw["anchor"], valign="middle",
                                      mask=True, layer="annotations", data_kind="annotation")

        # 4. Data Primitives
        for kind, kw in self._ops:
            if kind == "grouped_bars":
                self._draw_grouped_bars(kw)
            elif kind == "stacked_bars":
                self._draw_stacked_bars(kw)
            elif kind == "line":
                self._draw_line(kw, clip_id)
            elif kind == "scatter":
                self._draw_scatter(kw, clip_id)
            elif kind == "pareto_hull":
                self._draw_pareto_hull(kw, clip_id)
            elif kind == "heatmap":
                self._draw_heatmap(kw)

        # 5. Axes Spines, Ticks, Tick Labels, Axis Labels, Panel Title
        self._draw_axes_frame(x_maj, x_min, y_maj, y_min)

        # 6. Annotations (always crisp on top)
        for kind, kw in self._ops:
            if kind == "annotate":
                self._draw_annotation(kw)
            elif kind == "span_arrow":
                self._draw_span_arrow(kw)

    def _draw_grouped_bars(self, kw: Dict[str, Any]) -> None:
        fig = self.fig
        centers: List[float] = kw["centers"]
        series: List[Dict[str, Any]] = kw["series"]
        n_ser = max(1, len(series))
        gw = kw["group_width"]
        gap = kw["bar_gap"]
        y0_lim, y1_lim = self._ylim  # type: ignore
        base_y = self.ty(y0_lim)

        # Compute pixel bar width based on spacing between normal adjacent categories
        dx_unit = self.tx(1.0) - self.tx(0.0) if len(centers) > 1 else self.w * 0.7
        group_px = dx_unit * gw
        bar_w = max(2.0, (group_px - gap * (n_ser - 1)) / n_ser)

        # Optional vertical gmean separator
        gi = kw["gmean_index"]
        if gi is not None and kw["gmean_divider"] and 0 < gi < len(centers):
            sep_x = (self.tx(centers[gi - 1]) + self.tx(centers[gi])) / 2.0
            fig.layers["grid"].append(
                f'<line x1="{fmt(sep_x)}" y1="{fmt(self.y)}" x2="{fmt(sep_x)}" y2="{fmt(self.y + self.h)}" '
                f'stroke="{PALETTE["gray_divider"]}" stroke-width="0.75" stroke-dasharray="3,2.5" data-kind="gmean-sep"/>'
            )

        elems: List[str] = []
        for ci, cx_data in enumerate(centers):
            cx_px = self.tx(cx_data)
            start_x = cx_px - group_px / 2.0
            for si, ser in enumerate(series):
                val = ser["values"][ci]
                if val is None:
                    continue
                bx = start_x + si * (bar_w + gap)
                clipped = kw["clip_cap"] and (val > y1_lim)
                draw_val = y1_lim if clipped else max(y0_lim, val)
                by_top = self.ty(draw_val)
                bh = max(0.0, base_y - by_top)

                fill_hex = resolve_color(ser["color"])
                hatch = ser.get("hatch", "")
                fill_attr = fig._ensure_hatch(fill_hex, hatch) if hatch else fill_hex
                border_hex = resolve_color(ser.get("border", "black"))

                elems.append(
                    f'<rect x="{fmt(bx)}" y="{fmt(by_top)}" width="{fmt(bar_w)}" height="{fmt(bh)}" '
                    f'fill="{fill_attr}" stroke="{border_hex}" stroke-width="{fmt(kw["border_lw"])}" '
                    f'data-kind="bar-rect" data-base-fill="{fill_hex}" data-hatch="{xml_esc(hatch)}"/>'
                )
                fig._track(bx, by_top, bx + bar_w, base_y)

                # Clipped tall-bar (~) break ribbon + exact top numeric cap callout
                if clipped and bh >= 10.0:
                    wy = by_top + 6.5
                    amp = 1.6
                    xL, xM, xR = bx - 0.8, bx + bar_w / 2.0, bx + bar_w + 0.8
                    d_top = f"M {fmt(xL)},{fmt(wy)} Q {fmt((xL+xM)/2)},{fmt(wy - amp)} {fmt(xM)},{fmt(wy)} T {fmt(xR)},{fmt(wy)}"
                    d_bot = f"M {fmt(xL)},{fmt(wy + 3.0)} Q {fmt((xL+xM)/2)},{fmt(wy + 3.0 - amp)} {fmt(xM)},{fmt(wy + 3.0)} T {fmt(xR)},{fmt(wy + 3.0)}"
                    # White knockout ribbon between the two waves
                    d_rib = (
                        f"M {fmt(xL)},{fmt(wy)} Q {fmt((xL+xM)/2)},{fmt(wy - amp)} {fmt(xM)},{fmt(wy)} T {fmt(xR)},{fmt(wy)} "
                        f"L {fmt(xR)},{fmt(wy + 3.0)} Q {fmt((xM+xR)/2)},{fmt(wy + 3.0 + amp)} {fmt(xM)},{fmt(wy + 3.0)} T {fmt(xL)},{fmt(wy + 3.0)} Z"
                    )
                    elems.append(f'<path d="{d_rib}" fill="#ffffff" stroke="none"/>')
                    elems.append(f'<path d="{d_top}" fill="none" stroke="#000000" stroke-width="0.65"/>')
                    elems.append(f'<path d="{d_bot}" fill="none" stroke="#000000" stroke-width="0.65"/>')
                    cap_txt = kw["clip_fmt"].format(val)
                    fig.math_text(bx + bar_w / 2.0, by_top - 2.5, cap_txt, fs=kw["value_fs"],
                                  color="black", anchor="middle", valign="bottom",
                                  mask=True, mask_pad=(1.0, 0.5), layer="annotations", data_kind="data-label")
                elif kw["value_labels"]:
                    vtxt = kw["value_fmt"].format(val)
                    if kw["value_rotate"]:
                        fig.text(bx + bar_w / 2.0, by_top - 3.0, vtxt, fs=kw["value_fs"],
                                 anchor="start", valign="middle", rotate=kw["value_rotate"],
                                 layer="annotations", data_kind="data-label")
                    else:
                        fig.math_text(bx + bar_w / 2.0, by_top - 2.0, vtxt, fs=kw["value_fs"],
                                      anchor="middle", valign="bottom", layer="annotations", data_kind="data-label")

                # Error bars
                errs = ser.get("errors")
                if errs is not None and ci < len(errs) and errs[ci] is not None and not clipped:
                    ev = float(errs[ci])
                    ex = bx + bar_w / 2.0
                    ey_hi = self.ty(min(y1_lim, val + ev))
                    ey_lo = self.ty(max(y0_lim, val - ev))
                    cap = min(2.5, bar_w * 0.35)
                    elems.append(
                        f'<path d="M {fmt(ex)},{fmt(ey_hi)} L {fmt(ex)},{fmt(ey_lo)} '
                        f'M {fmt(ex - cap)},{fmt(ey_hi)} L {fmt(ex + cap)},{fmt(ey_hi)} '
                        f'M {fmt(ex - cap)},{fmt(ey_lo)} L {fmt(ex + cap)},{fmt(ey_lo)}" '
                        f'fill="none" stroke="#000000" stroke-width="0.65"/>'
                    )

        fig.layers["data"].append(
            f'<g data-kind="bars" data-y-baseline="{fmt(y0_lim)}" data-y-scale="{self.yscale}" '
            f'data-baseline-ok="{"1" if self._bar_baseline_ok else "0"}" id="{self.panel_id}_bars">\n    '
            + "\n    ".join(elems) + "\n  </g>"
        )

        # Optional reference baseline (e.g., y=1.0 speedup rule) drawn strictly BEHIND bars
        # in layer-grid so taller bars never get sliced by a false stacked-bar seam!
        if kw["baseline"] is not None:
            py = self.ty(kw["baseline"])
            if self.y <= py <= self.y + self.h:
                da = DASH_ARRAYS.get(kw["baseline_ls"], kw["baseline_ls"])
                da_attr = f' stroke-dasharray="{da}"' if da else ""
                fig.layers["grid"].append(
                    f'<line x1="{fmt(self.x)}" y1="{fmt(py)}" x2="{fmt(self.x + self.w)}" y2="{fmt(py)}" '
                    f'stroke="{resolve_color(kw["baseline_color"])}" stroke-width="0.8"{da_attr} data-kind="baseline"/>'
                )

    def _draw_stacked_bars(self, kw: Dict[str, Any]) -> None:
        fig = self.fig
        centers: List[float] = kw["centers"]
        segments: List[Dict[str, Any]] = kw["segments"]
        totals: List[float] = kw["totals"]
        y0_lim, _ = self._ylim  # type: ignore

        dx_unit = self.tx(1.0) - self.tx(0.0) if len(centers) > 1 else self.w * 0.7
        bar_w = max(4.0, dx_unit * kw["bar_width"])

        gi = kw["gmean_index"]
        if gi is not None and kw["gmean_divider"] and 0 < gi < len(centers):
            sep_x = (self.tx(centers[gi - 1]) + self.tx(centers[gi])) / 2.0
            fig.layers["grid"].append(
                f'<line x1="{fmt(sep_x)}" y1="{fmt(self.y)}" x2="{fmt(sep_x)}" y2="{fmt(self.y + self.h)}" '
                f'stroke="{PALETTE["gray_divider"]}" stroke-width="0.75" stroke-dasharray="3,2.5" data-kind="gmean-sep"/>'
            )

        elems: List[str] = []
        for ci, cx_data in enumerate(centers):
            bx = self.tx(cx_data) - bar_w / 2.0
            acc = y0_lim
            for seg in segments:
                val = float(seg["values"][ci])
                if val <= 0:
                    continue
                y_bot = self.ty(acc)
                y_top = self.ty(acc + val)
                sh = max(0.0, y_bot - y_top)
                fill_hex = resolve_color(seg["color"])
                hatch = seg.get("hatch", "")
                fill_attr = fig._ensure_hatch(fill_hex, hatch) if hatch else fill_hex
                border_hex = resolve_color(seg.get("border", "black"))
                elems.append(
                    f'<rect x="{fmt(bx)}" y="{fmt(y_top)}" width="{fmt(bar_w)}" height="{fmt(sh)}" '
                    f'fill="{fill_attr}" stroke="{border_hex}" stroke-width="{fmt(kw["border_lw"])}" '
                    f'data-kind="bar-rect" data-base-fill="{fill_hex}" data-hatch="{xml_esc(hatch)}"/>'
                )
                fig._track(bx, y_top, bx + bar_w, y_bot)

                if kw["segment_labels"] and sh >= kw["min_label_h"]:
                    ltxt = kw["segment_fmt"].format(val)
                    lcol = "white" if (not hatch and hex_luminance(fill_hex) < 125) else "black"
                    fig.math_text(bx + bar_w / 2.0, (y_top + y_bot) / 2.0, ltxt, fs=kw["label_fs"],
                                  color=lcol, anchor="middle", valign="middle",
                                  mask=bool(hatch), mask_color=fill_hex, mask_pad=(1.4, 0.5),
                                  layer="annotations", data_kind="data-label")
                acc += val

            if kw["total_labels"]:
                y_top_tot = self.ty(acc)
                fig.math_text(bx + bar_w / 2.0, y_top_tot - 2.5, kw["total_fmt"].format(totals[ci]),
                              fs=kw["label_fs"], anchor="middle", valign="bottom",
                              layer="annotations", data_kind="data-label")

        fig.layers["data"].append(
            f'<g data-kind="bars" data-y-baseline="{fmt(y0_lim)}" data-y-scale="{self.yscale}" '
            f'data-baseline-ok="0" id="{self.panel_id}_stacked">\n    '
            + "\n    ".join(elems) + "\n  </g>"
        )

    def _draw_line(self, kw: Dict[str, Any], clip_id: str) -> None:
        fig = self.fig
        xs, ys = kw["x"], kw["y"]
        if not xs:
            return
        pts = [(self.tx(vx), self.ty(vy)) for vx, vy in zip(xs, ys)]
        clip_attr = f' clip-path="url(#{clip_id})"' if kw["clip"] else ""
        elems: List[str] = []

        # Optional shaded confidence / min-max band
        if kw["band"] is not None:
            ylo, yhi = kw["band"]
            upper = [f"{fmt(self.tx(vx))},{fmt(self.ty(vh))}" for vx, vh in zip(xs, yhi)]
            lower = [f"{fmt(self.tx(vx))},{fmt(self.ty(vl))}" for vx, vl in reversed(list(zip(xs, ylo)))]
            elems.append(
                f'<polygon points="{" ".join(upper + lower)}" fill="{kw["band_fill"]}" '
                f'fill-opacity="{fmt(kw["band_opacity"])}" stroke="none"/>'
            )

        # Error bars
        if kw["error_y"] is not None:
            for vx, vy, ey in zip(xs, ys, kw["error_y"]):
                px = self.tx(vx)
                py_hi = self.ty(vy + ey)
                py_lo = self.ty(vy - ey)
                elems.append(
                    f'<path d="M {fmt(px)},{fmt(py_hi)} L {fmt(px)},{fmt(py_lo)} '
                    f'M {fmt(px - 2.2)},{fmt(py_hi)} L {fmt(px + 2.2)},{fmt(py_hi)} '
                    f'M {fmt(px - 2.2)},{fmt(py_lo)} L {fmt(px + 2.2)},{fmt(py_lo)}" '
                    f'fill="none" stroke="{kw["color"]}" stroke-width="0.7"/>'
                )

        # Polyline path
        d = "M " + " L ".join(f"{fmt(px)},{fmt(py)}" for px, py in pts)
        da = DASH_ARRAYS.get(kw["ls"], kw["ls"])
        da_attr = f' stroke-dasharray="{da}"' if da else ""
        elems.append(
            f'<path d="{d}" fill="none" stroke="{kw["color"]}" stroke-width="{fmt(kw["lw"])}" '
            f'stroke-linejoin="round" stroke-linecap="round"{da_attr}/>'
        )
        fig.layers["data"].append(
            f'<g data-kind="line-series" data-marker="{kw["marker"] or ""}"{clip_attr}>\n    '
            + "\n    ".join(elems) + "\n  </g>"
        )

        # Markers (drawn cleanly without clipping half a marker at spine edge!)
        if kw["marker"]:
            m_elems: List[str] = []
            for px, py in pts:
                if self.x - 1 <= px <= self.x + self.w + 1 and self.y - 1 <= py <= self.y + self.h + 1:
                    m_elems.append(marker_svg(
                        kw["marker"], px, py, kw["marker_size"],
                        fill=kw["marker_fill"], stroke=kw["marker_edge"], sw=kw["marker_edge_lw"],
                    ))
            if m_elems:
                fig.layers["data"].append(
                    f'<g data-kind="markers" data-marker="{kw["marker"]}">\n    '
                    + "\n    ".join(m_elems) + "\n  </g>"
                )

    def _draw_scatter(self, kw: Dict[str, Any], clip_id: str) -> None:
        fig = self.fig
        xs, ys = kw["x"], kw["y"]
        pts = [(self.tx(vx), self.ty(vy)) for vx, vy in zip(xs, ys)]
        elems: List[str] = []

        if kw["pareto"]:
            p_pts = compute_pareto_frontier(xs, ys, mode=kw["pareto"])
            if len(p_pts) >= 2:
                pd = "M " + " L ".join(f"{fmt(self.tx(px))},{fmt(self.ty(py))}" for px, py in p_pts)
                da = DASH_ARRAYS.get(kw["pareto_ls"], kw["pareto_ls"])
                da_attr = f' stroke-dasharray="{da}"' if da else ""
                fig.layers["data"].append(
                    f'<path d="{pd}" fill="none" stroke="{kw["pareto_color"]}" '
                    f'stroke-width="{fmt(kw["pareto_lw"])}"{da_attr} clip-path="url(#{clip_id})" data-kind="pareto"/>'
                )

        if kw["connect"] and len(pts) >= 2:
            d = "M " + " L ".join(f"{fmt(px)},{fmt(py)}" for px, py in pts)
            da = DASH_ARRAYS.get(kw["connect_ls"], kw["connect_ls"])
            da_attr = f' stroke-dasharray="{da}"' if da else ""
            elems.append(
                f'<path d="{d}" fill="none" stroke="{kw["color"]}" stroke-width="{fmt(kw["connect_lw"])}"{da_attr}/>'
            )

        for px, py in pts:
            if self.x - 1 <= px <= self.x + self.w + 1 and self.y - 1 <= py <= self.y + self.h + 1:
                elems.append(marker_svg(
                    kw["marker"], px, py, kw["size"],
                    fill=kw["color"], stroke=kw["edge"], sw=kw["edge_lw"],
                ))
        fig.layers["data"].append(
            f'<g data-kind="scatter" data-marker="{kw["marker"]}">\n    '
            + "\n    ".join(elems) + "\n  </g>"
        )

        if kw["point_labels"]:
            offsets = kw["label_offsets"] or [(4.5, -4.0)] * len(pts)
            for idx, ((px, py), plbl) in enumerate(zip(pts, kw["point_labels"])):
                if not plbl:
                    continue
                ox, oy = offsets[idx] if idx < len(offsets) else (4.5, -4.0)
                anch = "start" if ox >= 0 else "end"
                fig.math_text(px + ox, py + oy, plbl, fs=kw["label_fs"], color="black",
                              anchor=anch, valign="middle", mask=True, mask_pad=(1.0, 0.5),
                              layer="annotations", data_kind="data-label")

    def _draw_pareto_hull(self, kw: Dict[str, Any], clip_id: str) -> None:
        pts = kw["pts"]
        if len(pts) < 2:
            return
        d = "M " + " L ".join(f"{fmt(self.tx(px))},{fmt(self.ty(py))}" for px, py in pts)
        da = DASH_ARRAYS.get(kw["ls"], kw["ls"])
        da_attr = f' stroke-dasharray="{da}"' if da else ""
        self.fig.layers["data"].append(
            f'<path d="{d}" fill="none" stroke="{kw["color"]}" stroke-width="{fmt(kw["lw"])}"'
            f'{da_attr} clip-path="url(#{clip_id})" data-kind="pareto"/>'
        )

    def _draw_iso_lines(self, kw: Dict[str, Any], clip_id: str) -> None:
        fig = self.fig
        x0, x1 = self._xlim  # type: ignore
        y0, y1 = self._ylim  # type: ignore
        mode = kw["mode"]
        da = DASH_ARRAYS.get(kw["ls"], kw["ls"])
        da_attr = f' stroke-dasharray="{da}"' if da else ""
        elems: List[str] = []

        for lv in kw["levels"]:
            # Always sample dense points so exact plot-box entry/exit intersections are found cleanly
            n_pts = 80
            pts_px: List[Tuple[float, float]] = []
            for k in range(n_pts):
                t = k / max(1, n_pts - 1)
                if self.xscale == "log":
                    vx = 10 ** (math.log10(max(x0, 1e-12)) * (1 - t) + math.log10(max(x1, 1e-12)) * t)
                else:
                    vx = x0 + (x1 - x0) * t
                if mode == "power":
                    vy = vx / lv if lv != 0 else 0.0
                elif mode == "ratio":
                    vy = vx * lv
                elif mode == "product":
                    vy = lv / vx if vx > 1e-12 else y1 * 10
                else:
                    vy = vx * lv
                if self.yscale == "log" and vy <= 0:
                    continue
                pts_px.append((self.tx(vx), self.ty(vy)))
            if len(pts_px) < 2:
                continue
            d = "M " + " L ".join(f"{fmt(px)},{fmt(py)}" for px, py in pts_px)
            elems.append(
                f'<path d="{d}" fill="none" stroke="{kw["color"]}" stroke-width="{fmt(kw["lw"])}"{da_attr}/>'
            )

            # Place direct label cleanly near the upper-right visible exit of the iso-line
            if kw["label_fmt"]:
                visible = [(px, py) for (px, py) in pts_px if self.x <= px <= self.x + self.w and self.y <= py <= self.y + self.h]
                if visible:
                    lx, ly = visible[-1]
                    ltxt = kw["label_fmt"].format(lv)
                    # If curve exits through the top border (away from right edge), anchor neatly inside top edge
                    if ly <= self.y + 12.0 and lx < self.x + self.w - 18.0:
                        fig.math_text(lx + 4.0, self.y + 4.0, ltxt, fs=kw["fs"], color=kw["text_color"],
                                      anchor="start", valign="top", mask=True, mask_pad=(2.2, 1.4),
                                      layer="annotations", data_kind="iso-label")
                    else:
                        lx = min(lx, self.x + self.w - 3.5)
                        ly = max(self.y + 10.0, min(self.y + self.h - 6.0, ly))
                        fig.math_text(lx - 2.0, ly - 3.5, ltxt, fs=kw["fs"], color=kw["text_color"],
                                      anchor="end", valign="bottom", mask=True, mask_pad=(2.2, 1.4),
                                      layer="annotations", data_kind="iso-label")

        if elems:
            fig.layers["grid"].append(
                f'<g data-kind="iso-lines" clip-path="url(#{clip_id})">\n    '
                + "\n    ".join(elems) + "\n  </g>"
            )

    def _draw_roofline(self, kw: Dict[str, Any], clip_id: str) -> None:
        fig = self.fig
        x0, x1 = self._xlim  # type: ignore
        pc = kw["peak_compute"]
        pb = kw["peak_bw"]
        ridge_x = pc / pb if pb > 0 else x0
        da = DASH_ARRAYS.get(kw["ls"], kw["ls"])
        da_attr = f' stroke-dasharray="{da}"' if da else ""

        p0 = (self.tx(x0), self.ty(min(pc, pb * x0)))
        pr = (self.tx(ridge_x), self.ty(pc))
        p1 = (self.tx(x1), self.ty(pc))
        d = f"M {fmt(p0[0])},{fmt(p0[1])} L {fmt(pr[0])},{fmt(pr[1])} L {fmt(p1[0])},{fmt(p1[1])}"
        fig.layers["grid"].append(
            f'<path d="{d}" fill="none" stroke="{kw["color"]}" stroke-width="{fmt(kw["lw"])}"'
            f'{da_attr} clip-path="url(#{clip_id})" data-kind="roofline"/>'
        )
        if kw["ridge_dot"] and self.x <= pr[0] <= self.x + self.w and self.y <= pr[1] <= self.y + self.h:
            fig.layers["grid"].append(
                f'<circle cx="{fmt(pr[0])}" cy="{fmt(pr[1])}" r="2.2" fill="{kw["color"]}" stroke="none"/>'
            )
        if kw["label_compute"]:
            fig.math_text(self.x + self.w - 4.0, pr[1] - 3.5, kw["label_compute"], fs=kw["fs"],
                          color=kw["color"], anchor="end", valign="bottom", mask=True,
                          layer="annotations", data_kind="annotation")
        if kw["label_bw"]:
            mx = (p0[0] + pr[0]) / 2.0
            my = (p0[1] + pr[1]) / 2.0
            ang = math.degrees(math.atan2(pr[1] - p0[1], pr[0] - p0[0]))
            fig.text(mx, my - 5.0, kw["label_bw"], fs=kw["fs"], color=kw["color"],
                     anchor="middle", valign="bottom", rotate=ang,
                     layer="annotations", data_kind="annotation")

    def _draw_heatmap(self, kw: Dict[str, Any]) -> None:
        fig = self.fig
        mat = kw["matrix"]
        nrows = len(mat)
        ncols = len(mat[0]) if nrows else 0
        if not nrows or not ncols:
            return
        cw = self.w / ncols
        ch = self.h / nrows
        lo, hi = kw["vmin"], kw["vmax"]
        span = max(1e-12, hi - lo)
        elems: List[str] = []
        for r in range(nrows):
            for c in range(ncols):
                v = mat[r][c]
                t = (v - lo) / span
                fill_hex = cbatten_cmap_color(t, kw["cmap"])
                rx = self.x + c * cw
                ry = self.y + r * ch
                elems.append(
                    f'<rect x="{fmt(rx)}" y="{fmt(ry)}" width="{fmt(cw)}" height="{fmt(ch)}" '
                    f'fill="{fill_hex}" stroke="#000000" stroke-width="{fmt(kw["border_lw"])}" data-kind="heatmap-cell"/>'
                )
                if kw["annotate"]:
                    tcol = "white" if hex_luminance(fill_hex) < 120 else "black"
                    fig.math_text(rx + cw / 2.0, ry + ch / 2.0, kw["fmt_spec"].format(v),
                                  fs=kw["cell_fs"], color=tcol, anchor="middle", valign="middle",
                                  layer="annotations", data_kind="data-label")
        fig.layers["data"].append(f'<g data-kind="heatmap" id="{self.panel_id}_hm">\n    ' + "\n    ".join(elems) + "\n  </g>")

    def _draw_annotation(self, kw: Dict[str, Any]) -> None:
        fig = self.fig
        x1, y1 = self.tx(kw["xy"][0]), self.ty(kw["xy"][1])
        x0, y0 = self.tx(kw["xytext"][0]), self.ty(kw["xytext"][1])
        anch = kw["anchor"]
        if anch is None:
            if abs(x0 - x1) < 4:
                anch = "middle"
            else:
                anch = "end" if x0 < x1 else "start"

        if kw["arrow"]:
            arr_id = fig._ensure_arrow(kw["arrow_color"], size="sm")
            # Shorten tip slightly so dart touches target cleanly
            dx, dy = x1 - x0, y1 - y0
            dist = math.hypot(dx, dy)
            if dist > 6.0:
                tx1 = x1 - dx / dist * 3.5
                ty1 = y1 - dy / dist * 3.5
                sx0 = x0 + dx / dist * 3.0
                sy0 = y0 + dy / dist * 3.0
                if abs(kw["curve"]) > 1e-3:
                    mx, my = (sx0 + tx1) / 2.0, (sy0 + ty1) / 2.0
                    nx, ny = -dy / dist, dx / dist
                    cx = mx + nx * dist * kw["curve"]
                    cy = my + ny * dist * kw["curve"]
                    d = f"M {fmt(sx0)},{fmt(sy0)} Q {fmt(cx)},{fmt(cy)} {fmt(tx1)},{fmt(ty1)}"
                else:
                    d = f"M {fmt(sx0)},{fmt(sy0)} L {fmt(tx1)},{fmt(ty1)}"
                fig.layers["annotations"].append(
                    f'<path d="{d}" fill="none" stroke="{kw["arrow_color"]}" '
                    f'stroke-width="{fmt(kw["lw"])}" marker-end="url(#{arr_id})" data-kind="callout-arrow"/>'
                )

        # Offset text cleanly relative to arrow start (tight 3px gap)
        tx_pos, ty_pos = x0, y0
        if kw["arrow"]:
            if y0 < y1 - 12:
                ty_pos -= 1.5
                valign = "bottom"
            elif y0 > y1 + 12:
                ty_pos += 1.5
                valign = "top"
            else:
                valign = "middle"
        else:
            valign = "middle"
        fig.math_text(tx_pos, ty_pos, kw["text"], fs=kw["fs"], bold=kw["bold"],
                      color=kw["color"], anchor=anch, valign=valign,
                      mask=kw["mask"], mask_color=kw.get("mask_color", "#ffffff"), mask_pad=(1.8, 1.0),
                      layer="annotations", data_kind="annotation")

    def _draw_span_arrow(self, kw: Dict[str, Any]) -> None:
        fig = self.fig
        x0, y0 = self.tx(kw["p0"][0]), self.ty(kw["p0"][1])
        x1, y1 = self.tx(kw["p1"][0]), self.ty(kw["p1"][1])
        dx, dy = x1 - x0, y1 - y0
        dist = math.hypot(dx, dy)
        if dist < 4.0:
            return
        ux, uy = dx / dist, dy / dist
        # Trim tips slightly so arrowheads kiss markers cleanly
        pad = 3.6
        sx0, sy0 = x0 + ux * pad, y0 + uy * pad
        sx1, sy1 = x1 - ux * pad, y1 - uy * pad
        arr_end = fig._ensure_arrow(kw["color"], size="sm")
        arr_start = fig._ensure_arrow(kw["color"], size="sm", start=True)
        fig.layers["annotations"].append(
            f'<line x1="{fmt(sx0)}" y1="{fmt(sy0)}" x2="{fmt(sx1)}" y2="{fmt(sy1)}" '
            f'stroke="{kw["color"]}" stroke-width="{fmt(kw["lw"])}" '
            f'marker-start="url(#{arr_start})" marker-end="url(#{arr_end})" data-kind="callout-arrow"/>'
        )
        if kw["label"]:
            mx, my = (x0 + x1) / 2.0 + kw["label_dx"], (y0 + y1) / 2.0 + kw["label_dy"]
            fig.math_text(mx, my, kw["label"], fs=kw["fs"], bold=kw["bold"],
                          color=kw["color"], anchor=kw["anchor"], valign="middle",
                          mask=kw["mask"], mask_pad=(1.8, 1.0),
                          layer="annotations", data_kind="annotation")

    def _draw_axes_frame(
        self,
        x_maj: List[float],
        x_min: List[float],
        y_maj: List[float],
        y_min: List[float],
    ) -> None:
        fig = self.fig
        ax_elems: List[str] = []
        x0, y0, x1, y1 = self.x, self.y, self.x + self.w, self.y + self.h

        # Spines
        if self.boxed:
            ax_elems.append(
                f'<rect x="{fmt(x0)}" y="{fmt(y0)}" width="{fmt(self.w)}" height="{fmt(self.h)}" '
                f'fill="none" stroke="#000000" stroke-width="{fmt(self.spine_lw)}" data-kind="spine"/>'
            )
        else:
            # Authentic Batten L-axes (left + bottom crisp hairline)
            ax_elems.append(
                f'<path d="M {fmt(x0)},{fmt(y0)} L {fmt(x0)},{fmt(y1)} L {fmt(x1)},{fmt(y1)}" '
                f'fill="none" stroke="#000000" stroke-width="{fmt(self.spine_lw)}" stroke-linecap="square" data-kind="spine"/>'
            )
        fig._track(x0, y0, x1, y1)

        # Y ticks & tick labels
        max_ytick_w = 0.0
        if self._show_yticks:
            for idx, vy in enumerate(y_maj):
                py = self.ty(vy)
                if not (y0 - 0.5 <= py <= y1 + 0.5):
                    continue
                ax_elems.append(
                    f'<line x1="{fmt(x0 - self.tick_len)}" y1="{fmt(py)}" x2="{fmt(x0)}" y2="{fmt(py)}" '
                    f'stroke="#000000" stroke-width="{fmt(self.tick_lw)}"/>'
                )
                if self._yticklabels is not None and idx < len(self._yticklabels):
                    lbl = self._yticklabels[idx]
                elif self.yscale == "log" and self._y_fmt is None:
                    exp = int(round(math.log10(max(vy, 1e-12))))
                    lbl = f"10^{{{exp}}}" if abs(vy - 10 ** exp) / max(vy, 1e-12) < 1e-3 else format_tick_num(vy)
                else:
                    lbl = format_tick_num(vy, self._y_fmt)
                bbox = fig.math_text(
                    x0 - self.tick_len - 2.8, py, lbl,
                    fs=self.tick_fs, anchor="end", valign="middle",
                    layer="axes", data_kind="tick",
                )
                max_ytick_w = max(max_ytick_w, bbox[2] - bbox[0])

            if self._minor_ticks and y_min:
                for vy in y_min:
                    py = self.ty(vy)
                    if y0 < py < y1:
                        ax_elems.append(
                            f'<line x1="{fmt(x0 - self.tick_len * 0.55)}" y1="{fmt(py)}" x2="{fmt(x0)}" y2="{fmt(py)}" '
                            f'stroke="#000000" stroke-width="{fmt(self.tick_lw * 0.75)}"/>'
                        )

        # X ticks & tick labels
        max_xtick_h = 0.0
        if self._show_xticks:
            for idx, vx in enumerate(x_maj):
                px = self.tx(vx)
                if not (x0 - 0.5 <= px <= x1 + 0.5):
                    continue
                ax_elems.append(
                    f'<line x1="{fmt(px)}" y1="{fmt(y1)}" x2="{fmt(px)}" y2="{fmt(y1 + self.tick_len)}" '
                    f'stroke="#000000" stroke-width="{fmt(self.tick_lw)}"/>'
                )
                if self._xticklabels is not None and idx < len(self._xticklabels):
                    lbl = self._xticklabels[idx]
                elif self.xscale == "log" and self._x_fmt is None:
                    exp = int(round(math.log10(max(vx, 1e-12))))
                    lbl = f"10^{{{exp}}}" if abs(vx - 10 ** exp) / max(vx, 1e-12) < 1e-3 else format_tick_num(vx)
                else:
                    lbl = format_tick_num(vx, self._x_fmt)
                is_bold = idx in self._x_bold_indices
                if abs(self._x_rotate) > 1e-2:
                    ang = self._x_rotate
                    anch = "end" if ang < 0 else "start"
                    # Shift slightly down-right for -35/-45 deg so label tip aligns cleanly beneath tick
                    tx_off = 1.5 if -60 <= ang < 0 else 0.0
                    ty_off = y1 + self.tick_len + 3.0
                    bbox = fig.text(
                        px + tx_off, ty_off, lbl,
                        fs=self.tick_fs, bold=is_bold, anchor=anch, valign="middle",
                        rotate=ang, layer="axes", data_kind="tick",
                    )
                    max_xtick_h = max(max_xtick_h, bbox[3] - y1)
                else:
                    bbox = fig.math_text(
                        px, y1 + self.tick_len + 2.2, lbl,
                        fs=self.tick_fs, bold=is_bold, anchor="middle", valign="top",
                        layer="axes", data_kind="tick",
                    )
                    max_xtick_h = max(max_xtick_h, bbox[3] - y1)

            if self._minor_ticks and x_min:
                for vx in x_min:
                    px = self.tx(vx)
                    if x0 < px < x1:
                        ax_elems.append(
                            f'<line x1="{fmt(px)}" y1="{fmt(y1)}" x2="{fmt(px)}" y2="{fmt(y1 + self.tick_len * 0.55)}" '
                            f'stroke="#000000" stroke-width="{fmt(self.tick_lw * 0.75)}"/>'
                        )

        # Y-axis label (rotated -90 deg cleanly left of y ticks)
        if self._ylabel:
            yl_x = x0 - self.tick_len - max_ytick_w - self._ylabel_pad - self.label_fs * 0.55
            yl_y = y0 + self.h / 2.0
            fig.math_text(
                yl_x, yl_y, self._ylabel, fs=self.label_fs,
                anchor="middle", valign="middle", rotate=-90.0,
                layer="axes", data_kind="axis-label",
            )

        # X-axis label
        if self._xlabel:
            xl_x = x0 + self.w / 2.0
            xl_y = y1 + max_xtick_h + self._xlabel_pad
            fig.math_text(
                xl_x, xl_y, self._xlabel, fs=self.label_fs,
                anchor="middle", valign="top",
                layer="axes", data_kind="axis-label",
            )

        # Subpanel title (top or bottom — authentic (a) / (b) paper captioning!)
        if self._title:
            if self._title_pos == "bottom":
                ty = y1 + max_xtick_h + (self.label_fs + self._xlabel_pad + 3.0 if self._xlabel else 2.5) + self._title_pad
                fig.math_text(
                    x0 + self.w / 2.0, ty, self._title, fs=self.title_fs, bold=self._title_bold,
                    anchor="middle", valign="top", layer="axes", data_kind="panel-title",
                )
            else:
                ty = y0 - self._title_pad
                fig.math_text(
                    x0 + self.w / 2.0, ty, self._title, fs=self.title_fs, bold=self._title_bold,
                    anchor="middle", valign="bottom", layer="axes", data_kind="panel-title",
                )

        # Emit axes wrapper with metadata bbox for Stage-1 auditing!
        fig.layers["axes"].insert(
            0,
            f'<g data-kind="axes" data-plot-bbox="{fmt(x0)},{fmt(y0)},{fmt(x1)},{fmt(y1)}" '
            f'data-has-ylabel="{"1" if self._ylabel else "0"}" data-has-xlabel="{"1" if self._xlabel else "0"}" '
            f'data-has-xticks="{"1" if (self._show_xticks and len(x_maj) > 0) else "0"}" '
            f'data-has-yticks="{"1" if (self._show_yticks and len(y_maj) > 0) else "0"}" '
            f'id="{self.panel_id}_frame">\n    ' + "\n    ".join(ax_elems) + "\n  </g>"
        )


# ---------------------------------------------------------------------------
# Main BattenPlot Figure Container
# ---------------------------------------------------------------------------
class BattenPlot:
    def __init__(
        self,
        width: float = 680,
        height: float = 220,
        font_mode: str = "times",
        palette: str = "priority",
        title: str = "",
        desc: str = "",
    ):
        self.width = float(width)
        self.height = float(height)
        self.font_mode = FONT_MODE_ALIASES.get(font_mode.lower(), "times")
        self.is_serif = self.font_mode in ("times", "palatino")
        self.base_font = FONT_STACKS[self.font_mode]
        self.mono_font = FONT_STACKS["mono"]
        self.palette = palette
        self.title = title
        self.desc = desc

        self.layers: Dict[str, List[str]] = {
            "bg": [],
            "grid": [],
            "data": [],
            "axes": [],
            "annotations": [],
            "legend": [],
        }
        self._defs: Dict[str, str] = {}
        self._axes_list: List[Axes] = []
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

    def _ensure_clip(self, x: float, y: float, w: float, h: float) -> str:
        cid = self._next_id("clip")
        self._defs[cid] = (
            f'<clipPath id="{cid}">'
            f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}"/>'
            f'</clipPath>'
        )
        return cid

    def _ensure_arrow(self, color_hex: str, size: str = "sm", start: bool = False) -> str:
        col = resolve_color(color_hex)
        tag = "s" if start else "e"
        key = f"arr_{size}_{tag}_{col.lstrip('#')}"
        if key not in self._defs:
            L, W = (6.2, 4.0) if size == "sm" else (8.5, 5.4)
            notch = L * 0.24
            if start:
                self._defs[key] = (
                    f'<marker id="{key}" markerWidth="{fmt(L)}" markerHeight="{fmt(W)}" '
                    f'refX="{fmt(L * 0.16)}" refY="{fmt(W / 2)}" orient="auto" markerUnits="userSpaceOnUse">'
                    f'<path d="M {fmt(L)},0 L 0,{fmt(W / 2)} L {fmt(L)},{fmt(W)} L {fmt(L - notch)},{fmt(W / 2)} Z" fill="{col}"/>'
                    f'</marker>'
                )
            else:
                self._defs[key] = (
                    f'<marker id="{key}" markerWidth="{fmt(L)}" markerHeight="{fmt(W)}" '
                    f'refX="{fmt(L * 0.84)}" refY="{fmt(W / 2)}" orient="auto" markerUnits="userSpaceOnUse">'
                    f'<path d="M 0,0 L {fmt(L)},{fmt(W / 2)} L 0,{fmt(W)} L {fmt(notch)},{fmt(W / 2)} Z" fill="{col}"/>'
                    f'</marker>'
                )
        return key

    def _ensure_hatch(self, fill_hex: str, hatch: str, stroke_hex: str = "#000000") -> str:
        """Create deterministic native SVG 1.1 <pattern> for grayscale-safe bar/segment hatching (print-safe pitch, zero 1x moire)."""
        h = (hatch or "").strip()
        if not h:
            return fill_hex
        col = resolve_color(fill_hex)
        scol = resolve_color(stroke_hex)
        if hex_luminance(col) < 95 and scol == "#000000":
            scol = "#ffffff"
        tag = re.sub(r"[^a-z0-9]", "", h.replace("/", "s").replace("\\", "b").replace(".", "d").replace("-", "h").replace("|", "v").lower())
        pid = f"pat_{tag}_{col.lstrip('#')}_{scol.lstrip('#')}"
        if pid not in self._defs:
            if "/" in h:
                p = 6.0
                body = (
                    f'<rect width="{fmt(p)}" height="{fmt(p)}" fill="{col}"/>'
                    f'<path d="M 0,{fmt(p)} L {fmt(p)},0 M {fmt(-p/2)},{fmt(p/2)} L {fmt(p/2)},{fmt(-p/2)} '
                    f'M {fmt(p/2)},{fmt(p*1.5)} L {fmt(p*1.5)},{fmt(p/2)}" '
                    f'stroke="{scol}" stroke-width="0.55" stroke-opacity="0.72"/>'
                )
            elif "\\" in h:
                p = 6.0
                body = (
                    f'<rect width="{fmt(p)}" height="{fmt(p)}" fill="{col}"/>'
                    f'<path d="M 0,0 L {fmt(p)},{fmt(p)} M {fmt(p/2)},{fmt(-p/2)} L {fmt(p*1.5)},{fmt(p/2)} '
                    f'M {fmt(-p/2)},{fmt(p/2)} L {fmt(p/2)},{fmt(p*1.5)}" '
                    f'stroke="{scol}" stroke-width="0.55" stroke-opacity="0.72"/>'
                )
            elif "x" in h.lower():
                p = 6.6
                body = (
                    f'<rect width="{fmt(p)}" height="{fmt(p)}" fill="{col}"/>'
                    f'<path d="M 0,0 L {fmt(p)},{fmt(p)} M {fmt(p)},0 L 0,{fmt(p)}" '
                    f'stroke="{scol}" stroke-width="0.50" stroke-opacity="0.65"/>'
                )
            elif "." in h:
                p = 5.2
                body = (
                    f'<rect width="{fmt(p)}" height="{fmt(p)}" fill="{col}"/>'
                    f'<circle cx="{fmt(p*0.25)}" cy="{fmt(p*0.25)}" r="0.68" fill="{scol}" fill-opacity="0.72"/>'
                    f'<circle cx="{fmt(p*0.75)}" cy="{fmt(p*0.75)}" r="0.68" fill="{scol}" fill-opacity="0.72"/>'
                )
            elif "-" in h:
                p = 4.5
                body = (
                    f'<rect width="{fmt(p)}" height="{fmt(p)}" fill="{col}"/>'
                    f'<line x1="0" y1="{fmt(p/2)}" x2="{fmt(p)}" y2="{fmt(p/2)}" '
                    f'stroke="{scol}" stroke-width="0.55" stroke-opacity="0.70"/>'
                )
            elif "|" in h:
                p = 4.5
                body = (
                    f'<rect width="{fmt(p)}" height="{fmt(p)}" fill="{col}"/>'
                    f'<line x1="{fmt(p/2)}" y1="0" x2="{fmt(p/2)}" y2="{fmt(p)}" '
                    f'stroke="{scol}" stroke-width="0.55" stroke-opacity="0.70"/>'
                )
            else:
                return col
            self._defs[pid] = (
                f'<pattern id="{pid}" patternUnits="userSpaceOnUse" width="{fmt(p)}" height="{fmt(p)}">'
                f'{body}</pattern>'
            )
        return f"url(#{pid})"

    # -- Axes & Subplot Management --
    def add_axes(self, x: float, y: float, w: float, h: float, **kwargs: Any) -> Axes:
        ax = Axes(self, x, y, w, h, **kwargs)
        self._axes_list.append(ax)
        return ax

    def subplots(
        self,
        nrows: int = 1,
        ncols: int = 1,
        *,
        margin_left: float = 42.0,
        margin_right: float = 10.0,
        margin_top: float = 24.0,
        margin_bottom: float = 34.0,
        wspace: float = 42.0,
        hspace: float = 34.0,
        width_ratios: Optional[Sequence[float]] = None,
        height_ratios: Optional[Sequence[float]] = None,
        **ax_kwargs: Any,
    ) -> Any:
        """Create a cleanly aligned grid of Axes panels sized directly to print column widths."""
        avail_w = self.width - margin_left - margin_right - wspace * (ncols - 1)
        avail_h = self.height - margin_top - margin_bottom - hspace * (nrows - 1)
        wr = list(width_ratios) if width_ratios else [1.0] * ncols
        hr = list(height_ratios) if height_ratios else [1.0] * nrows
        wr_sum = sum(wr)
        hr_sum = sum(hr)
        col_ws = [avail_w * (r / wr_sum) for r in wr]
        row_hs = [avail_h * (r / hr_sum) for r in hr]

        grid: List[List[Axes]] = []
        cy = margin_top
        for r in range(nrows):
            row: List[Axes] = []
            cx = margin_left
            for c in range(ncols):
                row.append(self.add_axes(cx, cy, col_ws[c], row_hs[r], **ax_kwargs))
                cx += col_ws[c] + wspace
            grid.append(row)
            cy += row_hs[r] + hspace

        if nrows == 1 and ncols == 1:
            return grid[0][0]
        if nrows == 1:
            return grid[0]
        if ncols == 1:
            return [row[0] for row in grid]
        return grid

    # -- Typography & Math Text --
    def text(
        self,
        x: float,
        y: float,
        s: str,
        *,
        fs: float = 9.0,
        bold: bool = False,
        italic: bool = False,
        mono: bool = False,
        color: str = "black",
        anchor: str = "middle",
        valign: str = "middle",
        rotate: float = 0.0,
        mask: bool = False,
        mask_color: str = "white",
        mask_pad: Tuple[float, float] = (1.5, 0.8),
        layer: str = "annotations",
        data_kind: str = "",
    ) -> Tuple[float, float, float, float]:
        ff = self.mono_font if mono else self.base_font
        col = resolve_color(color)
        w = est_text_width(s, fs=fs, bold=bold, mono=mono, serif=(self.is_serif and not mono))
        h = fs * 1.05

        if valign == "top":
            y_base = y + fs * 0.82
        elif valign == "bottom":
            y_base = y - fs * 0.14
        else:
            y_base = y + fs * 0.34

        # Unrotated bounding box around (x, y_base)
        if anchor == "start":
            ux0, ux1 = 0.0, w
        elif anchor == "end":
            ux0, ux1 = -w, 0.0
        else:
            ux0, ux1 = -w / 2.0, w / 2.0
        uy0, uy1 = -fs * 0.82, fs * 0.22

        if abs(rotate) > 1e-2:
            rad = math.radians(rotate)
            ca, sa = math.cos(rad), math.sin(rad)
            corners = [
                (x + px * ca - py * sa, y_base + px * sa + py * ca)
                for px in (ux0, ux1) for py in (uy0, uy1)
            ]
            bx0 = min(c[0] for c in corners)
            bx1 = max(c[0] for c in corners)
            by0 = min(c[1] for c in corners)
            by1 = max(c[1] for c in corners)
            tf = f' transform="rotate({fmt(rotate)},{fmt(x)},{fmt(y_base)})"'
        else:
            bx0, bx1 = x + ux0, x + ux1
            by0, by1 = y_base + uy0, y_base + uy1
            tf = ""

        attrs = [
            f'x="{fmt(x)}"', f'y="{fmt(y_base)}"',
            f'font-family="{ff}"', f'font-size="{fmt(fs)}"',
            f'fill="{col}"', f'text-anchor="{anchor}"',
        ]
        if bold:
            attrs.append('font-weight="bold"')
        if italic:
            attrs.append('font-style="italic"')
        if data_kind:
            attrs.append(f'data-kind="{data_kind}"')

        elems: List[str] = []
        if mask and abs(rotate) < 1e-2:
            px, py = mask_pad
            mcol = resolve_color(mask_color)
            elems.append(
                f'<rect x="{fmt(bx0 - px)}" y="{fmt(by0 - py)}" '
                f'width="{fmt(bx1 - bx0 + 2 * px)}" height="{fmt(by1 - by0 + 2 * py)}" '
                f'rx="1.2" fill="{mcol}" stroke="none"/>'
            )
        elems.append(f'<text {" ".join(attrs)}{tf}>{xml_esc(s)}</text>')
        self.layers[layer].append("\n  ".join(elems))
        self._track(bx0, by0, bx1, by1)
        return (bx0, by0, bx1, by1)

    def math_text(
        self,
        x: float,
        y: float,
        s: str,
        *,
        fs: float = 9.0,
        bold: bool = False,
        mono: bool = False,
        color: str = "black",
        anchor: str = "middle",
        valign: str = "middle",
        rotate: float = 0.0,
        mask: bool = False,
        mask_color: str = "white",
        mask_pad: Tuple[float, float] = (1.5, 0.8),
        layer: str = "annotations",
        data_kind: str = "",
    ) -> Tuple[float, float, float, float]:
        """Render text supporting ^{superscript}, _{subscript}, and *italic* tokens cleanly in resvg & Inkscape."""
        if not re.search(r"[_^]\{|\*[^*]+\*", str(s)):
            return self.text(
                x, y, str(s), fs=fs, bold=bold, mono=mono, color=color,
                anchor=anchor, valign=valign, rotate=rotate, mask=mask,
                mask_color=mask_color, mask_pad=mask_pad, layer=layer, data_kind=data_kind,
            )

        ff = self.mono_font if mono else self.base_font
        col = resolve_color(color)
        w = est_text_width(s, fs=fs, bold=bold, mono=mono, serif=(self.is_serif and not mono))

        if valign == "top":
            y_base = y + fs * 0.84
        elif valign == "bottom":
            y_base = y - fs * 0.14
        else:
            y_base = y + fs * 0.34

        if anchor == "start":
            ux0, ux1 = 0.0, w
        elif anchor == "end":
            ux0, ux1 = -w, 0.0
        else:
            ux0, ux1 = -w / 2.0, w / 2.0
        uy0, uy1 = -fs * 0.90, fs * 0.25

        if abs(rotate) > 1e-2:
            rad = math.radians(rotate)
            ca, sa = math.cos(rad), math.sin(rad)
            corners = [
                (x + px * ca - py * sa, y_base + px * sa + py * ca)
                for px in (ux0, ux1) for py in (uy0, uy1)
            ]
            bx0 = min(c[0] for c in corners)
            bx1 = max(c[0] for c in corners)
            by0 = min(c[1] for c in corners)
            by1 = max(c[1] for c in corners)
            tf = f' transform="rotate({fmt(rotate)},{fmt(x)},{fmt(y_base)})"'
        else:
            bx0, bx1 = x + ux0, x + ux1
            by0, by1 = y_base + uy0, y_base + uy1
            tf = ""

        tokens = re.split(r"(_\{[^}]*\}|\^\{[^}]*\}|\*[^*]+\*)", str(s))
        sub_fs = fmt(fs * 0.72)
        sub_dy = fs * 0.23
        sup_dy = -fs * 0.34
        pieces: List[str] = []
        pending_reset = 0.0
        for tok in tokens:
            if not tok:
                continue
            if tok.startswith("_{") and tok.endswith("}"):
                dy_val = sub_dy - pending_reset
                pieces.append(f'<tspan font-size="{sub_fs}" dy="{fmt(dy_val)}">{xml_esc(tok[2:-1])}</tspan>')
                pending_reset = sub_dy
            elif tok.startswith("^{") and tok.endswith("}"):
                dy_val = sup_dy - pending_reset
                pieces.append(f'<tspan font-size="{sub_fs}" dy="{fmt(dy_val)}">{xml_esc(tok[2:-1])}</tspan>')
                pending_reset = sup_dy
            elif tok.startswith("*") and tok.endswith("*") and len(tok) >= 3:
                dy_attr = f' dy="{fmt(-pending_reset)}"' if abs(pending_reset) > 1e-4 else ""
                pieces.append(f'<tspan font-style="italic"{dy_attr}>{xml_esc(tok[1:-1])}</tspan>')
                pending_reset = 0.0
            else:
                if abs(pending_reset) > 1e-4:
                    pieces.append(f'<tspan dy="{fmt(-pending_reset)}">{xml_esc(tok)}</tspan>')
                    pending_reset = 0.0
                else:
                    pieces.append(xml_esc(tok))

        attrs = [
            f'x="{fmt(x)}"', f'y="{fmt(y_base)}"',
            f'font-family="{ff}"', f'font-size="{fmt(fs)}"',
            f'fill="{col}"', f'text-anchor="{anchor}"',
        ]
        if bold:
            attrs.append('font-weight="bold"')
        if data_kind:
            attrs.append(f'data-kind="{data_kind}"')

        elems: List[str] = []
        if mask and abs(rotate) < 1e-2:
            px, py = mask_pad
            mcol = resolve_color(mask_color)
            elems.append(
                f'<rect x="{fmt(bx0 - px)}" y="{fmt(by0 - py)}" '
                f'width="{fmt(bx1 - bx0 + 2 * px)}" height="{fmt(by1 - by0 + 2 * py)}" '
                f'rx="1.2" fill="{mcol}" stroke="none"/>'
            )
        elems.append(f'<text {" ".join(attrs)}{tf}>{"".join(pieces)}</text>')
        self.layers[layer].append("\n  ".join(elems))
        self._track(bx0, by0, bx1, by1)
        return (bx0, by0, bx1, by1)

    # -- Compact Frameless Horizontal Legend --
    def legend(
        self,
        items: Optional[Sequence[Dict[str, Any]]] = None,
        *,
        axes: Optional[Axes] = None,
        loc: str = "top",
        x: Optional[float] = None,
        y: Optional[float] = None,
        ncol: Optional[int] = None,
        fs: float = 9.2,
        swatch_w: float = 12.0,
        swatch_h: float = 7.5,
        gap_x: float = 12.0,
        gap_y: float = 4.5,
        offset_y: float = 0.0,
        framed: bool = False,
        bg: Optional[str] = None,
    ) -> Tuple[float, float, float, float]:
        """Draw a compact Batten frameless horizontal legend (auto-collects deduplicated series if items=None)."""
        if items is None:
            raw: List[Dict[str, Any]] = []
            seen_idx: Dict[str, int] = {}
            src_axes = [axes] if axes is not None else self._axes_list
            for ax in src_axes:
                for it in ax._legend_items:
                    lbl = it["label"]
                    if lbl not in seen_idx:
                        seen_idx[lbl] = len(raw)
                        raw.append(it)
                    elif raw[seen_idx[lbl]].get("kind") == "marker" and it.get("kind") == "line":
                        # Upgrade marker-only swatch to combined line+marker swatch in shared multi-panel legends
                        raw[seen_idx[lbl]] = it
            entry_list = raw
        else:
            entry_list = list(items)
        if not entry_list:
            return (0.0, 0.0, 0.0, 0.0)

        n = len(entry_list)
        nc = ncol if ncol is not None else n
        nr = int(math.ceil(n / max(1, nc)))
        text_gap = 4.0

        # Compute column widths for crisp multi-row alignment
        item_ws = [
            swatch_w + text_gap + est_text_width(it["label"], fs=fs, serif=self.is_serif)
            for it in entry_list
        ]
        if nr == 1:
            total_w = sum(item_ws) + gap_x * (n - 1)
            col_ws = item_ws
        else:
            col_ws = [0.0] * nc
            for idx, iw in enumerate(item_ws):
                col_ws[idx % nc] = max(col_ws[idx % nc], iw)
            total_w = sum(col_ws) + gap_x * (nc - 1)

        row_h = max(swatch_h, fs * 1.1)
        total_h = nr * row_h + (nr - 1) * gap_y

        # Determine placement
        ref_x0 = axes.x if axes else (min(a.x for a in self._axes_list) if self._axes_list else 0.0)
        ref_x1 = (axes.x + axes.w) if axes else (max(a.x + a.w for a in self._axes_list) if self._axes_list else self.width)
        ref_y0 = axes.y if axes else (min(a.y for a in self._axes_list) if self._axes_list else 0.0)
        ref_y1 = (axes.y + axes.h) if axes else (max(a.y + a.h for a in self._axes_list) if self._axes_list else self.height)

        if x is not None and y is not None:
            lx, ly = float(x), float(y)
        elif loc == "top":
            lx = (ref_x0 + ref_x1) / 2.0 - total_w / 2.0
            ly = ref_y0 - total_h - 6.0
        elif loc == "bottom":
            lx = (ref_x0 + ref_x1) / 2.0 - total_w / 2.0
            ly = ref_y1 + 26.0
        elif loc == "upper left":
            lx = ref_x0 + 6.0
            ly = ref_y0 + 5.0
        elif loc == "upper right":
            lx = ref_x1 - total_w - 6.0
            ly = ref_y0 + 5.0
        elif loc == "lower right":
            lx = ref_x1 - total_w - 6.0
            ly = ref_y1 - total_h - 6.0
        elif loc == "lower left":
            lx = ref_x0 + 6.0
            ly = ref_y1 - total_h - 6.0
        else:
            lx = (ref_x0 + ref_x1) / 2.0 - total_w / 2.0
            ly = ref_y0 - total_h - 6.0
        ly += offset_y

        pad_x = 5.0 if (framed or bg) else 1.5
        pad_y = 3.5 if (framed or bg) else 1.0
        bx0, by0 = lx - pad_x, ly - pad_y
        bx1, by1 = lx + total_w + pad_x, ly + total_h + pad_y

        elems: List[str] = []
        if framed or bg:
            bg_col = resolve_color(bg) if bg else "#ffffff"
            st = 'stroke="#000000" stroke-width="0.65"' if framed else 'stroke="none"'
            elems.append(
                f'<rect x="{fmt(bx0)}" y="{fmt(by0)}" width="{fmt(bx1 - bx0)}" height="{fmt(by1 - by0)}" '
                f'fill="{bg_col}" fill-opacity="0.94" {st}/>'
            )

        for idx, it in enumerate(entry_list):
            r = idx // nc
            c = idx % nc
            if nr == 1:
                ix = lx + sum(item_ws[:idx]) + gap_x * idx
            else:
                ix = lx + sum(col_ws[:c]) + gap_x * c
            iy = ly + r * (row_h + gap_y) + row_h / 2.0
            kind = it.get("kind", "bar")

            if kind == "bar":
                fill_hex = resolve_color(it.get("fill", "green_b"))
                hatch = it.get("hatch", "")
                fill_attr = self._ensure_hatch(fill_hex, hatch) if hatch else fill_hex
                st_hex = resolve_color(it.get("stroke", "black"))
                elems.append(
                    f'<rect x="{fmt(ix)}" y="{fmt(iy - swatch_h/2)}" width="{fmt(swatch_w)}" height="{fmt(swatch_h)}" '
                    f'fill="{fill_attr}" stroke="{st_hex}" stroke-width="0.65" data-base-fill="{fill_hex}"/>'
                )
            elif kind == "line":
                st_hex = resolve_color(it.get("stroke", "green_c"))
                ls = it.get("ls", "solid")
                lw = it.get("lw", 1.35)
                da = DASH_ARRAYS.get(ls, ls)
                da_attr = f' stroke-dasharray="{da}"' if da else ""
                if ls != "none":
                    elems.append(
                        f'<line x1="{fmt(ix)}" y1="{fmt(iy)}" x2="{fmt(ix + swatch_w)}" y2="{fmt(iy)}" '
                        f'stroke="{st_hex}" stroke-width="{fmt(lw)}"{da_attr}/>'
                    )
                if it.get("marker"):
                    elems.append(marker_svg(
                        it["marker"], ix + swatch_w / 2.0, iy, 2.7,
                        fill=resolve_color(it.get("fill", st_hex)),
                        stroke=resolve_color(it.get("marker_edge", "black")), sw=0.6,
                    ))
            else:  # marker only
                st_hex = resolve_color(it.get("fill", it.get("stroke", "green_c")))
                elems.append(marker_svg(
                    it.get("marker", "circle"), ix + swatch_w / 2.0, iy, 2.9,
                    fill=st_hex, stroke=resolve_color(it.get("marker_edge", "black")), sw=0.6,
                ))

            # Text element directly inside legend group
            tx = ix + swatch_w + text_gap
            y_base = iy + fs * 0.34
            elems.append(
                f'<text x="{fmt(tx)}" y="{fmt(y_base)}" font-family="{self.base_font}" '
                f'font-size="{fmt(fs)}" fill="#000000" text-anchor="start" data-kind="legend-text">'
                f'{xml_esc(it["label"])}</text>'
            )

        self.layers["legend"].append(
            f'<g data-kind="legend" data-bbox="{fmt(bx0)},{fmt(by0)},{fmt(bx1)},{fmt(by1)}" '
            f'data-loc="{xml_esc(loc)}">\n    ' + "\n    ".join(elems) + "\n  </g>"
        )
        self._track(bx0, by0, bx1, by1)
        return (bx0, by0, bx1, by1)

    # -- Finalize & Export Clean SVG 1.1 --
    def finalize(self) -> None:
        for ax in self._axes_list:
            ax._finalize()

    def to_svg(self, auto_fit: bool = True, pad: float = 6.0) -> str:
        self.finalize()
        if auto_fit and self._bbox[0] < math.inf:
            vx0 = math.floor(self._bbox[0] - pad)
            vy0 = math.floor(self._bbox[1] - pad)
            vw = math.ceil((self._bbox[2] + pad) - vx0)
            vh = math.ceil((self._bbox[3] + pad) - vy0)
        else:
            vx0, vy0, vw, vh = 0, 0, int(math.ceil(self.width)), int(math.ceil(self.height))

        lines: List[str] = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{vw}" height="{vh}" '
            f'viewBox="{vx0} {vy0} {vw} {vh}" version="1.1">',
        ]
        if self.title:
            lines.append(f'  <title>{xml_esc(self.title)}</title>')
        if self.desc:
            lines.append(f'  <desc>{xml_esc(self.desc)}</desc>')
        if self._defs:
            lines.append('  <defs>')
            for dstr in self._defs.values():
                lines.append(f'    {dstr}')
            lines.append('  </defs>')

        # Solid crisp white background covering the exact viewBox
        lines.append(
            f'  <g id="layer-bg">\n'
            f'    <rect x="{vx0}" y="{vy0}" width="{vw}" height="{vh}" fill="#ffffff" stroke="none" data-kind="canvas-bg"/>'
        )
        for item in self.layers["bg"]:
            lines.append(f'    {item}')
        lines.append('  </g>')

        for lname in ("grid", "data", "axes", "annotations", "legend"):
            if self.layers[lname]:
                lines.append(f'  <g id="layer-{lname}">')
                for item in self.layers[lname]:
                    lines.append(f'    {item}')
                lines.append('  </g>')

        lines.append('</svg>')
        return "\n".join(lines) + "\n"

    def save(self, path: str, auto_fit: bool = True, pad: float = 6.0) -> str:
        svg = self.to_svg(auto_fit=auto_fit, pad=pad)
        parent = os.path.dirname(os.path.abspath(path))
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
        return os.path.abspath(path)
