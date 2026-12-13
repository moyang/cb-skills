#!/usr/bin/env python3
"""
audit_plot.py — Stage 1 Deterministic SVG AST + Rendered PNG Plot Auditor for `cb-plot`.

Checks:
  1. XML well-formedness & Inkscape/vector hygiene (no <foreignObject>, no <filter>, no external URLs)
  2. Data-Truthfulness & Scale Integrity:
     - Linear bar charts must start at y=0 (unless explicitly log-scale or baseline_ok="1")
     - Every plot panel must have Y-axis label and tick labels
  3. Typography, Print Scale & Label Cleanliness:
     - Authentic Times New Roman / Helvetica / Arial / Consolas font stacks
     - Absolute minimum font floor (>= 7.5px) & relative print-scale ratio (med_fs / canvas_w)
     - Calm typographic restraint (bold <= 35%)
     - Zero text-on-text collisions (handles rotated tick & Y-axis labels accurately)
     - Zero viewport edge clipping
  4. Legend-vs.-Data Occlusion:
     - Verifies legend bbox does not collide with plotted bars or markers
  5. Authentic cbatten.gpl Palette, Color Priority Ladder & Grayscale Print Safety:
     - Exact palette conformance (zero neon / off-palette colors)
     - Color Priority Ladder (Green -> Blue -> Yellow -> Orange -> Red; flags casual Red without Green)
     - Crisp bar outlines (no borderless washed-out bars)
     - Grayscale safety: warns if >= 4 multi-hue bar series have 0 hatches, or >= 3 line series share 1 marker
  6. Rendered PNG Pixel Metrics (via render_svg.mjs --metrics):
     - Zero edge clipping (touches_edge), tight outer framing (bbox_area_ratio >= 0.80)
     - Optional 1x print-scale thumbnail (--thumb) for Visual Judge cold-read legibility audit

Usage:
  python audit_plot.py <plot.svg> [--png <plot.png>] [--thumb <thumb.png>] [--scale 2] [--json]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import statistics
import subprocess
import sys
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPT_DIR)
PALETTE_JSON = os.path.join(SKILL_DIR, "resources", "palette.json")
RENDER_SCRIPT = os.path.join(SCRIPT_DIR, "render_svg.mjs")

ALLOWED_FONT_TOKENS = (
    "times", "serif", "helvetica", "arial", "sans-serif", "liberation",
    "nimbus", "palatino", "book antiqua", "georgia", "consolas", "courier",
    "inconsolata", "monospace", "dejavu",
)


def load_palette() -> Tuple[Dict[str, str], Dict[str, str]]:
    with open(PALETTE_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)
    hex_to_family: Dict[str, str] = {}
    hex_to_name: Dict[str, str] = {}
    for fam, tiers in data["families"].items():
        for tier, hx in tiers.items():
            hx = hx.lower()
            hex_to_family[hx] = fam
            hex_to_name[hx] = f"{fam}_{tier}"
    hex_to_family[data["control_wire_blue"].lower()] = "blue"
    hex_to_name[data["control_wire_blue"].lower()] = "ctrl_blue"
    for fam, hx in data.get("stage_bands", {}).items():
        hx = hx.lower()
        hex_to_family[hx] = "neutral" if fam == "gray" else fam
        hex_to_name[hx] = f"band_{fam}"
    for name, hx in data.get("neutrals", {}).items():
        hx = hx.lower()
        hex_to_family[hx] = "neutral"
        hex_to_name[hx] = name
    # Grid gray neutral
    hex_to_family["#cccccc"] = "neutral"
    hex_to_name["#cccccc"] = "gray_grid"
    return hex_to_family, hex_to_name


def parse_color(val: Optional[str]) -> Optional[str]:
    if not val:
        return None
    v = val.strip().lower()
    if v in ("none", "transparent", "inherit", "currentcolor") or v.startswith("url("):
        return None
    named = {"black": "#000000", "white": "#ffffff", "gray": "#808080", "grey": "#808080"}
    if v in named:
        return named[v]
    m = re.match(r"^#([0-9a-f]{3})$", v)
    if m:
        s = m.group(1)
        return f"#{s[0]*2}{s[1]*2}{s[2]*2}"
    m = re.match(r"^#([0-9a-f]{6})$", v)
    if m:
        return f"#{m.group(1)}"
    m = re.match(r"^rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)$", v)
    if m:
        return f"#{int(m.group(1)):02x}{int(m.group(2)):02x}{int(m.group(3)):02x}"
    return None


def hex_to_rgb(hx: str) -> Tuple[int, int, int]:
    return (int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16))


def is_grayscale(hx: str, tol: int = 8) -> bool:
    r, g, b = hex_to_rgb(hx)
    return max(abs(r - g), abs(g - b), abs(r - b)) <= tol


def classify_color(hx: str, hex_to_family: Dict[str, str]) -> Tuple[str, float]:
    if hx in hex_to_family:
        return (hex_to_family[hx], 0.0)
    if is_grayscale(hx):
        return ("neutral", 0.0)
    r1, g1, b1 = hex_to_rgb(hx)
    best_fam, best_d = "off_palette", 9999.0
    for phx, fam in hex_to_family.items():
        if fam == "neutral":
            continue
        r2, g2, b2 = hex_to_rgb(phx)
        d = math.sqrt((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2)
        if d < best_d:
            best_d = d
            best_fam = fam
    if best_d <= 22.0:
        return (best_fam, best_d)
    return ("off_palette", best_d)


def parse_num(s: Optional[str]) -> Optional[float]:
    if not s:
        return None
    m = re.match(r"^\s*([+-]?\d*\.?\d+)", s.strip())
    return float(m.group(1)) if m else None


def parse_style(elem: ET.Element) -> Dict[str, str]:
    props: Dict[str, str] = {}
    st = elem.attrib.get("style", "")
    for part in st.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            props[k.strip().lower()] = v.strip()
    for k in ("fill", "stroke", "stroke-width", "font-family", "font-size", "font-weight", "text-anchor"):
        if k in elem.attrib:
            props[k] = elem.attrib[k]
    return props


def strip_ns(tag: str) -> str:
    return tag.split("}", 1)[1] if "}" in tag else tag


def est_text_w(text: str, fs: float, bold: bool = False, serif: bool = True) -> float:
    if not text:
        return 0.0
    narrow = set("ilIjtf1!|.,:;`'()[] /−-")
    wide = set("mwMW@#%&QOGD×")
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
    return w * fs * (1.06 if bold else 1.0)


def bbox_overlap(a: Tuple[float, float, float, float], b: Tuple[float, float, float, float], pad: float = 0.0) -> bool:
    return not (a[2] <= b[0] + pad or b[2] <= a[0] + pad or a[3] <= b[1] + pad or b[3] <= a[1] + pad)


def parse_rotate(tf: str) -> Optional[Tuple[float, float, float]]:
    m = re.search(r"rotate\(\s*([+-]?\d*\.?\d+)(?:[\s,]+([+-]?\d*\.?\d+)[\s,]+([+-]?\d*\.?\d+))?\s*\)", tf or "")
    if not m:
        return None
    ang = float(m.group(1))
    cx = float(m.group(2)) if m.group(2) is not None else 0.0
    cy = float(m.group(3)) if m.group(3) is not None else 0.0
    return (ang, cx, cy)


def audit_svg_plot(svg_path: str) -> Dict[str, Any]:
    hex_to_family, _ = load_palette()
    issues: List[Dict[str, str]] = []

    def add(sev: str, cat: str, code: str, msg: str, fix: str) -> None:
        issues.append({"severity": sev, "category": cat, "code": code, "message": msg, "fix": fix})

    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()
    except ET.ParseError as e:
        return {
            "pass": False,
            "errors": 1,
            "warnings": 0,
            "issues": [{"severity": "error", "category": "xml", "code": "invalid-xml", "message": str(e), "fix": "Fix XML syntax."}],
            "summary": {},
        }

    # 1. viewBox
    vb_str = root.attrib.get("viewBox", "")
    vb = None
    if vb_str:
        parts = [float(p) for p in re.split(r"[\s,]+", vb_str.strip()) if p]
        if len(parts) == 4 and parts[2] > 0 and parts[3] > 0:
            vb = tuple(parts)
    if vb is None:
        add("error", "geometry", "missing-viewbox", "Root <svg> lacks a valid viewBox.", "Set viewBox='x0 y0 w h' via BattenPlot.save(auto_fit=True).")

    # Collect AST elements
    font_sizes: List[float] = []
    bold_texts = 0
    total_texts = 0
    text_items: List[Dict[str, Any]] = []
    off_palette: Dict[str, int] = {}
    series_hues: set[str] = set()
    bar_fills: set[str] = set()
    bar_hatches: set[str] = set()
    borderless_bars = 0
    total_bars = 0
    bar_bboxes: List[Tuple[float, float, float, float]] = []
    marker_pts: List[Tuple[float, float]] = []
    line_series_count = 0
    line_markers: set[str] = set()
    legend_bboxes: List[Tuple[float, float, float, float, str]] = []
    axes_count = 0
    bad_fonts: set[str] = set()

    for elem in root.iter():
        tag = strip_ns(elem.tag)
        if tag == "foreignObject":
            add("error", "hygiene", "foreign-object", "<foreignObject> is forbidden in Inkscape-editable SVG 1.1.", "Use pure SVG <text>/<tspan>.")
        elif tag == "filter":
            add("error", "hygiene", "svg-filter", "SVG <filter> effects are forbidden in Batten academic plots.", "Remove drop shadows/blurs; use crisp hairlines.")
        elif tag == "image":
            href = elem.attrib.get("href", "") or elem.attrib.get("{http://www.w3.org/1999/xlink}href", "")
            if href.startswith(("http://", "https://")):
                add("error", "hygiene", "external-image", f"External image URL '{href}' breaks standalone reproducibility.", "Use pure vector geometry.")

        kind = elem.attrib.get("data-kind", "")
        props = parse_style(elem)

        # Palette check (skip canvas bg & pattern defs handled via base-fill)
        for attr_name in ("fill", "stroke"):
            raw = props.get(attr_name)
            hx = parse_color(raw)
            if hx:
                fam, _ = classify_color(hx, hex_to_family)
                if fam == "off_palette":
                    off_palette[hx] = off_palette.get(hx, 0) + 1

        # Also check data-base-fill on hatched bars
        base_fill = parse_color(elem.attrib.get("data-base-fill"))
        if base_fill:
            fam, _ = classify_color(base_fill, hex_to_family)
            if fam == "off_palette":
                off_palette[base_fill] = off_palette.get(base_fill, 0) + 1

        # Axes completeness & open L-axis spine check (no upper/right boundary lines!)
        if tag == "rect" and kind == "spine":
            add("error", "axes", "boxed-top-right-spines",
                "Plot panel draws upper and right boundary lines (boxed=True).",
                "Set boxed=False to use clean open L-axes with no top or right boundary lines.")

        if tag == "g" and kind == "axes":
            axes_count += 1
            if elem.attrib.get("data-has-ylabel") == "0" and elem.attrib.get("data-has-yticks") == "1":
                add("warning", "axes", "missing-ylabel", f"Plot panel '{elem.attrib.get('id', '')}' has Y ticks but no Y-axis label.",
                    "Call ax.set_ylabel('Metric (units)') so the scale is self-contained.")
            if elem.attrib.get("data-has-xticks") == "0" and elem.attrib.get("data-has-yticks") == "0":
                add("error", "axes", "missing-ticks", f"Plot panel '{elem.attrib.get('id', '')}' has no visible ticks.",
                    "Ensure axis limits and tick labels are defined.")

        # Data-truthfulness check on bar charts
        if tag == "g" and kind == "bars":
            yscale = elem.attrib.get("data-y-scale", "linear")
            ybase = parse_num(elem.attrib.get("data-y-baseline"))
            ok_flag = elem.attrib.get("data-baseline-ok", "0")
            if yscale == "linear" and ybase is not None and abs(ybase) > 1e-6 and ok_flag != "1":
                add("error", "truthfulness", "bar-nonzero-baseline",
                    f"Linear bar chart starts at non-zero baseline y={ybase:g}, distorting relative bar magnitudes.",
                    "Start linear bar charts at y_min=0 (or switch to a line/dot plot if magnifying small deltas).")

        # Bar rect inspection
        if tag == "rect" and kind == "bar-rect":
            total_bars += 1
            bx = parse_num(elem.attrib.get("x")) or 0.0
            by = parse_num(elem.attrib.get("y")) or 0.0
            bw = parse_num(elem.attrib.get("width")) or 0.0
            bh = parse_num(elem.attrib.get("height")) or 0.0
            if bw > 0 and bh > 0:
                bar_bboxes.append((bx, by, bx + bw, by + bh))
            st_raw = (props.get("stroke") or "none").strip().lower()
            if st_raw in ("none", "transparent"):
                borderless_bars += 1
            bf = base_fill or parse_color(props.get("fill"))
            if bf:
                bar_fills.add(bf)
                fam, _ = classify_color(bf, hex_to_family)
                if fam not in ("neutral", "off_palette"):
                    series_hues.add(fam)
            ht = elem.attrib.get("data-hatch", "").strip()
            if ht:
                bar_hatches.add(ht)

        # Line & marker inspection
        if tag == "g" and kind == "line-series":
            line_series_count += 1
            mk = elem.attrib.get("data-marker", "").strip()
            if mk:
                line_markers.add(mk)
            for ch in elem:
                cp = parse_style(ch)
                shx = parse_color(cp.get("stroke"))
                if shx:
                    fam, _ = classify_color(shx, hex_to_family)
                    if fam not in ("neutral", "off_palette"):
                        series_hues.add(fam)

        if tag == "g" and kind in ("markers", "scatter"):
            for ch in elem:
                ct = strip_ns(ch.tag)
                if ct == "circle":
                    cx = parse_num(ch.attrib.get("cx"))
                    cy = parse_num(ch.attrib.get("cy"))
                    if cx is not None and cy is not None:
                        marker_pts.append((cx, cy))
                elif ct == "rect":
                    rx = parse_num(ch.attrib.get("x"))
                    ry = parse_num(ch.attrib.get("y"))
                    rw = parse_num(ch.attrib.get("width")) or 0.0
                    rh = parse_num(ch.attrib.get("height")) or 0.0
                    if rx is not None and ry is not None:
                        marker_pts.append((rx + rw / 2.0, ry + rh / 2.0))

        # Legend bbox tracking
        if tag == "g" and kind == "legend":
            bb_str = elem.attrib.get("data-bbox", "")
            loc = elem.attrib.get("data-loc", "")
            nums = [float(v) for v in bb_str.split(",") if v.strip()]
            if len(nums) == 4:
                legend_bboxes.append((nums[0], nums[1], nums[2], nums[3], loc))

        # Text inspection
        if tag == "text":
            txt = "".join(elem.itertext()).strip()
            if not txt:
                continue
            total_texts += 1
            fs = parse_num(props.get("font-size")) or 9.0
            font_sizes.append(fs)
            fw = (props.get("font-weight") or "").lower()
            is_bold = fw in ("bold", "600", "700", "800", "900")
            if is_bold:
                bold_texts += 1
            ff = (props.get("font-family") or "").lower()
            is_serif = ("times" in ff or "serif" in ff or "palatino" in ff) and "sans-serif" not in ff
            if ff and not any(tok in ff for tok in ALLOWED_FONT_TOKENS):
                bad_fonts.add(ff)

            tx = parse_num(elem.attrib.get("x")) or 0.0
            ty = parse_num(elem.attrib.get("y")) or 0.0
            anch = (props.get("text-anchor") or "start").lower()
            tw = est_text_w(txt, fs=fs, bold=is_bold, serif=is_serif)
            if anch == "middle":
                ux0, ux1 = -tw / 2.0, tw / 2.0
            elif anch == "end":
                ux0, ux1 = -tw, 0.0
            else:
                ux0, ux1 = 0.0, tw
            uy0, uy1 = -fs * 0.80, fs * 0.20

            rot = parse_rotate(elem.attrib.get("transform", ""))
            ang_deg = 0.0
            if rot:
                ang_deg, rcx, rcy = rot
                rad = math.radians(ang_deg)
                ca, sa = math.cos(rad), math.sin(rad)
                corners = [
                    (rcx + (tx + px - rcx) * ca - (ty + py - rcy) * sa,
                     rcy + (tx + px - rcx) * sa + (ty + py - rcy) * ca)
                    for px in (ux0, ux1) for py in (uy0, uy1)
                ]
                bx0 = min(c[0] for c in corners)
                bx1 = max(c[0] for c in corners)
                by0 = min(c[1] for c in corners)
                by1 = max(c[1] for c in corners)
            else:
                bx0, bx1 = tx + ux0, tx + ux1
                by0, by1 = ty + uy0, ty + uy1

            text_items.append({
                "text": txt, "fs": fs, "kind": kind, "rot": ang_deg,
                "bbox": (bx0, by0, bx1, by1), "x": tx, "y": ty,
            })

    # -- Evaluate collected metrics --
    if off_palette:
        sample = ", ".join(f"{k} (x{v})" for k, v in sorted(off_palette.items(), key=lambda kv: -kv[1])[:5])
        add("error", "palette", "off-palette-color", f"Off-palette colors found outside cbatten.gpl: {sample}.",
            "Use authentic cbatten.gpl tokens (green_*, blue_*, yellow_*, orange_*, red_*, ctrl_blue, neutrals).")

    if bad_fonts:
        add("warning", "typography", "non-batten-font", f"Non-standard font family used: {', '.join(sorted(bad_fonts))}.",
            "Use font_mode='times' (Times New Roman, paper default) or 'helvetica' (Helvetica/Arial, slides).")

    min_fs = min(font_sizes) if font_sizes else None
    med_fs = statistics.median(font_sizes) if font_sizes else None
    fs_over_w = (med_fs / vb[2]) if (med_fs and vb) else None
    bold_ratio = (bold_texts / total_texts) if total_texts else 0.0

    if min_fs is not None:
        if min_fs < 7.0:
            add("error", "typography", "font-too-small", f"Minimum font size is {min_fs:.1f}px (< 7.0px unreadable in print).",
                "Keep all plot ticks/labels >= 7.5px (recommended 9.0-10.5px).")
        elif min_fs < 7.5:
            add("warning", "typography", "font-small", f"Minimum font size is {min_fs:.1f}px (target >= 7.5px).",
                "Bump small annotations to >= 8.0px.")

    if vb and med_fs and fs_over_w is not None:
        vw = vb[2]
        if vw > 820:
            add("warning", "density", "canvas-too-wide",
                f"Plot width is {vw:.0f}px (exceeds compact Batten print budget: <=420px single-col, <=740px double-col).",
                "Size plot directly to 340-400px (1-col) or 640-720px (2-col) so fonts match paper text.")
        if vw <= 480:
            if fs_over_w < 0.017:
                add("error", "typography", "font-scale-too-small",
                    f"Single-col print font scale too small: med_fs={med_fs:.1f}px on W={vw:.0f}px ({fs_over_w*100:.2f}%).",
                    "Use tick_fs>=9.0px, label_fs>=10.0px or compact width to 340-400px.")
            elif fs_over_w < 0.020:
                add("warning", "typography", "font-scale-borderline",
                    f"Single-col print font scale borderline: med_fs={med_fs:.1f}px on W={vw:.0f}px ({fs_over_w*100:.2f}%, target >=2.0%).",
                    "Bump ticks/labels slightly or tighten margins.")
        else:
            if fs_over_w < 0.0105:
                add("error", "typography", "font-scale-too-small",
                    f"Double-col print font scale too small: med_fs={med_fs:.1f}px on W={vw:.0f}px ({fs_over_w*100:.2f}%).",
                    "Use tick_fs>=9.0px, label_fs>=10.0px on W<=720px (target >=1.25%).")
            elif fs_over_w < 0.0122:
                add("warning", "typography", "font-scale-borderline",
                    f"Double-col print font scale borderline: med_fs={med_fs:.1f}px on W={vw:.0f}px ({fs_over_w*100:.2f}%, target >=1.25%).",
                    "Bump tick/axis font sizes to 9.5-10.5px.")

    if total_texts >= 6 and bold_ratio > 0.35:
        add("warning", "restraint", "over-bolded-text",
            f"{bold_ratio*100:.0f}% of plot labels are bold ({bold_texts}/{total_texts}); Batten plots keep ticks/axes regular weight.",
            "Keep ticks, legend entries, and axis labels regular weight (bold=False).")

    # Color Priority Ladder check (Green -> Blue -> Yellow -> Orange -> Red)
    if "red" in series_hues and "green" not in series_hues and len(series_hues) >= 2:
        add("warning", "palette", "color-priority-red-early",
            f"Series hues {sorted(series_hues)} use Red while skipping Priority 1 Green.",
            "Climb Batten Color Priority Ladder: Green -> Blue -> Yellow -> Orange -> Red (reserve Red for bottleneck/highlight).")

    # Crisp bar borders & grayscale print safety
    if total_bars > 0 and borderless_bars > 0:
        add("warning", "craft", "borderless-bars",
            f"{borderless_bars}/{total_bars} bars have stroke='none'.",
            "Add crisp 0.6-0.7px #000000 bar outlines so bars stay sharp in B&W print.")

    if len(bar_fills) >= 4 and len(bar_hatches) == 0 and len(series_hues) >= 3:
        add("warning", "accessibility", "bars-no-hatches",
            f"{len(bar_fills)} multi-hue bar fills have 0 hatch patterns (hard to distinguish in B&W print).",
            "Enable use_hatches=True or assign subtle hatches ('///', '...', 'xxx') to secondary series.")

    if line_series_count >= 3 and len(line_markers) <= 1:
        add("warning", "accessibility", "lines-no-distinct-markers",
            f"{line_series_count} line series share <=1 distinct marker shape (hard to distinguish in B&W print).",
            "Use marker='auto' so each line gets a distinct shape (circle, square, triangle, diamond).")

    # Legend vs. data occlusion check
    for (lx0, ly0, lx1, ly1, loc) in legend_bboxes:
        lb = (lx0, ly0, lx1, ly1)
        hit_bar = any(bbox_overlap(lb, bb, pad=1.0) for bb in bar_bboxes)
        hit_pt = any(lx0 - 1.5 <= px <= lx1 + 1.5 and ly0 - 1.5 <= py <= ly1 + 1.5 for px, py in marker_pts)
        if hit_bar or hit_pt:
            add("error", "overlap", "legend-occludes-data",
                f"Legend at '{loc}' ({lx0:.0f},{ly0:.0f}-{lx1:.0f},{ly1:.0f}) overlaps plotted data bars/markers.",
                "Move legend to frameless loc='top' above axes (increase margin_top) or choose an empty corner.")

    # Viewport clipping check on text
    if vb:
        vx0, vy0, vw, vh = vb
        vx1, vy1 = vx0 + vw, vy0 + vh
        clipped_txts = 0
        for ti in text_items:
            b = ti["bbox"]
            if b[0] < vx0 - 2.0 or b[1] < vy0 - 2.0 or b[2] > vx1 + 2.0 or b[3] > vy1 + 2.0:
                clipped_txts += 1
                if clipped_txts <= 4:
                    add("error", "clipping", "text-clipped",
                        f"Text '{ti['text'][:24]}' extends past SVG viewBox ({vx0:.0f},{vy0:.0f},{vw:.0f}x{vh:.0f}).",
                        "Save with auto_fit=True, pad=6 or increase margins.")

    # Text-on-text overlap check (handles angled ticks cleanly: angled parallel ticks share diagonal space,
    # so for two equally rotated ticks check anchor spacing instead of bloated axis-aligned envelopes!)
    overlaps = 0
    for i in range(len(text_items)):
        for j in range(i + 1, len(text_items)):
            a, b = text_items[i], text_items[j]
            # Parallel angled x-ticks: check perpendicular separation between parallel text baselines
            if abs(a["rot"]) > 15 and abs(a["rot"] - b["rot"]) < 2.0 and a["kind"] == "tick" and b["kind"] == "tick":
                dx = b["x"] - a["x"]
                dy = b["y"] - a["y"]
                rad = math.radians(a["rot"])
                perp = abs(-dx * math.sin(rad) + dy * math.cos(rad))
                if perp < min(a["fs"], b["fs"]) * 0.85:
                    overlaps += 1
                    if overlaps <= 5:
                        add("error", "overlap", "rotated-tick-overlap",
                            f"Rotated ticks '{a['text'][:16]}' and '{b['text'][:16]}' are too close (perp={perp:.1f}px).",
                            "Rotate ticks steeper (e.g. -45° or -90°), widen plot, or thin ticks.")
                continue
            # Skip rotated-vs-rotated orthogonal false envelope intersections unless centers are genuinely close
            if abs(a["rot"]) > 15 or abs(b["rot"]) > 15:
                pad_eff = 3.0
            else:
                pad_eff = 1.2
            if bbox_overlap(a["bbox"], b["bbox"], pad=pad_eff):
                overlaps += 1
                if overlaps <= 5:
                    add("error", "overlap", "text-overlap",
                        f"Labels '{a['text'][:20]}' ({a['kind']}) and '{b['text'][:20]}' ({b['kind']}) overlap near ({a['x']:.0f},{a['y']:.0f}).",
                        "Adjust label offsets, rotate x-ticks, or increase subplot spacing/margins.")

    err_cnt = sum(1 for it in issues if it["severity"] == "error")
    warn_cnt = sum(1 for it in issues if it["severity"] == "warning")
    return {
        "pass": err_cnt == 0,
        "errors": err_cnt,
        "warnings": warn_cnt,
        "issues": issues,
        "summary": {
            "viewBox": vb,
            "axes_count": axes_count,
            "text_count": total_texts,
            "min_fs": min_fs,
            "med_fs": med_fs,
            "fs_over_w_pct": round(fs_over_w * 100, 2) if fs_over_w else None,
            "bold_pct": round(bold_ratio * 100, 1),
            "series_hues": sorted(series_hues),
            "bar_count": total_bars,
            "hatch_count": len(bar_hatches),
            "line_series_count": line_series_count,
            "marker_shapes": sorted(line_markers),
        },
    }


def render_and_check_pixels(
    svg_path: str,
    png_path: str,
    thumb_path: Optional[str],
    scale: float,
    report: Dict[str, Any],
) -> None:
    cmd = ["node", RENDER_SCRIPT, svg_path, png_path, "--scale", str(scale), "--metrics"]
    if thumb_path:
        cmd.extend(["--thumb", thumb_path])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        report["issues"].append({
            "severity": "error", "category": "render", "code": "render-failed",
            "message": f"render_svg.mjs failed: {proc.stderr.strip() or proc.stdout.strip()}",
            "fix": "Run `npm install` inside cb-plot/scripts/ (or install Inkscape CLI).",
        })
        report["errors"] += 1
        report["pass"] = False
        return

    res = json.loads(proc.stdout)
    report["render"] = {k: v for k, v in res.items() if k != "metrics"}
    m = res.get("metrics")
    if not m or m.get("empty"):
        return
    report["pixel_metrics"] = m

    te = m.get("touches_edge", {})
    clipped_sides = [s for s, flag in te.items() if flag]
    if clipped_sides:
        report["issues"].append({
            "severity": "error", "category": "clipping", "code": "png-edge-clipped",
            "message": f"Rendered PNG ink touches canvas edge on: {', '.join(clipped_sides)}.",
            "fix": "Increase pad in BattenPlot.save(auto_fit=True, pad=6).",
        })
        report["errors"] += 1
        report["pass"] = False

    if m.get("bbox_area_ratio", 1.0) < 0.78:
        report["issues"].append({
            "severity": "warning", "category": "framing", "code": "loose-outer-margins",
            "message": f"Outer framing bbox_area_ratio={m['bbox_area_ratio']:.2f} (<0.78; excessive outer whitespace).",
            "fix": "Save with auto_fit=True, pad=6.",
        })
        report["warnings"] += 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Stage-1 deterministic auditor for cb-plot SVGs.")
    ap.add_argument("svg", help="Input SVG file path")
    ap.add_argument("--png", help="Render high-DPI PNG to this path and run pixel metrics")
    ap.add_argument("--thumb", help="Also render 1x print-scale thumbnail PNG to this path")
    ap.add_argument("--scale", type=float, default=2.0, help="PNG render zoom scale (default: 2.0)")
    ap.add_argument("--json", action="store_true", help="Emit full JSON report")
    args = ap.parse_args()

    if not os.path.exists(args.svg):
        print(f"Error: SVG not found: {args.svg}", file=sys.stderr)
        return 2

    report = audit_svg_plot(args.svg)
    if args.png:
        render_and_check_pixels(args.svg, args.png, args.thumb, args.scale, report)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        s = report["summary"]
        vb = s.get("viewBox")
        vb_txt = f"{vb[2]:.0f}x{vb[3]:.0f}px" if vb else "none"
        status = "PASS" if report["pass"] else "FAIL"
        print(
            f"[cb-plot Stage-1] {status} | errors={report['errors']} warnings={report['warnings']} | "
            f"canvas={vb_txt} axes={s.get('axes_count', 0)} texts={s.get('text_count', 0)} "
            f"medFs={s.get('med_fs')}px ({s.get('fs_over_w_pct')}%) bold={s.get('bold_pct')}%"
        )
        print(
            f"  Style: hues={s.get('series_hues')} bars={s.get('bar_count')} "
            f"hatches={s.get('hatch_count')} lines={s.get('line_series_count')} markers={s.get('marker_shapes')}"
        )
        if "pixel_metrics" in report:
            pm = report["pixel_metrics"]
            print(
                f"  Pixels: {pm['width']}x{pm['height']}px bboxFill={pm['bbox_area_ratio']*100:.1f}% "
                f"structInk={pm['struct_ink_ratio']*100:.1f}% margins={pm['margins_pct']}"
            )
        for it in report["issues"]:
            print(f"  - [{it['severity'].upper()}] {it['code']}: {it['message']}")
            print(f"      Fix: {it['fix']}")

    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
