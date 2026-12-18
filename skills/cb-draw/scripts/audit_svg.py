#!/usr/bin/env python3
"""
audit_svg.py — Stage 1 Deterministic SVG AST + Rendered PNG Auditor (V3 — Sleek Batten Style) for `cb-draw`.

Checks:
  1. XML well-formedness & Inkscape/vector hygiene (no <foreignObject>, no <filter>, no external URLs)
  2. viewBox & viewport clipping + compact print-scale canvas budget
  3. Authentic cbatten.gpl palette adherence + same-box hue pairing + V3 White-First restraint (anti-rainbow)
  4. Marker hygiene (markerUnits="userSpaceOnUse")
  5. Typography authenticity (Times New Roman / Helvetica / Arial / Consolas),
     absolute floor (>= 7.5px), relative print-scale ratio (med_fs / canvas_w),
     V3 over-bolding restraint (<=40% bold), box text overflow, sibling text collisions
  6. Leaf-box tightness (bloated hollow box detector) + V3 alignment-drift detector (0.6-2.5px near-misses)
     + stroke-weight & rounding restraint
  7. Rendered PNG dual pixel density (via render_svg.mjs --metrics):
     - bbox_area_ratio (tight framing)
     - struct_ink_ratio (dark strokes + glyphs ONLY, immune to pastel fills!)
     - struct_tile_occupancy (true structural coverage)
     - struct_dead_zone_inner (largest empty structural void — pastel-proof!)

Usage:
  python audit_svg.py <diagram.svg> [--png <diagram.png>] [--thumb <thumb.png>] [--scale 2] [--json]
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
from typing import Dict, List, Optional, Tuple, Any

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPT_DIR)
PALETTE_JSON = os.path.join(SKILL_DIR, "resources", "palette.json")
RENDER_SCRIPT = os.path.join(SCRIPT_DIR, "render_svg.mjs")

ALLOWED_FONT_TOKENS = (
    "times", "serif", "helvetica", "arial", "sans-serif", "liberation",
    "nimbus", "palatino", "book antiqua", "georgia", "consolas", "courier",
    "inconsolata", "monospace", "dejavu",
)

def load_palette() -> Tuple[Dict[str, str], Dict[str, str], set]:
    with open(PALETTE_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)
    hex_to_family: Dict[str, str] = {}
    hex_to_name: Dict[str, str] = {}
    for fam, tiers in data["families"].items():
        for tier, hx in tiers.items():
            hx = hx.lower()
            hex_to_family[hx] = fam
            hex_to_name[hx] = f"{fam}_{tier}"
    for name, info in data.get("muted_corpus_siblings", {}).items():
        hx = info["hex"].lower()
        hex_to_family[hx] = info["family"]
        hex_to_name[hx] = name
    hex_to_family[data["control_wire_blue"].lower()] = "blue"
    hex_to_name[data["control_wire_blue"].lower()] = "ctrl_blue"
    hex_to_family["#4588d6"] = "blue"
    hex_to_name["#4588d6"] = "ctrl_blue"
    hex_to_family["#1b75bc"] = "blue"
    hex_to_name["#1b75bc"] = "ctrl_blue_deep"
    for fam, hx in data.get("stage_bands", {}).items():
        hx = hx.lower()
        hex_to_family[hx] = "neutral" if fam in ("gray", "white") else fam
        hex_to_name[hx] = f"band_{fam}"
    for name, hx in data.get("neutrals", {}).items():
        hx = hx.lower()
        hex_to_family[hx] = "neutral"
        hex_to_name[hx] = name
    banned_tier_b = {hx.lower() for hx in data.get("diagram_banned_tier_b", ["#9be3f5", "#fce94f", "#f5cd9e", "#f6a79d"])}
    return hex_to_family, hex_to_name, banned_tier_b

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
    m = re.match(r"^([+-]?\d*\.?\d+)", s.strip())
    return float(m.group(1)) if m else None

def parse_style(elem: ET.Element) -> Dict[str, str]:
    props: Dict[str, str] = {}
    for k in ("fill", "stroke", "stroke-width", "stroke-dasharray", "font-family",
              "font-size", "font-weight", "text-anchor", "marker-end", "marker-start"):
        if k in elem.attrib:
            props[k] = elem.attrib[k].strip()
    for part in elem.attrib.get("style", "").split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            props[k.strip().lower()] = v.strip()
    return props

def strip_ns(tag: str) -> str:
    return tag.split("}")[-1] if "}" in tag else tag

def est_text_w(text: str, fs: float, bold: bool = False, serif: bool = False) -> float:
    narrow = set("ilIjtf1!|.,:;`'()[] /")
    wide = set("mwMW@#%&QOGD")
    w = 0.0
    for ch in text:
        if ord(ch) > 0x2E80: w += 1.00
        elif ch in narrow: w += 0.31 if serif else 0.34
        elif ch in wide: w += 0.74 if serif else 0.78
        elif ch.isupper(): w += 0.62 if serif else 0.66
        else: w += 0.48 if serif else 0.53
    return w * fs * (1.06 if bold else 1.0)

def bbox_overlap(a: Tuple[float, float, float, float], b: Tuple[float, float, float, float], pad: float = 0.0) -> bool:
    return (a[0] + pad < b[2] and b[0] + pad < a[2] and a[1] + pad < b[3] and b[1] + pad < a[3])

def audit_svg(svg_path: str, png_path: Optional[str] = None, scale: float = 2.0,
              thumb_path: Optional[str] = None) -> Dict[str, Any]:
    findings: List[Dict[str, Any]] = []
    def add(severity: str, check: str, code: str, message: str, repair: str = ""):
        findings.append({"severity": severity, "check": check, "code": code, "message": message, "repair": repair})

    hex_to_family, _, banned_tier_b = load_palette()

    try:
        with open(svg_path, "r", encoding="utf-8") as f:
            raw_xml = f.read()
        root = ET.fromstring(raw_xml)
    except Exception as e:
        add("error", "xml", "malformed-xml", f"SVG failed XML parsing: {e}", "Fix unescaped &, <, > or mismatched XML tags.")
        return {"file": svg_path, "png": None, "pass": False, "errors": 1, "warnings": 0, "findings": findings, "ast_stats": {}, "pixel_metrics": {}}

    # 1. ViewBox check
    vb_str = root.attrib.get("viewBox")
    vb = None
    if not vb_str:
        add("error", "viewbox", "missing-viewbox", "Root <svg> is missing viewBox.", 'Add explicit viewBox="0 0 W H".')
    else:
        nums = [float(x) for x in re.split(r"[\s,]+", vb_str.strip()) if x]
        if len(nums) == 4 and nums[2] > 0 and nums[3] > 0:
            vb = tuple(nums)
        else:
            add("error", "viewbox", "invalid-viewbox", f"Invalid viewBox='{vb_str}'.", "Use four numbers: minX minY width height.")

    # 2. Vector hygiene & AST inventory
    solid_rects: List[Dict[str, Any]] = []
    embedded_shapes: List[Tuple[float, float]] = []
    text_items: List[Dict[str, Any]] = []
    all_fss: List[float] = []
    off_palette_hexes: Dict[str, int] = {}
    banned_tier_b_hits: Dict[str, int] = {}
    non_authentic_fonts: set = set()
    total_rects = 0
    rounded_rects = 0
    grid_total = 0
    grid_snapped = 0
    min_fs = 999.0
    rotated_texts = 0
    bold_text_count = 0
    colored_text_count = 0
    chromatic_fill_hues: set = set()

    def walk(elem: ET.Element, in_defs: bool = False, tx: float = 0.0, ty: float = 0.0, has_rotate: bool = False, parent_kind: str = ""):
        nonlocal total_rects, rounded_rects, grid_total, grid_snapped, min_fs, rotated_texts
        nonlocal bold_text_count, colored_text_count
        tag = strip_ns(elem.tag)
        cur_kind = elem.attrib.get("data-kind", parent_kind)
        if tag == "defs":
            in_defs = True
        if tag == "foreignObject":
            add("error", "hygiene", "forbidden-foreignobject", "<foreignObject> breaks Inkscape editability and resvg rendering.", "Replace with native SVG <rect> and <text>.")
            return
        if tag == "filter":
            add("error", "hygiene", "forbidden-filter", "<filter> (drop shadow/blur) violates Batten's flat vector style.", "Remove <filter> and use crisp 0.9-1.4px borders.")
            return
        if tag == "marker" and in_defs:
            if elem.attrib.get("markerUnits") != "userSpaceOnUse":
                add("error", "markers", "missing-marker-units", f"Marker '{elem.attrib.get('id','')}' lacks markerUnits='userSpaceOnUse'.", 'Add markerUnits="userSpaceOnUse" so thick strokes do not bloat arrowheads.')
            return

        for ak, av in elem.attrib.items():
            if ak.endswith("href") or ak == "src":
                if av.strip().startswith(("http://", "https://")):
                    add("error", "hygiene", "external-url", f"External URL reference '{av}' is not self-contained.", "Remove external URLs; keep SVGs 100% offline/self-contained.")

        tf = elem.attrib.get("transform", "")
        if "rotate(" in tf:
            has_rotate = True
        m_tr = re.search(r"translate\(\s*([+-]?\d*\.?\d+)(?:[\s,]+([+-]?\d*\.?\d+))?\s*\)", tf)
        if m_tr:
            tx += float(m_tr.group(1))
            ty += float(m_tr.group(2) or 0.0)

        props = parse_style(elem)
        el_id = elem.attrib.get("id", "")
        is_bg_rect = (el_id == "canvas-bg") or (
            tag == "rect" and vb is not None and
            abs((parse_num(elem.attrib.get("width")) or 0) - vb[2]) < 2 and
            abs((parse_num(elem.attrib.get("height")) or 0) - vb[3]) < 2
        )

        # Palette & color pairing checks
        if not in_defs and tag in ("rect", "path", "polygon", "polyline", "circle", "ellipse", "line", "text"):
            fc = parse_color(props.get("fill"))
            sc = parse_color(props.get("stroke"))
            f_fam, s_fam = None, None
            if fc:
                f_fam, _ = classify_color(fc, hex_to_family)
                if f_fam == "off_palette":
                    off_palette_hexes[fc] = off_palette_hexes.get(fc, 0) + 1
                if tag in ("rect", "polygon", "circle", "ellipse") and not is_bg_rect and fc in banned_tier_b:
                    banned_tier_b_hits[fc] = banned_tier_b_hits.get(fc, 0) + 1
            if sc:
                s_fam, _ = classify_color(sc, hex_to_family)
                if s_fam == "off_palette":
                    off_palette_hexes[sc] = off_palette_hexes.get(sc, 0) + 1
            if tag in ("rect", "polygon", "circle") and f_fam and s_fam:
                if f_fam not in ("neutral", "off_palette") and s_fam not in ("neutral", "off_palette") and f_fam != s_fam:
                    add("error", "palette", "hue-pair-mismatch",
                        f"<{tag}> mixes {f_fam} fill ({fc}) with {s_fam} stroke ({sc}).",
                        "Pair Tier A/B fill with Tier D stroke from the SAME cbatten.gpl hue family (or neutral black stroke).")
            if tag in ("rect", "polygon", "circle") and not is_bg_rect and f_fam and f_fam not in ("neutral", "off_palette"):
                chromatic_fill_hues.add(f_fam)

        # Geometry collection
        if not in_defs and tag == "rect" and not is_bg_rect:
            rx_val = parse_num(elem.attrib.get("rx")) or parse_num(elem.attrib.get("ry")) or 0.0
            x = parse_num(elem.attrib.get("x"))
            y = parse_num(elem.attrib.get("y"))
            w = parse_num(elem.attrib.get("width"))
            h = parse_num(elem.attrib.get("height"))
            if x is not None and y is not None and w is not None and h is not None and w > 4 and h > 4:
                x += tx; y += ty
                sc = props.get("stroke", "none")
                da = props.get("stroke-dasharray", "none")
                sw_val = parse_num(props.get("stroke-width")) or 1.0
                fc_hex = parse_color(props.get("fill"))
                fill_fam = classify_color(fc_hex, hex_to_family)[0] if fc_hex else "neutral"
                is_mask = (fc_hex == "#ffffff" and sc in ("none", "", None))
                if not is_mask and sc not in ("none", "", None):
                    total_rects += 1
                    if rx_val > 0.5:
                        rounded_rects += 1
                    for coord in (x, y, w, h):
                        grid_total += 1
                        if abs(coord - round(coord / 2.0) * 2.0) <= 0.55:
                            grid_snapped += 1
                    solid_rects.append({
                        "x": x, "y": y, "w": w, "h": h,
                        "bbox": (x, y, x + w, y + h),
                        "dashed": (da not in ("none", "", None)),
                        "area": w * h,
                        "rx": rx_val,
                        "sw": sw_val,
                        "kind": cur_kind,
                        "fill_fam": fill_fam,
                        "fill_hex": fc_hex or "none",
                        "stroke_hex": parse_color(sc) or "none",
                        "stroke_fam": classify_color(parse_color(sc), hex_to_family)[0] if parse_color(sc) else "neutral",
                    })

        elif not in_defs and tag == "circle":
            cx_c = parse_num(elem.attrib.get("cx"))
            cy_c = parse_num(elem.attrib.get("cy"))
            r_c = parse_num(elem.attrib.get("r")) or 0.0
            if cx_c is not None and cy_c is not None and r_c >= 4.5:
                embedded_shapes.append((cx_c + tx, cy_c + ty))

        elif not in_defs and tag == "text":
            txt = "".join(elem.itertext()).strip()
            fs = parse_num(props.get("font-size")) or 11.0
            ff_raw = props.get("font-family", "").lower()
            if ff_raw and not any(tok in ff_raw for tok in ALLOWED_FONT_TOKENS):
                non_authentic_fonts.add(ff_raw[:40])
            is_serif = ("times" in ff_raw or "palatino" in ff_raw or "georgia" in ff_raw or "serif" in ff_raw) and ("sans-serif" not in ff_raw)
            if txt:
                min_fs = min(min_fs, fs)
                all_fss.append(fs)
                is_bold = props.get("font-weight", "") in ("bold", "600", "700")
                if is_bold:
                    bold_text_count += 1
                tc_hex = parse_color(props.get("fill"))
                if tc_hex and not is_grayscale(tc_hex):
                    colored_text_count += 1
                if has_rotate:
                    rotated_texts += 1
                else:
                    x = (parse_num(elem.attrib.get("x")) or 0.0) + tx
                    y = (parse_num(elem.attrib.get("y")) or 0.0) + ty
                    anc = props.get("text-anchor", "start")
                    tw = est_text_w(txt, fs, bold=is_bold, serif=is_serif)
                    if anc == "middle":
                        bx0, bx1 = x - tw / 2.0, x + tw / 2.0
                    elif anc == "end":
                        bx0, bx1 = x - tw, x
                    else:
                        bx0, bx1 = x, x + tw
                    # Track exact cumulative <tspan dy="..."> shifts so subscripts/superscripts are measured accurately!
                    cur_dy = 0.0
                    max_sub_bot = 0.0
                    min_sup_top = 0.0
                    has_sub = False
                    has_sup = False
                    has_upper = any(c.isupper() or c.isdigit() for c in txt)
                    has_asc = has_upper or any(c in "bdfhkltΣΠ∫()[]" for c in txt)
                    has_desc = any(c in "gjpqy" for c in txt)
                    for ch in elem:
                        if strip_ns(ch.tag) == "tspan":
                            ch_dy = parse_num(ch.attrib.get("dy")) or 0.0
                            cur_dy += ch_dy
                            ch_fs = parse_num(ch.attrib.get("font-size")) or fs
                            ch_txt = "".join(ch.itertext())
                            if cur_dy > 0.35:
                                has_sub = True
                                ch_desc = 0.18 * ch_fs if any(c in "gjpqy" for c in ch_txt) else 0.02 * ch_fs
                                max_sub_bot = max(max_sub_bot, cur_dy + ch_desc)
                            elif cur_dy < -0.35:
                                has_sup = True
                                min_sup_top = min(min_sup_top, cur_dy - 0.68 * ch_fs)
                    # Visual ink top & bottom relative to SVG text baseline y
                    base_asc = (0.68 if has_upper else (0.58 if has_asc else 0.45)) * fs
                    base_desc = (0.20 if has_desc else 0.02) * fs
                    vis_top = y + min(-base_asc, min_sup_top)
                    vis_bot = y + max(base_desc, max_sub_bot)
                    by0, by1 = y - fs * 0.78, y + max(fs * 0.22, max_sub_bot)
                    text_items.append({
                        "text": txt, "fs": fs, "x": x, "y": y, "anchor": anc,
                        "bbox": (bx0, by0, bx1, by1), "w": tw,
                        "vis_top": vis_top, "vis_bot": vis_bot,
                        "has_sub": has_sub, "has_sup": has_sup,
                    })

        for child in elem:
            walk(child, in_defs=in_defs, tx=tx, ty=ty, has_rotate=has_rotate, parent_kind=cur_kind)

    walk(root)

    # Off-palette findings
    if off_palette_hexes:
        top = ", ".join(f"{k} ({v}x)" for k, v in sorted(off_palette_hexes.items(), key=lambda kv: -kv[1])[:6])
        add("error", "palette", "off-palette-color",
            f"Found off-palette colors outside cbatten.gpl + muted corpus siblings + grayscale: {top}.",
            "Replace with authentic cbatten.gpl Tier A/D swatches, Green B (#ccf59f) for regs, or authentic muted Step-2 siblings (#bee3a9, #b7cee9, #f7f3cc, #decd87).")

    # V4 Authentic Batten Guard: Blue B (#9be3f5), Yellow B (#fce94f), Orange B (#f5cd9e), Red B (#f6a79d) appear 0/93 in authentic SVGs!
    if banned_tier_b_hits:
        top = ", ".join(f"{k} ({v}x)" for k, v in sorted(banned_tier_b_hits.items(), key=lambda kv: -kv[1]))
        add("error", "palette", "banned-saturated-tier-b-fill",
            f"Found saturated Tier-B block fills rarely/never used in authentic Prof. Batten diagrams (0/93 SVGs): {top}.",
            "Use Tier A + sturdy Tier D borders (1.05-1.25px) for normal blocks, Green B (#ccf59f) for narrow clocked regs, or muted Step-2 siblings (#bee3a9, #b7cee9, #decd87) for nested children. Reserve Blue/Yellow/Orange/Red Tier B for cb-plot charts.")

    # Authentic font family check
    if non_authentic_fonts:
        add("warning", "typography", "non-authentic-font",
            f"Non-Batten font family detected: {', '.join(sorted(non_authentic_fonts))}.",
            "Use font_mode='times' (Times New Roman, default for papers) or font_mode='helvetica' (Helvetica/Arial, default for slides/SoCs).")

    # Font size floor & relative print-scale check
    med_fs = statistics.median(all_fss) if all_fss else None
    fs_over_w = (med_fs / vb[2]) if (med_fs and vb and vb[2] > 0) else None
    if all_fss and min_fs < 7.5:
        add("error", "typography", "font-too-small",
            f"Smallest font size is {min_fs:.1f}px (below 7.5px print legibility floor).",
            "Increase label font size to >= 8.5px and tighten canvas rather than shrinking text.")

    if vb and med_fs and fs_over_w is not None:
        vw = vb[2]
        if vw > 820:
            add("warning", "density", "canvas-too-wide",
                f"Canvas width is {vw:.0f}px (exceeds compact Batten print budget: <=460px single-col, <=760px double-col).",
                "Compact module dimensions and horizontal gaps so the figure sits at true print scale and fonts read large.")
        if vw <= 520:
            pt_3p5 = med_fs * (252.0 / vw)
            if fs_over_w < 0.0165:
                add("error", "typography", "font-scale-too-small",
                    f"Relative font size is too small for single-col/portrait canvas: med_fs={med_fs:.1f}px on W={vw:.0f}px ({fs_over_w*100:.2f}%, only {pt_3p5:.1f}pt at 3.5in).",
                    "Increase labels to 10.5-13px and/or compact canvas width so med_fs/W >= 2.1%.")
            elif fs_over_w < 0.020:
                add("warning", "typography", "font-scale-borderline",
                    f"Relative font size is slightly small: med_fs={med_fs:.1f}px on W={vw:.0f}px ({fs_over_w*100:.2f}%, {pt_3p5:.1f}pt at 3.5in; target >=2.1%).",
                    "Bump box labels to 11.5-13px or trim excess horizontal width.")
        else:
            pt_7 = med_fs * (504.0 / vw)
            if fs_over_w < 0.0115:
                add("error", "typography", "font-scale-too-small",
                    f"Relative font size is too small for wide canvas: med_fs={med_fs:.1f}px on W={vw:.0f}px ({fs_over_w*100:.2f}%, only {pt_7:.1f}pt at 7in).",
                    "Shrink canvas width to <=740px and use 10.5-13px labels so med_fs/W >= 1.40%.")
            elif fs_over_w < 0.0135:
                add("warning", "typography", "font-scale-borderline",
                    f"Relative font size is slightly small on wide canvas: med_fs={med_fs:.1f}px on W={vw:.0f}px ({fs_over_w*100:.2f}%, {pt_7:.1f}pt at 7in; target >=1.40%).",
                    "Tighten inter-column gaps or enlarge labels to 11-13px.")

    # Identify leaf boxes vs outer containers + V4 Container-vs-Child Contrast Audit!
    containers = set()
    parent_to_children: Dict[int, List[int]] = {}
    for i, r1 in enumerate(solid_rects):
        for j, r2 in enumerate(solid_rects):
            if i != j and r1["area"] > r2["area"] * 1.35:
                if (r1["x"] <= r2["x"] + 1 and r1["y"] <= r2["y"] + 1 and
                        r1["x"] + r1["w"] >= r2["x"] + r2["w"] - 1 and
                        r1["y"] + r1["h"] >= r2["y"] + r2["h"] - 1):
                    containers.add(i)
                    parent_to_children.setdefault(i, []).append(j)

    inverted_containers: List[str] = []
    same_shade_nests: List[str] = []
    for p_idx, ch_idxs in parent_to_children.items():
        pr = solid_rects[p_idx]
        p_hex = pr["fill_hex"]
        if p_hex in ("none", "#ffffff"):
            continue  # White / transparent containers are always lighter than or equal to children!
        big_white_children = [solid_rects[c] for c in ch_idxs if solid_rects[c]["fill_hex"] == "#ffffff" and solid_rects[c]["w"] >= 44 and solid_rects[c]["h"] >= 18]
        total_child_area = sum(solid_rects[c]["area"] for c in ch_idxs)
        if big_white_children and (total_child_area / max(1.0, pr["area"])) < 0.72:
            inverted_containers.append(f"container {pr['w']:.0f}x{pr['h']:.0f}px ({p_hex}) around {len(big_white_children)} white card(s)")
        same_col_children = [solid_rects[c] for c in ch_idxs if solid_rects[c]["fill_hex"] == p_hex and pr["fill_fam"] != "neutral"]
        if same_col_children:
            same_shade_nests.append(f"{p_hex} container & {len(same_col_children)} child(ren)")

    if inverted_containers:
        add("error", "palette", "inverted-container-contrast",
            f"Tinted background container looks darker than loose white child blocks: {'; '.join(inverted_containers[:3])}.",
            "Keep outer structural container pure #ffffff white (with optional Tier D frame border) and color the inner blocks in Tier A + Tier D, OR step nested children darker using muted Step-2 fills (#bee3a9, #b7cee9, #decd87).")
    if same_shade_nests:
        add("warning", "palette", "same-shade-nesting",
            f"Nested child block shares exact same chromatic fill as its tinted parent container: {'; '.join(same_shade_nests[:3])}.",
            "Give parent white (or Tier A) and step nested children to muted Step-2 (#bee3a9, #b7cee9, #decd87) or a contrasting Tier A hue.")

    leaf_rects = [r for i, r in enumerate(solid_rects) if i not in containers]
    solid_leaf_rects = [r for r in leaf_rects if not r["dashed"]]

    # Match text items to leaf boxes for horizontal overflow, vertical clearance/centering, AND bloated-box checks
    overflow_count = 0
    v_cramp_issues: List[str] = []
    v_offcenter_issues: List[str] = []
    box_to_texts: Dict[int, List[Dict[str, Any]]] = {i: [] for i in range(len(leaf_rects))}
    for ti in text_items:
        cx = (ti["bbox"][0] + ti["bbox"][2]) / 2.0
        cy = (ti["bbox"][1] + ti["bbox"][3]) / 2.0
        owner_idx = None
        for idx, r in enumerate(leaf_rects):
            if r["x"] <= cx <= r["x"] + r["w"] and r["y"] <= cy <= r["y"] + r["h"]:
                if owner_idx is None or r["area"] < leaf_rects[owner_idx]["area"]:
                    owner_idx = idx
        if owner_idx is not None:
            box_to_texts[owner_idx].append(ti)
            owner = leaf_rects[owner_idx]
            usable = owner["w"] - 4.0
            if ti["w"] > usable + 3.5:
                overflow_count += 1
                if overflow_count <= 5:
                    add("error", "typography", "text-overflows-box",
                        f"Label '{ti['text'][:28]}' (est {ti['w']:.0f}px) exceeds box width {owner['w']:.0f}px.",
                        "Widen the box slightly, split into 2 lines, or shorten the label.")

    # Vertical inner-border clearance & optical centering check for text inside leaf boxes
    # (Catches subscripts/descenders crowding the bottom border of tight chips & micro-token cells!)
    for idx, r in enumerate(leaf_rects):
        inside = box_to_texts[idx]
        if not inside:
            continue
        inner_top = r["y"] + r["sw"] / 2.0
        inner_bot = r["y"] + r["h"] - r["sw"] / 2.0
        top_clr = min(t["vis_top"] for t in inside) - inner_top
        bot_clr = inner_bot - max(t["vis_bot"] for t in inside)
        sample = "/".join(t["text"] for t in inside)[:24]
        if top_clr < 0.85 or bot_clr < 0.85:
            v_cramp_issues.append(f"'{sample}' (top={top_clr:.1f}px, bot={bot_clr:.1f}px in h={r['h']:.1f}px)")
        elif len(inside) == 1 and r["h"] <= 28.0:
            # Single-line label inside tight box/badge/micro-token: catch visibly cramped or asymmetric vertical padding
            if min(top_clr, bot_clr) < 1.35:
                v_cramp_issues.append(f"'{sample}' (top={top_clr:.1f}px, bot={bot_clr:.1f}px in h={r['h']:.1f}px)")
            elif abs(top_clr - bot_clr) > 2.2 and min(top_clr, bot_clr) < 2.1:
                v_offcenter_issues.append(f"'{sample}' (top={top_clr:.1f}px vs bot={bot_clr:.1f}px in h={r['h']:.1f}px)")

    if v_cramp_issues:
        add("error", "typography", "text-vertical-cramped",
            f"{len(v_cramp_issues)} box label(s) sit too close to top/bottom borders (subscripts/descenders grazing border): {'; '.join(v_cramp_issues[:4])}.",
            "Increase box/cell height (e.g. micro_tokens cell_h >= 12.5px) and ensure math_text optical centering lifts subscripted labels cleanly.")
    if v_offcenter_issues:
        add("warning", "typography", "text-vertical-offcenter",
            f"{len(v_offcenter_issues)} tight box label(s) are noticeably off-center vertically: {'; '.join(v_offcenter_issues[:4])}.",
            "Adjust vertical baseline offset or use updated math_text optical centering for subscripted/superscripted labels.")

    # Leaf-box verbosity & prose-in-block linter (prevents 4-5 line text-card bloat!)
    PROSE_VERB_RE = re.compile(
        r"\b(drives|mixes|writes|reads|computes|unpacks|packs|checks|handles|"
        r"manages|updates|sends|receives|tracks|combines|eliminates|supports)\b",
        re.IGNORECASE,
    )
    CODE_SYNTAX_RE = re.compile(r"(<<=|@=|&=|\|=|\bLOC\b)")
    verbose_severe: List[str] = []
    verbose_dense: List[str] = []
    prose_boxes: List[str] = []
    max_box_lines = 0
    for idx, r in enumerate(leaf_rects):
        if r["dashed"] or r.get("kind") in ("listcard", "table"):
            continue
        # Exclude frames that embed graph nodes (<circle r>=4.5>) such as PBQP reduction panels
        emb_cnt = sum(1 for (sx, sy) in embedded_shapes if r["x"] <= sx <= r["x"] + r["w"] and r["y"] <= sy <= r["y"] + r["h"])
        if emb_cnt >= 1:
            continue
        inside = box_to_texts[idx]
        if not inside:
            continue
        # Group text items on the same horizontal baseline (within 3px) as 1 logical line
        ys_sorted = sorted(t["y"] for t in inside)
        n_lines = 1
        prev_y = ys_sorted[0]
        for yv in ys_sorted[1:]:
            if yv - prev_y > 3.0:
                n_lines += 1
                prev_y = yv
        max_box_lines = max(max_box_lines, n_lines)
        joined = " ".join(t["text"] for t in inside)
        n_words = len(joined.split())
        n_chars = sum(len(t["text"]) for t in inside)
        sample = inside[0]["text"][:26]

        if (n_lines >= 4 and n_chars >= 40) or n_lines >= 5 or (n_words >= 12 and n_chars >= 65):
            verbose_severe.append(f"'{sample}' ({n_lines}L, {n_words}w, {n_chars}ch)")
        elif (n_lines == 3 and n_chars >= 48) or (n_words >= 9 and n_chars >= 48):
            verbose_dense.append(f"'{sample}' ({n_lines}L, {n_words}w, {n_chars}ch)")

        has_semi = ";" in joined
        has_code = bool(CODE_SYNTAX_RE.search(joined))
        has_verb = bool(PROSE_VERB_RE.search(joined)) and (n_lines >= 3 or n_chars >= 38)
        if has_semi or has_code or has_verb:
            reasons = []
            if has_semi:
                reasons.append("semicolon")
            if has_code:
                reasons.append("RTL/LOC syntax")
            if has_verb:
                reasons.append("prose verb")
            prose_boxes.append(f"'{sample}' ({', '.join(reasons)})")

    if len(verbose_severe) >= 2:
        add("error", "typography", "verbose-leaf-boxes",
            f"Found {len(verbose_severe)} verbose text-card leaf boxes (authentic Batten leaf blocks use 1-2 terse lines, <=4-6 words): {'; '.join(verbose_severe[:4])}.",
            "Trim leaf boxes to 1-2 terse lines (block name + optional compact spec like '16x32b'); move signal names onto wires, draw structure with primitives (register/mux/alu/array_box), and leave prose explanations in the caption.")
    elif len(verbose_severe) == 1:
        add("warning", "typography", "verbose-leaf-box",
            f"Found 1 verbose text-card leaf box: {verbose_severe[0]}.",
            "Trim to 1-2 terse lines; move details to wire labels, hardware primitives, or the figure caption.")
    elif verbose_dense:
        add("warning", "typography", "dense-leaf-box",
            f"Found {len(verbose_dense)} wordy leaf box(es): {'; '.join(verbose_dense[:4])}.",
            "Prefer concise 1-2 line technical tokens (<=4-6 words) inside leaf boxes.")

    if prose_boxes:
        add("warning", "typography", "prose-in-block",
            f"Detected prose/code syntax inside {len(prose_boxes)} leaf box(es): {'; '.join(prose_boxes[:4])}.",
            "Avoid sentences, semicolons, LOC counts, or RTL operators (<<=, @=, &=) inside diagram blocks; encode structure visually and put details in captions/prose.")

    # Bloated hollow leaf-box check (ignores spanning slim bars h<=32 or w<=32, and structured listcards/tables/arrays)
    box_fill_ratios: List[float] = []
    bloated_boxes: List[str] = []
    for idx, r in enumerate(leaf_rects):
        if r["h"] <= 32 or r["w"] <= 32:
            continue  # slim spanning crossbars, pipeline stages, or bitstruct rails
        if r.get("kind") in ("listcard", "table", "array"):
            continue
        emb_cnt = sum(1 for (sx, sy) in embedded_shapes if r["x"] <= sx <= r["x"] + r["w"] and r["y"] <= sy <= r["y"] + r["h"])
        if emb_cnt >= 1:
            continue
        inside = box_to_texts[idx]
        if not inside:
            continue  # unlabeled register/queue cell
        tx0 = min(t["bbox"][0] for t in inside)
        tx1 = max(t["bbox"][2] for t in inside)
        ty0 = min(t["bbox"][1] for t in inside)
        ty1 = max(t["bbox"][3] for t in inside)
        tw = max(1.0, tx1 - tx0)
        th = max(1.0, ty1 - ty0)
        fill_ratio = (tw * th) / max(1.0, r["area"])
        pad_x = (r["w"] - tw) / 2.0
        pad_y = (r["h"] - th) / 2.0
        box_fill_ratios.append(fill_ratio)
        # Bloated: tiny text inside giant hollow rectangle!
        if (fill_ratio < 0.16 and (pad_x > 26.0 or pad_y > 18.0)) or (fill_ratio < 0.11 and r["area"] > 3600):
            sample_lbl = " / ".join(t["text"] for t in inside)[:28]
            bloated_boxes.append(f"'{sample_lbl}' ({r['w']:.0f}x{r['h']:.0f}px, textFill={fill_ratio*100:.0f}%, pad={pad_x:.0f}x{pad_y:.0f}px)")

    med_box_fill = statistics.median(box_fill_ratios) if box_fill_ratios else None
    if len(bloated_boxes) >= 2:
        add("error", "density", "bloated-hollow-boxes",
            f"Found {len(bloated_boxes)} bloated hollow leaf boxes with excessive interior empty space: {'; '.join(bloated_boxes[:4])}.",
            "Shrink boxes tightly around text using auto_box(pad_x=8, pad_y=5) or pack internal sub-blocks/ports inside them.")
    elif len(bloated_boxes) == 1:
        add("warning", "density", "bloated-hollow-box",
            f"Found 1 oversized hollow leaf box: {bloated_boxes[0]}.",
            "Tighten box padding to ~6-12px around its label (authentic Batten boxes hug their text).")
    elif med_box_fill is not None and len(box_fill_ratios) >= 4 and med_box_fill < 0.21:
        add("warning", "density", "loose-box-padding",
            f"Median leaf-box text fill is only {med_box_fill*100:.0f}% (authentic Batten corpus median is 40%).",
            "Tighten leaf box dimensions (pad_x=6-12px, pad_y=4-8px) or increase label font size.")

    # Sibling text-on-text overlap
    text_overlaps = 0
    for i in range(len(text_items)):
        for j in range(i + 1, len(text_items)):
            a, b = text_items[i], text_items[j]
            if bbox_overlap(a["bbox"], b["bbox"], pad=1.5):
                text_overlaps += 1
                if text_overlaps <= 5:
                    add("error", "overlap", "text-overlap",
                        f"Labels '{a['text'][:20]}' and '{b['text'][:20]}' overlap near ({a['x']:.0f},{a['y']:.0f}).",
                        "Separate labels onto distinct baselines or offset horizontally/vertically.")

    # Grid snapping heuristic (2px integer paper grid)
    grid_ratio = (grid_snapped / grid_total) if grid_total > 0 else 1.0
    if grid_total >= 12 and grid_ratio < 0.65:
        add("warning", "grid", "off-grid-geometry",
            f"Only {grid_ratio*100:.0f}% of rectangle coordinates align to an even 2px grid.",
            "Align sibling module edges on clean integer/2px tracks for crisp visual rhythm.")

    # Accidental slanted wire segments + authentic Batten black-default arrow color check
    slanted_wires = 0
    total_arrows = 0
    colored_arrows = 0
    colored_arrow_hues: set = set()
    for elem in root.iter():
        tag_s = strip_ns(elem.tag)
        if tag_s in ("path", "line", "polyline"):
            p = parse_style(elem)
            me = elem.attrib.get("marker-end", "") or p.get("marker-end", "")
            ms = elem.attrib.get("marker-start", "") or p.get("marker-start", "")
            if "url(" in me or "url(" in ms:
                total_arrows += 1
                shx = parse_color(p.get("stroke"))
                if shx:
                    sfam, _ = classify_color(shx, hex_to_family)
                    if sfam not in ("neutral", "off_palette"):
                        colored_arrows += 1
                        colored_arrow_hues.add(sfam)
        if tag_s == "path":
            p = parse_style(elem)
            if p.get("fill") == "none" and p.get("stroke") not in (None, "none"):
                d = elem.attrib.get("d", "")
                pts = re.findall(r"[ML]\s*([+-]?\d*\.?\d+)[\s,]+([+-]?\d*\.?\d+)", d)
                for k in range(len(pts) - 1):
                    dx = abs(float(pts[k+1][0]) - float(pts[k][0]))
                    dy = abs(float(pts[k+1][1]) - float(pts[k][1]))
                    if dx > 1.5 and dy > 1.5:
                        ang = math.degrees(math.atan2(min(dx, dy), max(dx, dy)))
                        if 1.0 <= ang <= 18.0:
                            slanted_wires += 1
    if slanted_wires > 0:
        add("warning", "routing", "slanted-wire",
            f"Detected {slanted_wires} slightly slanted wire segment(s) (1-18 deg off horizontal/vertical).",
            "Align source/target ports or add an explicit 90-degree orthogonal jog so wires stay strictly rectilinear.")
    if total_arrows >= 8 and colored_arrows / total_arrows > 0.60 and len(colored_arrow_hues) >= 2:
        add("warning", "style", "chromatic-arrow-overuse",
            f"{colored_arrows}/{total_arrows} ({colored_arrows/total_arrows*100:.0f}%) arrows use {len(colored_arrow_hues)} chromatic colors ({', '.join(sorted(colored_arrow_hues))}); authentic Prof. Batten SVGs keep ~81% of dataflow arrows pure #000000 black.",
            "Keep primary dataflow/inter-block arrows pure #000000 black (let block fills carry semantic grouping); reserve colored arrows strictly for orthogonal control (#4588d6), a single focal delta (#c51717), or clock/metric planes (#5ca212).")

    # V3 Sleekness & Restraint Checks (White-First Palette, Regular Typography, Hairline Strokes, Alignment Drift)
    total_text_count = len(text_items) + rotated_texts
    bold_ratio = (bold_text_count / total_text_count) if total_text_count > 0 else 0.0
    colored_text_ratio = (colored_text_count / total_text_count) if total_text_count > 0 else 0.0
    if total_text_count >= 8 and bold_ratio > 0.42:
        add("warning", "style", "excessive-bold-text",
            f"{bold_ratio*100:.0f}% of text labels ({bold_text_count}/{total_text_count}) are bold (authentic Batten papers keep ~75-95% regular weight).",
            "Set bold=False on leaf box labels, annotations, and subpanel captions; reserve bold strictly for primary headers.")
    if total_text_count >= 10 and colored_text_ratio > 0.45:
        add("warning", "style", "excessive-colored-text",
            f"{colored_text_ratio*100:.0f}% of text labels use chromatic ink instead of crisp black (authentic Batten papers keep >=80% text pure #000000).",
            "Use color='black' on labels and let clean strokes/focal fills carry visual hierarchy.")

    neutral_leaves = sum(1 for r in solid_leaf_rects if r["fill_fam"] == "neutral")
    pure_white_leaves = sum(1 for r in solid_leaf_rects if r["fill_hex"] == "#ffffff")
    neutral_leaf_ratio = (neutral_leaves / len(solid_leaf_rects)) if solid_leaf_rects else 1.0
    white_leaf_ratio = (pure_white_leaves / len(solid_leaf_rects)) if solid_leaf_rects else 1.0
    if len(chromatic_fill_hues) >= 5:
        add("warning", "palette", "rainbow-fill-bloat",
            f"Diagram uses {len(chromatic_fill_hues)} distinct chromatic fill hues ({', '.join(sorted(chromatic_fill_hues))}); authentic Batten papers use 1-4 semantic groups on light/white backgrounds.",
            "Keep backgrounds pure white/lightest tint and limit semantic block groups to 2-4 hues following Green -> Blue -> Yellow -> Orange (Red alert/delta only).")
    # Check Batten color priority ladder: warn if >=2 hues jump to Orange/Red while skipping Priority 1 (Green)
    # Note: 1 single hue == 'red' (pure monochrome + 1 focal delta/bottleneck) is intentional and allowed!
    if len(chromatic_fill_hues) >= 2 and ("red" in chromatic_fill_hues or "orange" in chromatic_fill_hues) and "green" not in chromatic_fill_hues:
        alert_leaves = sum(1 for r in solid_leaf_rects if r["fill_fam"] in ("red", "orange"))
        if alert_leaves >= 3:
            add("warning", "palette", "color-priority-order",
                f"Uses {', '.join(sorted(chromatic_fill_hues))} across {alert_leaves} red/orange leaf boxes while skipping Priority-1 Green.",
                "Follow Batten color priority (Light/White bg -> 1. Green -> 2. Blue -> 3. Yellow -> 4. Orange -> 5. Red); reserve Red strictly for single hazards/bottlenecks/deltas.")
    # Track authentic Tier-D border matching ratio on standalone chromatic leaf boxes (corpus benchmark: 89.8%!)
    chrom_leaves = [r for r in solid_leaf_rects if r["fill_fam"] not in ("neutral", "off_palette") and r["w"] >= 28 and r["h"] >= 18]
    tier_d_matched = sum(1 for r in chrom_leaves if r["stroke_fam"] == r["fill_fam"])
    tier_d_border_pct = (tier_d_matched / len(chrom_leaves) * 100.0) if chrom_leaves else 100.0

    leaf_sws = [r["sw"] for r in solid_leaf_rects if r["w"] >= 16 and r["h"] >= 12]
    med_leaf_sw = statistics.median(leaf_sws) if leaf_sws else 1.0
    if leaf_sws and med_leaf_sw > 1.35:
        add("warning", "style", "heavy-internal-strokes",
            f"Median internal leaf-box stroke width is {med_leaf_sw:.2f}px (authentic Batten chromatic boxes median 1.0-1.2px).",
            "Keep internal box strokes around sw=0.85-1.15px (1.05-1.20px on Tier A + Tier D standalone blocks; 1.25-1.5px on outer frames).")

    # Alignment-drift near-miss detector (adapted from FigGenie: flags 0.5-2.0px almost-aligned adjacent siblings!)
    align_drifts: List[str] = []
    check_rects = [r for r in solid_leaf_rects if r["w"] >= 20 and r["h"] >= 14]
    for i in range(len(check_rects)):
        for j in range(i + 1, len(check_rects)):
            a, b = check_rects[i], check_rects[j]
            # Ignore intentional 3D stacked-box offsets (overlapping siblings)
            if bbox_overlap(a["bbox"], b["bbox"], pad=1.0):
                continue
            # Vertically neighboring siblings within 140px
            v_gap = max(b["y"] - (a["y"] + a["h"]), a["y"] - (b["y"] + b["h"]))
            if 2.0 <= v_gap <= 140.0 and (a["x"] < b["x"] + b["w"] and b["x"] < a["x"] + a["w"]):
                dl = abs(a["x"] - b["x"])
                dr = abs((a["x"] + a["w"]) - (b["x"] + b["w"]))
                if 0.5 <= dl <= 2.0:
                    align_drifts.append(f"left x={a['x']:.1f} vs {b['x']:.1f}")
                elif 0.5 <= dr <= 2.0:
                    align_drifts.append(f"right x={a['x']+a['w']:.1f} vs {b['x']+b['w']:.1f}")
            # Horizontally neighboring siblings within 140px
            h_gap = max(b["x"] - (a["x"] + a["w"]), a["x"] - (b["x"] + b["w"]))
            if 2.0 <= h_gap <= 140.0 and (a["y"] < b["y"] + b["h"] and b["y"] < a["y"] + a["h"]):
                dt = abs(a["y"] - b["y"])
                db = abs((a["y"] + a["h"]) - (b["y"] + b["h"]))
                if 0.5 <= dt <= 2.0:
                    align_drifts.append(f"top y={a['y']:.1f} vs {b['y']:.1f}")
                elif 0.5 <= db <= 2.0:
                    align_drifts.append(f"bottom y={a['y']+a['h']:.1f} vs {b['y']+b['h']:.1f}")
    if len(align_drifts) >= 3:
        add("warning", "grid", "alignment-drift",
            f"Detected {len(align_drifts)} near-miss sibling alignments (0.5-2.0px off): {'; '.join(align_drifts[:4])}.",
            "Snap sibling edges to identical coordinates so rows and columns read razor-straight.")

    # 3. Render PNG & run dual pixel-level structural density audit
    target_png = png_path or re.sub(r"\.svg$", ".png", svg_path, flags=re.I)
    pixel_metrics: Dict[str, Any] = {}
    try:
        cmd = ["node", RENDER_SCRIPT, svg_path, target_png, "--scale", str(scale), "--metrics"]
        if thumb_path:
            cmd.extend(["--thumb", thumb_path])
        proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
        render_out = json.loads(proc.stdout)
        pixel_metrics = render_out.get("metrics", {})
    except Exception as e:
        add("error", "render", "render-failed", f"Failed to render SVG to PNG: {e}", "Check XML syntax and node_modules/@resvg/resvg-js.")

    if pixel_metrics and not pixel_metrics.get("empty"):
        bbox_ratio = pixel_metrics["bbox_area_ratio"]
        struct_ink = pixel_metrics["struct_ink_ratio"]
        struct_occ = pixel_metrics["struct_tile_occupancy"]
        struct_dz = pixel_metrics["struct_dead_zone_inner"]
        struct_dz_box = pixel_metrics.get("struct_dead_zone_box_pct")
        margins = pixel_metrics["margins_pct"]
        touches = pixel_metrics["touches_edge"]

        clipped_sides = [k for k, v in touches.items() if v]
        if clipped_sides:
            add("error", "viewbox", "clipped-at-edge",
                f"Rendered content touches/clips viewport edge on: {', '.join(clipped_sides)}.",
                "Increase viewBox padding (e.g., auto_fit=True, pad=8..12) so no stroke or label clips.")

        if bbox_ratio < 0.72:
            add("error", "density", "excessive-outer-margins",
                f"Content fills only {bbox_ratio*100:.1f}% of canvas area (margins: L={margins['left']}%, R={margins['right']}%, T={margins['top']}%, B={margins['bottom']}%).",
                "Crop viewBox tightly with auto_fit=True, pad=8..10 (target bbox_area_ratio >= 0.85).")
        elif bbox_ratio < 0.80:
            add("warning", "density", "loose-outer-margins",
                f"Content fills {bbox_ratio*100:.1f}% of canvas area (Batten median is 90%).",
                "Tighten viewBox margins to ~2-3% on each side.")

        if abs(margins["left"] - margins["right"]) > 5.5 or abs(margins["top"] - margins["bottom"]) > 5.5:
            add("warning", "density", "asymmetric-margins",
                f"Unbalanced outer margins (L={margins['left']}%, R={margins['right']}%, T={margins['top']}%, B={margins['bottom']}%).",
                "Use auto_fit=True, pad=8..10 to center content cleanly.")

        # Pastel-proof structural dead zone (published papers: 0.2-5.2%, corpus med: 7.8%)
        loc_str = ""
        if struct_dz_box:
            loc_str = f" at x={struct_dz_box['x0_pct']}%..{struct_dz_box['x1_pct']}%, y={struct_dz_box['y0_pct']}%..{struct_dz_box['y1_pct']}%"
        if struct_dz > 0.19:
            add("error", "density", "excessive-structural-dead-zone",
                f"Large empty structural void (ignoring pastel fills) covers {struct_dz*100:.1f}% of diagram{loc_str} (Batten papers: 0.2-5%, corpus med: 7.8%).",
                "Shrink hollow boxes, tighten inter-column/row wire corridors, or relocate sub-blocks/annotations into the empty region.")
        elif struct_dz > 0.13:
            add("warning", "density", "moderate-structural-dead-zone",
                f"Noticeable empty structural void covers {struct_dz*100:.1f}% of diagram{loc_str}.",
                "Compact horizontal/vertical gaps or tighten oversized box interiors.")

        # Pastel-proof structural ink density (corpus p25=6.7%, med=8.2%, papers=7.5-16.3%)
        if struct_ink < 0.044:
            add("error", "density", "sparse-structural-ink",
                f"Very sparse structural ink ({struct_ink*100:.1f}%; authentic Batten corpus p25=6.7%, published papers 7.5-16%).",
                "Reduce overall canvas width/height, tighten inter-block gaps, enlarge text relative to canvas, and remove hollow box bloat.")
        elif struct_ink < 0.058:
            add("warning", "density", "low-structural-ink",
                f"Structural ink density is below Batten paper norm ({struct_ink*100:.1f}%; target >= 6.5%, papers 8-15%).",
                "Tighten module spacing and bump label sizes relative to canvas width.")

        # Structural tile occupancy inside content bbox (corpus med=56.9%, papers=64-99%)
        if struct_occ < 0.36:
            add("error", "density", "low-structural-occupancy",
                f"Low structural tile occupancy ({struct_occ*100:.1f}%; authentic Batten median 57%, papers 64-99%).",
                "Compact layout geometry and enrich with direct port/width/capacity annotations.")
        elif struct_occ < 0.48:
            add("warning", "density", "moderate-structural-occupancy",
                f"Moderate structural tile occupancy ({struct_occ*100:.1f}%; target >= 55%).",
                "Tighten corridors between blocks to match Batten's dense paper packing.")

    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")

    return {
        "file": os.path.abspath(svg_path),
        "png": os.path.abspath(target_png),
        "pass": errors == 0,
        "errors": errors,
        "warnings": warnings,
        "ast_stats": {
            "viewbox_w": round(vb[2]) if vb else None,
            "viewbox_h": round(vb[3]) if vb else None,
            "solid_rects": total_rects,
            "rounded_rects": rounded_rects,
            "text_nodes": len(text_items) + rotated_texts,
            "bold_text_pct": round(bold_ratio * 100, 1),
            "colored_text_pct": round(colored_text_ratio * 100, 1),
            "chromatic_fill_hues": sorted(chromatic_fill_hues),
            "neutral_leaf_pct": round(neutral_leaf_ratio * 100, 1),
            "tier_d_border_pct": round(tier_d_border_pct, 1),
            "med_leaf_sw": round(med_leaf_sw, 2),
            "align_drifts": len(align_drifts),
            "min_font_size": None if min_fs == 999.0 else round(min_fs, 1),
            "med_font_size": round(med_fs, 1) if med_fs else None,
            "fs_over_w_pct": round(fs_over_w * 100, 2) if fs_over_w else None,
            "med_box_fill_pct": round(med_box_fill * 100, 1) if med_box_fill is not None else None,
            "bloated_boxes": len(bloated_boxes),
            "max_box_lines": max_box_lines,
            "verbose_boxes": len(verbose_severe),
            "grid_snap_ratio": round(grid_ratio, 3),
        },
        "pixel_metrics": pixel_metrics,
        "findings": findings,
    }

def main():
    ap = argparse.ArgumentParser(description="Deterministic SVG + PNG auditor (V3 — Sleek Batten Style) for cb-draw.")
    ap.add_argument("svg", help="Input SVG file path")
    ap.add_argument("--png", default=None, help="Output PNG path (defaults to <svg>.png)")
    ap.add_argument("--thumb", default=None, help="Optional 1x print-scale thumbnail PNG output path")
    ap.add_argument("--scale", type=float, default=2.0, help="PNG render zoom scale (default 2.0)")
    ap.add_argument("--json", action="store_true", help="Emit JSON report")
    args = ap.parse_args()

    res = audit_svg(args.svg, png_path=args.png, scale=args.scale, thumb_path=args.thumb)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        status = "PASS" if res["pass"] else "FAIL"
        print(f"=== CB-DRAW STAGE-1 AUDIT (V4): {status} ({res['errors']} errors, {res['warnings']} warnings) ===")
        print(f"SVG: {res['file']}")
        print(f"PNG: {res['png']}")
        pm = res.get("pixel_metrics", {})
        if pm and not pm.get("empty"):
            m = pm["margins_pct"]
            print(f"Pixel: bbox={pm['bbox_area_ratio']*100:.1f}% | structInk={pm['struct_ink_ratio']*100:.1f}% | "
                  f"structOcc={pm['struct_tile_occupancy']*100:.1f}% | structDz={pm['struct_dead_zone_inner']*100:.1f}% | "
                  f"margins(L/R/T/B)={m['left']}/{m['right']}/{m['top']}/{m['bottom']}%")
        ast = res.get("ast_stats", {})
        hues_str = ",".join(ast.get("chromatic_fill_hues") or []) or "none"
        print(f"AST:   {ast.get('viewbox_w')}x{ast.get('viewbox_h')}px | rects={ast.get('solid_rects')} | "
              f"texts={ast.get('text_nodes')} (medFs={ast.get('med_font_size')}, minFs={ast.get('min_font_size')}, fs/W={ast.get('fs_over_w_pct')}%) | "
              f"boxFill={ast.get('med_box_fill_pct')}% | bloated={ast.get('bloated_boxes')}")
        print(f"Style: bold={ast.get('bold_text_pct')}% | colorTxt={ast.get('colored_text_pct')}% | "
              f"hues={len(ast.get('chromatic_fill_hues') or [])} ({hues_str}) | "
              f"neutralLeaves={ast.get('neutral_leaf_pct')}% | tierDBorder={ast.get('tier_d_border_pct')}% | medSw={ast.get('med_leaf_sw')}px | "
              f"alignDrifts={ast.get('align_drifts')} | maxBoxLines={ast.get('max_box_lines')} | verboseBoxes={ast.get('verbose_boxes')}")
        for f in res["findings"]:
            print(f"  [{f['severity'].upper()}] {f['check']}/{f['code']}: {f['message']}")
            if f.get("repair"):
                print(f"      -> Fix: {f['repair']}")
    sys.exit(0 if res["pass"] else 1)

if __name__ == "__main__":
    main()
