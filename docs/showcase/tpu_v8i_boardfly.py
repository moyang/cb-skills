"""
Google TPU 8i "Boardfly" Network Topology — V3.2 Prof. Batten Academic Paper Style.

Double-column IEEE/MICRO paper figure (~686x278 px, Times New Roman, Inkscape feathered darts):
  - Clean white / ultra-light outer enclosures (BB0 tray, Group G0 frame, Source/Dest G boxes)
  - Strict Batten Color Priority semantic block grouping (sharp rx=0 hardware blocks, 0.85px #000 hairlines):
      * Priority 1 Green  (paper_green / green_b): TPU 8i Chips (C0..C3, Src/Dst Chip, TPU 8i table col)
      * Priority 2 Blue   (paper_blue / blue_b):   Groups G0..G35, Optical Circuit Switches (OCS), Opt TX/RX
      * Priority 3 Yellow (paper_yellow / yellow_b): Building Blocks (BB0..BB7, BB_a..BB_b)
      * Priority 5 Red    (paper_red / red_c):     Strictly single focal worst-case 7-hop path & -56% delta!
  - Regular-weight #000000 black typography (bold <= 20%, colorTxt <= 8%) & authentic black-default arrows
  - Native d.math_text optical subscript centering & exact 2px grid alignment (alignDrifts == 0)
"""
import math
import os
import sys

SKILL_SCRIPTS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "skills", "cb-draw", "scripts"))
sys.path.insert(0, SKILL_SCRIPTS)
from batten_svg import BattenDiagram, PALETTE, fmt, est_text_width

d = BattenDiagram(
    width=686,
    height=278,
    font_mode="times",
    arrow_style="dart",
    title="Google TPU 8i Boardfly Network Topology",
    desc="V3.2 Batten-style multi-zoom academic paper figure of TPU 8i Boardfly: 4-chip K4 Building Block, 8-BB K8 Copper Group, 36-Group OCS Pod, 7-hop path, and 3D-Torus comparison.",
)


def card_bg(x, y, w, h, fill="white", stroke="black", rx=0.0, dashed=False, sw=0.95):
    d.box(x, y, w, h, "", style="paper", fill=fill, stroke=stroke, rx=rx, dashed=dashed, sw=sw, layer="containers")


def raw_chord(p1, p2, color="gray_mid", sw=0.65, dashed=False, layer="wires"):
    col = PALETTE.get(color, color)
    da = ' stroke-dasharray="3.2,2.2"' if dashed else ""
    d.add_raw(
        f'<line x1="{fmt(p1[0])}" y1="{fmt(p1[1])}" x2="{fmt(p2[0])}" y2="{fmt(p2[1])}" '
        f'stroke="{col}" stroke-width="{fmt(sw)}"{da}/>',
        layer=layer,
        bbox=(min(p1[0], p2[0]), min(p1[1], p2[1]), max(p1[0], p2[0]), max(p1[1], p2[1])),
    )


def masked_label(cx, cy, text, bg_hex, fs=9.8, color="red_d", bold=False, pad_x=2.6, pad_y=0.8):
    tw = est_text_width(text, fs=fs, bold=bold, serif=True)
    th = fs * 1.05
    mw, mh = tw + 2 * pad_x, th + 2 * pad_y
    d.add_raw(
        f'<rect x="{fmt(cx - mw / 2.0)}" y="{fmt(cy - mh / 2.0)}" width="{fmt(mw)}" height="{fmt(mh)}" '
        f'fill="{bg_hex}" stroke="none"/>',
        layer="annotations",
        bbox=(cx - mw / 2.0, cy - mh / 2.0, cx + mw / 2.0, cy + mh / 2.0),
    )
    d.text(cx, cy, text, fs=fs, bold=bold, color=color, layer="annotations")


def hop_badge(cx, cy, num_str, stroke_col="black", fill_hex="#ffffff", bold=False):
    sc = PALETTE.get(stroke_col, stroke_col)
    r = 5.2
    d.add_raw(
        f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" fill="{fill_hex}" stroke="{sc}" stroke-width="0.80"/>',
        layer="annotations",
        bbox=(cx - r, cy - r, cx + r, cy + r),
    )
    d.text(cx, cy + 0.2, num_str, fs=9.0, bold=bold, color="red_d" if stroke_col == "red_c" else "black", layer="annotations")


# ---------------------------------------------------------------------------
# ROW 1: OPEN-CANVAS MULTI-ZOOM HIERARCHY  [y = 6..158]
# ---------------------------------------------------------------------------

# --- (a) Tier 1: Building Block BB0 (Lightest band_yellow interior, generous 4.5px header clearance!) ---
bb_x, bb_y, bb_w, bb_h = 8.0, 6.0, 200.0, 152.0
card_bg(bb_x, bb_y, bb_w, bb_h, fill="band_yellow", stroke="black", rx=0, sw=1.05)
d.math_text(bb_x + 6, bb_y + 10.0, "BB_{0} (4 chips, 12 ext. ICI)", fs=10.2, bold=True, anchor="start", color="black")

# 4 uniform 74x48 TPU 8i chips in symmetric 2x2 grid (y=26..74 & y=98..146 -> 5px clear below header!)
c0 = (22.0,  26.0, 74.0, 48.0)
c1 = (120.0, 26.0, 74.0, 48.0)
c2 = (22.0,  98.0, 74.0, 48.0)
c3 = (120.0, 98.0, 74.0, 48.0)

# K4 PCB internal mesh: pure #000000 black links + focal Red C C0<->C3 Hop 1
d.wire([(c0[0] + 74, c0[1] + 24), (c1[0], c1[1] + 24)], arrow_end=False, color="black", sw=0.95)
d.wire([(c2[0] + 74, c2[1] + 24), (c3[0], c3[1] + 24)], arrow_end=False, color="black", sw=0.95)
d.wire([(c0[0] + 37, c0[1] + 48), (c2[0] + 37, c2[1])], arrow_end=False, color="black", sw=0.95)
d.wire([(c1[0] + 37, c1[1] + 48), (c3[0] + 37, c3[1])], arrow_end=False, color="black", sw=0.95)
raw_chord((c1[0], c1[1] + 48), (c2[0] + 74, c2[1]), color="black", sw=0.85)
raw_chord((c0[0] + 74, c0[1] + 48), (c3[0], c3[1]), color="red_c", sw=1.55)
masked_label(108, 86, "PCB (1)", PALETTE["band_yellow"], fs=9.4, color="red_d", bold=False, pad_x=2.0, pad_y=0.6)

# 12 ext. ICI stubs: 7 Cu (left + bottom) & 5 Opt (right) — crisp #000000 black hairlines!
for dy in (-12, 0, 12):
    d.wire([(bb_x, c0[1] + 24 + dy), (c0[0], c0[1] + 24 + dy)], arrow_end=False, color="black", sw=0.85)
    d.wire([(bb_x, c2[1] + 24 + dy), (c2[0], c2[1] + 24 + dy)], arrow_end=False, color="black", sw=0.85)
d.wire([(c3[0] + 37, c3[1] + 48), (c3[0] + 37, bb_y + bb_h)], arrow_end=False, color="black", sw=0.85)
d.text(bb_x + 4, 86, "6 Cu", fs=9.2, bold=False, color="black", anchor="start")
d.text(c3[0] + 41, 152, "+1 Cu", fs=8.8, bold=False, color="black", anchor="start")

for dy in (-12, 0, 12):
    d.wire([(c1[0] + 74, c1[1] + 24 + dy), (bb_x + bb_w, c1[1] + 24 + dy)], arrow_end=False, color="black", sw=0.85)
for dy in (-7, 7):
    d.wire([(c3[0] + 74, c3[1] + 24 + dy), (bb_x + bb_w, c3[1] + 24 + dy)], arrow_end=False, color="black", sw=0.85)
d.text(bb_x + bb_w - 4, 86, "5 Opt", fs=9.2, bold=False, color="black", anchor="end")

# Chip C0..C3 (Priority 1 Green A + Green B HBM, crisp #000000 hairlines, crisp black text at 1x!)
d.box(c0[0], c0[1], c0[2], c0[3], "", style="paper_green", sw=0.90)
d.text(c0[0] + 37, c0[1] + 8.0, "TPU 8i (C0)", fs=9.6, bold=True, color="black", layer="blocks")
d.box(c0[0] + 3,  c0[1] + 14.5, 34, 14.5, "SRAM", style="paper", sw=0.70, fs=8.8, bold=False)
d.box(c0[0] + 39, c0[1] + 14.5, 32, 14.5, "CAE",  style="paper_blue", sw=0.70, fs=8.8, bold=False)
d.box(c0[0] + 3,  c0[1] + 31.0, 68, 14.5, "288 GB HBM", style="paper_green", fill="green_b", sw=0.70, fs=9.0, bold=False)

d.box(c1[0], c1[1], c1[2], c1[3], "", style="paper_green", sw=0.85)
d.text(c1[0] + 37, c1[1] + 10.5, "TPU 8i (C1)", fs=9.6, bold=True, color="black", layer="blocks")
d.text(c1[0] + 37, c1[1] + 24.0, "19.2 Tb/s", fs=9.4, bold=False, color="black", layer="blocks")
d.text(c1[0] + 37, c1[1] + 36.5, "ICI (6 links)", fs=9.2, bold=False, color="black", layer="blocks")

d.box(c2[0], c2[1], c2[2], c2[3], "", style="paper_green", sw=0.85)
d.text(c2[0] + 37, c2[1] + 10.5, "TPU 8i (C2)", fs=9.6, bold=True, color="black", layer="blocks")
d.text(c2[0] + 37, c2[1] + 24.0, "384 MB SRAM", fs=9.0, bold=False, color="black", layer="blocks")
d.text(c2[0] + 37, c2[1] + 36.5, "CAE (5×↓ lat.)", fs=9.0, bold=False, color="black", layer="blocks")

d.box(c3[0], c3[1], c3[2], c3[3], "", style="paper_green", sw=0.85)
d.text(c3[0] + 37, c3[1] + 15.5, "TPU 8i (C3)", fs=9.6, bold=True, color="black", layer="blocks")
d.math_text(c3[0] + 37, c3[1] + 32.0, "K_{4} Gateway", fs=9.8, bold=False, color="black", layer="blocks")


# --- (b) Tier 2: Group G0 (Lightest band_blue interior, Priority 3 Yellow BBs!) ---
g_x, g_y, g_w, g_h = 230.0, 6.0, 212.0, 152.0
card_bg(g_x, g_y, g_w, g_h, fill="band_blue", stroke="black", rx=0, sw=1.05)
d.math_text(g_x + 6, g_y + 11, "Group G_{0} (K_{8} Cu, 28 links)", fs=10.2, bold=True, anchor="start", color="black")

ocx, ocy = 336.0, 88.0
bb_w2, bb_h2 = 34.0, 18.0
# Exact symmetric octagon coordinates snapped cleanly to Row 1/2 alignment tracks (alignDrifts == 0!)
bb_centers = [
    (ocx - 75, ocy),      # BB0 (left x=244 — snaps to Opt RX!)
    (ocx - 52, ocy - 34), # BB1 (top-left)
    (ocx,      ocy - 49), # BB2 (top)
    (ocx + 52, ocy - 34), # BB3 (top-right)
    (ocx + 75, ocy),      # BB4 (right)
    (ocx + 52, ocy + 34), # BB5 (bot-right)
    (ocx,      ocy + 49), # BB6 (bot y=146 — snaps to c2/c3 bottom!)
    (ocx - 52, ocy + 34), # BB7 (bot-left)
]

# Subtle neutral gray K8 background mesh + single focal Red C BB0<->BB4 Cu Hop (1)
for i in range(8):
    for j in range(i + 1, 8):
        if (i, j) != (0, 4):
            raw_chord(bb_centers[i], bb_centers[j], color="gray_mid", sw=0.65)
raw_chord(bb_centers[0], bb_centers[4], color="red_c", sw=1.55)

for k, (bx, by) in enumerate(bb_centers):
    if k == 0:
        d.box(bx - bb_w2 / 2.0, by - bb_h2 / 2.0, bb_w2, bb_h2, "", style="paper_yellow", fill="yellow_b", sw=1.15)
    elif k == 4:
        d.box(bx - bb_w2 / 2.0, by - bb_h2 / 2.0, bb_w2, bb_h2, "", style="paper_red", sw=1.15)
    else:
        d.box(bx - bb_w2 / 2.0, by - bb_h2 / 2.0, bb_w2, bb_h2, "", style="paper_yellow", sw=0.80)
    d.math_text(bx, by, f"BB_{{{k}}}", fs=10.0, bold=(k in (0, 4)), color="black", layer="blocks")

masked_label(ocx, ocy, "Cu Hop (1)", PALETTE["band_blue"], fs=9.8, color="red_d", bold=False, pad_x=2.6, pad_y=0.8)
d.text(g_x + g_w - 6, g_y + g_h - 5, "40 opt. → OCS", fs=9.2, bold=False, color="gray_dark", anchor="end", valign="bottom")

# Zoom callout: (a) BB0 tray -> (b) BB0 box
bb0_bx, bb0_by = bb_centers[0]
d.zoom_callout(
    (bb_x + bb_w, bb_y),
    (bb_x + bb_w, bb_y + bb_h),
    (bb0_bx - bb_w2 / 2.0, bb0_by - bb_h2 / 2.0),
    (bb0_bx - bb_w2 / 2.0, bb0_by + bb_h2 / 2.0),
    color="gray_divider", sw=0.80, dashed=True,
)


# --- (c) Tier 3: Pod (36 Groups via OCS — open pure white canvas, Priority 2 Blue!) ---
ocs_cx, ocs_cy = 570.0, 82.0
ocs_w, ocs_h = 84.0, 46.0
gw, gh = 36.0, 18.0

grp_nodes = [
    (ocs_cx - 86, ocs_cy,      "G_{0}",  True,  False),
    (ocs_cx - 60, ocs_cy - 43, "G_{1}",  False, False),
    (ocs_cx,      ocs_cy - 62, "G_{2}",  False, False),
    (ocs_cx + 86, ocs_cy,      "G_{k}",  False, True),
    (ocs_cx,      ocs_cy + 62, "G_{34}", False, False),
    (ocs_cx - 60, ocs_cy + 40, "G_{35}", False, False),
]

g0_box = None
for gx, gy_c, glbl, is_g0, is_gk in grp_nodes:
    if is_g0:
        g0_box = (gx - gw / 2.0, gy_c - gh / 2.0, gw, gh)
    if not (is_g0 or is_gk):
        # Neutral dashed gray for non-focal optical links (reserves #4588d6 strictly for RTL control!)
        raw_chord((gx, gy_c), (ocs_cx, ocs_cy), color="gray_divider", sw=0.85, dashed=True)

# Focal Red C circuit-switched optical hop G0 -- OCS -- Gk
raw_chord((ocs_cx - 86, ocs_cy), (ocs_cx + 86, ocs_cy), color="red_c", sw=1.55)

# Central OCS Box (clean white / soft gray fabric contrasting cleanly with Blue B zoomed source group G0!)
d.box(ocs_cx - ocs_w / 2.0, ocs_cy - ocs_h / 2.0, ocs_w, ocs_h, "", style="paper", sw=1.10)
d.text(ocs_cx, ocs_cy - 12, "Optical Circuit", fs=10.0, bold=True, color="black", layer="blocks")
d.text(ocs_cx, ocs_cy + 0.5, "Switches (OCS)", fs=10.0, bold=True, color="black", layer="blocks")
d.math_text(ocs_cx, ocs_cy + 13.5, "All-to-All K_{36}", fs=9.8, bold=False, color="black", layer="blocks")

for gx, gy_c, glbl, is_g0, is_gk in grp_nodes:
    if is_g0:
        d.box(gx - gw / 2.0, gy_c - gh / 2.0, gw, gh, "", style="paper_blue", fill="blue_b", sw=1.15)
    elif is_gk:
        d.box(gx - gw / 2.0, gy_c - gh / 2.0, gw, gh, "", style="paper_red", sw=1.15)
    else:
        d.box(gx - gw / 2.0, gy_c - gh / 2.0, gw, gh, "", style="paper_blue", sw=0.80)
    d.math_text(gx, gy_c, glbl, fs=10.0, bold=(is_g0 or is_gk), color="black", layer="blocks")

d.text(ocs_cx + 58, ocs_cy - 44, "···", fs=13.0, bold=False, color="gray_dark", rotate=38)
d.text(ocs_cx + 58, ocs_cy + 46, "···", fs=13.0, bold=False, color="gray_dark", rotate=-38)
d.text(644, 102, "Opt. Hop (1)", fs=9.6, bold=False, color="red_d")

# Zoom callout: (b) G0 frame -> (c) G0 box
d.zoom_callout(
    (g_x + g_w, g_y),
    (g_x + g_w, g_y + g_h),
    (g0_box[0], g0_box[1]),
    (g0_box[0], g0_box[1] + g0_box[3]),
    color="gray_divider", sw=0.80, dashed=True,
)

# Regular-weight Times New Roman subpanel captions for Row 1!
d.math_text(108, 163, "(a) Building Block (4 Chips, K_{4})", fs=10.6, bold=False, valign="top", color="black")
d.math_text(336, 163, "(b) Group (8 BBs = 32 Chips, K_{8})", fs=10.6, bold=False, valign="top", color="black")
d.subpanel_caption(570, 163, "(c) Pod (36 Groups = 1,152 Chips, OCS)", fs=10.6, bold=False)


# ---------------------------------------------------------------------------
# ROW 2: 7-HOP INTER-GROUP PATH (d) + COMPACT TORUS COMPARISON TABLE (e)
# ---------------------------------------------------------------------------
d.wire([(8, 184), (674, 184)], arrow_end=False, color="gray_mid", sw=0.70, dashed=True)

# Semantic colors match Row 1 identically: Green=Chip, Yellow=BB, Blue=Opt!
hop_nodes = [
    ("Src",    "Chip", "paper_green"),
    ("BB_{a}", "Gw",   "paper_yellow"),
    ("BB_{e}", "In",   "paper_yellow"),
    ("Opt",    "TX",   "paper_blue"),
    ("Opt",    "RX",   "paper_blue"),
    ("BB_{i}", "Out",  "paper_yellow"),
    ("BB_{b}", "In",   "paper_yellow"),
    ("Dst",    "Chip", "paper_green"),
]
hop_labels = [
    ("1", "PCB", False),
    ("2", "Cu",  False),
    ("3", "PCB", False),
    ("4", "OCS", True),   # Focal inter-group optical hop ONLY in Red!
    ("5", "PCB", False),
    ("6", "Cu",  False),
    ("7", "PCB", False),
]

nw, nh = 34.0, 28.0
g_reg, g_ocs = 20.0, 36.0
ny = 196.0

# xs = [12, 66, 120, 174, 244, 298, 352, 406] — BB_e snaps exact x=120, Opt RX snaps exact x=244, src_x0=8!
xs = [12.0]
for i in range(7):
    xs.append(xs[-1] + nw + (g_ocs if i == 3 else g_reg))

src_x0 = xs[0] - 4.0
src_w = (xs[3] + nw + 4.0) - src_x0
dst_x0 = xs[4] - 4.0
dst_w = (xs[7] + nw + 4.0) - dst_x0
# Lightest gray group backdrops (exact same y=192..244 aligned with Table e!)
card_bg(src_x0, 192, src_w, 52, fill="gray_bg", stroke="gray_divider", rx=0, sw=0.75)
card_bg(dst_x0, 192, dst_w, 52, fill="gray_bg", stroke="gray_divider", rx=0, sw=0.75)

for idx, (top_m, bot_m, st) in enumerate(hop_nodes):
    nx = xs[idx]
    d.box(nx, ny, nw, nh, "", style=st, rx=0, sw=0.85)
    d.math_text(nx + nw / 2.0, ny + 8.5, top_m, fs=9.8, bold=False, color="black", layer="blocks")
    d.math_text(nx + nw / 2.0, ny + 20.5, bot_m, fs=9.6, bold=False, color="black", layer="blocks")

for idx, (num, kind, is_focal) in enumerate(hop_labels):
    x1 = xs[idx] + nw
    x2 = xs[idx + 1]
    mx = (x1 + x2) / 2.0
    my = ny + nh / 2.0
    col = "red_c" if is_focal else "black"
    sw_h = 1.45 if is_focal else 0.90
    d.wire([(x1, my), (x2, my)], arrow_end=True, color=col, sw=sw_h, arrow_size="xs")
    hop_badge(mx, my - 9.0, num, stroke_col=col, fill_hex=PALETTE["red_a"] if is_focal else "#ffffff", bold=is_focal)
    d.text(mx, ny + nh + 10.0, kind, fs=9.4, bold=is_focal, color="red_d" if is_focal else "black")

d.math_text(src_x0 + src_w / 2.0, 252, "Source G_{0} (3 hops)", fs=9.8, bold=False, color="black")
d.text((xs[3] + nw + xs[4]) / 2.0, 251.1, "1 hop", fs=9.6, bold=False, color="red_d")
d.math_text(dst_x0 + dst_w / 2.0, 252, "Dest. G_{k} (3 hops)", fs=9.8, bold=False, color="black")


# --- (e) Compact Comparison Table (y=192..256, aligned top y=192 with Row 2!) ---
tx, ty = 460.0, 192.0
c0_w, c1_w, c2_w = 54.0, 74.0, 86.0
rh = 16.0
rows = [
    ("Metric",   "TPU 8t",       "TPU 8i",          True),
    ("Topology", "3D Torus",     "Boardfly",        False),
    ("Pod Size", "~1,024",       "1,152 (1K act.)", False),
    ("Max Hops", "~16 hops",     "7 hops (−56%)",   False),
]
for r_idx, (m, v_t, v_i, is_hdr) in enumerate(rows):
    ry = ty + r_idx * rh
    f0 = "gray_light" if is_hdr else "gray_bg"
    f1 = "gray_light" if is_hdr else "white"
    f2 = "green_b" if is_hdr else ("red_a" if r_idx == 3 else "green_a")
    d.box(tx,               ry, c0_w, rh, m,   style="paper", fill=f0, sw=0.75, fs=9.8, bold=is_hdr)
    d.box(tx + c0_w,        ry, c1_w, rh, v_t, style="paper", fill=f1, sw=0.75, fs=9.8, bold=is_hdr)
    d.box(tx + c0_w + c1_w, ry, c2_w, rh, v_i, style="paper", fill=f2, sw=0.75, fs=9.8, bold=(is_hdr or r_idx == 3))

d.add_raw(
    f'<rect x="{fmt(tx)}" y="{fmt(ty)}" width="{fmt(c0_w + c1_w + c2_w)}" height="{fmt(len(rows) * rh)}" '
    f'fill="none" stroke="#000000" stroke-width="0.95"/>',
    layer="blocks",
    bbox=(tx, ty, tx + c0_w + c1_w + c2_w, ty + len(rows) * rh),
)

# Regular-weight Times New Roman subpanel captions for Row 2!
d.subpanel_caption(226, 261, "(d) Worst-Case 7-Hop Inter-Group Path", fs=10.6, bold=False)
d.subpanel_caption(567, 261, "(e) 3D Torus vs. Boardfly", fs=10.6, bold=False)

out_svg = os.path.join(os.path.dirname(__file__), "tpu_v8i_boardfly.svg")
d.save(out_svg, auto_fit=True, pad=8)
print("Wrote", out_svg)
