"""
Google TPU 8i "Boardfly" Network Topology — Clean Open-Canvas Academic Paper Style.

Double-column IEEE/MICRO paper figure (~686x278 px, Times New Roman, cbatten.gpl):
  - NO top title/subtitle banner (caption belongs in LaTeX/document)
  - NO decorative outer poster frames around (a), (b), (c), (d), (e)
  - NO prose footer cards — pure multi-zoom hardware structure + terse technical tokens:
    (a) Tier 1 Building Block BB0 (4 uniform chips, K4 PCB mesh, 7 Cu + 5 Opt = 12 ext. ICI)
    (b) Tier 2 Group G0 (8 BBs = 32 chips, K8 Copper/AEC mesh, 40 optical uplinks)
    (c) Tier 3 Pod (36 Groups = 1,152 chips / 1,024 active via OCS All-to-All K36)
    (d) Worst-case 7-hop inter-group path (PCB -> Cu -> PCB -> OCS -> PCB -> Cu -> PCB)
    (e) Compact TPU 8t (3D Torus) vs. TPU 8i (Boardfly) metric table
"""
import math
import os
import re
import sys

SKILL_SCRIPTS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "skills", "batten-draw", "scripts"))
sys.path.insert(0, SKILL_SCRIPTS)
from batten_svg import BattenDiagram, PALETTE, fmt, xml_esc, est_text_width

d = BattenDiagram(
    width=686,
    height=278,
    font_mode="times",
    title="Google TPU 8i Boardfly Network Topology",
    desc="Open-canvas multi-zoom academic paper figure of TPU 8i Boardfly: 4-chip K4 Building Block, 8-BB K8 Copper Group, 36-Group OCS Pod, 7-hop path, and 3D-Torus comparison.",
)

# ---------------------------------------------------------------------------
# Helpers: Native SVG 1.1 sub/superscript text, cards, chords, badges
# ---------------------------------------------------------------------------
def math_text(x, y, markup, fs=10.5, color="black", anchor="middle",
              bold=False, italic=False, valign="center", layer="annotations"):
    col = PALETTE.get(color, color)
    tokens = re.split(r"(_\{[^}]+\}|\^\{[^}]+\})", markup)
    plain = re.sub(r"[_^]\{([^}]+)\}", r"\1", markup)
    tw = est_text_width(plain, fs=fs, bold=bold, serif=True) * 0.94

    if valign == "top":
        base_y = y + fs * 0.78
    elif valign == "bottom":
        base_y = y - fs * 0.22
    else:
        base_y = y + fs * 0.34

    attrs = [
        f'x="{fmt(x)}"',
        f'y="{fmt(base_y)}"',
        f'font-family="{d.base_font}"',
        f'font-size="{fmt(fs)}"',
        f'fill="{col}"',
        f'text-anchor="{anchor}"',
    ]
    if bold:
        attrs.append('font-weight="bold"')
    if italic:
        attrs.append('font-style="italic"')

    sub_fs = fmt(fs * 0.75)
    parts = []
    cur_shift = 0.0
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("_{") and tok.endswith("}"):
            inner = xml_esc(tok[2:-1])
            dy = 2.2 - cur_shift
            parts.append(f'<tspan dy="{fmt(dy)}" font-size="{sub_fs}">{inner}</tspan>')
            cur_shift = 2.2
        elif tok.startswith("^{") and tok.endswith("}"):
            inner = xml_esc(tok[2:-1])
            dy = -3.2 - cur_shift
            parts.append(f'<tspan dy="{fmt(dy)}" font-size="{sub_fs}">{inner}</tspan>')
            cur_shift = -3.2
        else:
            inner = xml_esc(tok)
            if cur_shift != 0.0:
                parts.append(f'<tspan dy="{fmt(-cur_shift)}">{inner}</tspan>')
                cur_shift = 0.0
            else:
                parts.append(inner)

    svg = f'<text {" ".join(attrs)}>{"".join(parts)}</text>'
    bx0 = x - tw / 2.0 if anchor == "middle" else (x - tw if anchor == "end" else x)
    d.add_raw(svg, layer=layer, bbox=(bx0, base_y - fs * 0.8, bx0 + tw, base_y + fs * 0.3))


def card_bg(x, y, w, h, style="neutral", rx=0.0, dashed=False, sw=1.0):
    d.box(x, y, w, h, "", style=style, rx=rx, dashed=dashed, sw=sw, layer="containers")


def raw_chord(p1, p2, color="orange_c", sw=0.72, dashed=False, layer="wires"):
    col = PALETTE.get(color, color)
    da = ' stroke-dasharray="3.5,2.5"' if dashed else ""
    d.add_raw(
        f'<line x1="{fmt(p1[0])}" y1="{fmt(p1[1])}" x2="{fmt(p2[0])}" y2="{fmt(p2[1])}" '
        f'stroke="{col}" stroke-width="{fmt(sw)}"{da}/>',
        layer=layer,
        bbox=(min(p1[0], p2[0]), min(p1[1], p2[1]), max(p1[0], p2[0]), max(p1[1], p2[1])),
    )


def masked_label(cx, cy, text, bg_hex, fs=10.5, color="red_d", bold=True, pad_x=3.0, pad_y=1.0):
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


def hop_badge(cx, cy, num_str, col_key, fill_hex="#ffffff"):
    col = PALETTE.get(col_key, col_key)
    r = 5.4
    d.add_raw(
        f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" fill="{fill_hex}" stroke="{col}" stroke-width="0.95"/>',
        layer="annotations",
        bbox=(cx - r, cy - r, cx + r, cy + r),
    )
    d.text(cx, cy + 0.3, num_str, fs=9.4, bold=True, color=col_key, layer="annotations")


# ---------------------------------------------------------------------------
# ROW 1: OPEN-CANVAS MULTI-ZOOM HIERARCHY (y=6..158, ZERO outer poster frames!)
#   (a) BB0 hardware tray: x=8..208 (w=200), y=6..158 (h=152)
#   (b) Group G0 hardware frame: x=230..442 (w=212), y=6..158 (h=152)
#   (c) Pod OCS + 36-Group ring (completely open on white paper!): x=464..678 (w=214), y=6..158
# ---------------------------------------------------------------------------

# --- (a) Tier 1: Building Block BB0 (Real physical tray boundary only!) ---
bb_x, bb_y, bb_w, bb_h = 8, 6, 200, 152
card_bg(bb_x, bb_y, bb_w, bb_h, style="interface", rx=4, sw=1.15)
math_text(bb_x + 6, bb_y + 10, "BB_{0} (4 chips, 12 ext. ICI)", fs=10.5, bold=True, anchor="start", color="orange_d")

# 4 uniform 74x50 TPU 8i chips in symmetric 2x2 grid (leaves clean 12px bottom band for +1 Cu!)
c0 = (22,  24, 74, 50)
c1 = (120, 24, 74, 50)
c2 = (22,  96, 74, 50)
c3 = (120, 96, 74, 50)

# K4 PCB internal mesh (green edges first, unified 1.65px red C0<->C3 Hop 1 on top!)
d.wire([(c0[0] + 74, c0[1] + 25), (c1[0], c1[1] + 25)], arrow_end=False, color="green_d", sw=1.35)
d.wire([(c2[0] + 74, c2[1] + 25), (c3[0], c3[1] + 25)], arrow_end=False, color="green_d", sw=1.35)
d.wire([(c0[0] + 37, c0[1] + 50), (c2[0] + 37, c2[1])], arrow_end=False, color="green_d", sw=1.35)
d.wire([(c1[0] + 37, c1[1] + 50), (c3[0] + 37, c3[1])], arrow_end=False, color="green_d", sw=1.35)
raw_chord((c1[0], c1[1] + 50), (c2[0] + 74, c2[1]), color="green_d", sw=1.25)
raw_chord((c0[0] + 74, c0[1] + 50), (c3[0], c3[1]), color="red_c", sw=1.65)
masked_label(108, 85, "PCB (1)", PALETTE["orange_a"], fs=9.5, color="red_d", bold=True, pad_x=2.0, pad_y=0.6)

# Exact 12 ext. ICI stubs flush to tray edge: strictly 3/chip AND 6+1=7 Cu (orange) + 5 Opt (blue)!
for dy in (-13, 0, 13):
    d.wire([(bb_x, c0[1] + 25 + dy), (c0[0], c0[1] + 25 + dy)], arrow_end=False, color="orange_d", sw=1.15)
    d.wire([(bb_x, c2[1] + 25 + dy), (c2[0], c2[1] + 25 + dy)], arrow_end=False, color="orange_d", sw=1.15)
d.wire([(c3[0] + 37, c3[1] + 50), (c3[0] + 37, bb_y + bb_h)], arrow_end=False, color="orange_d", sw=1.15)
d.text(bb_x + 4, 85, "6 Cu", fs=9.4, bold=True, color="orange_d", anchor="start")
d.text(c3[0] + 41, 152, "+1 Cu", fs=9.0, bold=True, color="orange_d", anchor="start")

for dy in (-13, 0, 13):
    d.wire([(c1[0] + 74, c1[1] + 25 + dy), (bb_x + bb_w, c1[1] + 25 + dy)], arrow_end=False, color="ctrl_blue", sw=1.15)
for dy in (-7, 7):
    d.wire([(c3[0] + 74, c3[1] + 25 + dy), (bb_x + bb_w, c3[1] + 25 + dy)], arrow_end=False, color="ctrl_blue", sw=1.15)
d.text(bb_x + bb_w - 4, 85, "5 Opt", fs=9.4, bold=True, color="blue_d", anchor="end")

# Chip C0 interior micro-blocks (terse specs right inside the chip!)
d.box(c0[0], c0[1], c0[2], c0[3], "", style="sram", sw=1.15)
d.text(c0[0] + 37, c0[1] + 8.5, "TPU 8i (C0)", fs=10.0, bold=True, layer="blocks")
d.box(c0[0] + 3,  c0[1] + 15, 34, 15, "SRAM", style="neutral", sw=0.75, fs=9.2, bold=True)
d.box(c0[0] + 39, c0[1] + 15, 32, 15, "CAE",  style="highlight", sw=0.8, fs=9.2, bold=True)
d.box(c0[0] + 3,  c0[1] + 32, 68, 15, "288 GB HBM", style="green_b", sw=0.75, fs=9.4, bold=True)

# Chips C1, C2, C3 (terse technical tokens, unambiguous 5x lower latency!)
d.box(c1[0], c1[1], c1[2], c1[3], "TPU 8i (C1)\n19.2 Tb/s\nICI (6 links)", style="sram", sw=1.05, fs=9.8, bold=True, line_height=1.15)
d.box(c2[0], c2[1], c2[2], c2[3], "TPU 8i (C2)\n384 MB SRAM\nCAE (5×↓ lat.)", style="sram", sw=1.05, fs=9.4, bold=True, line_height=1.15)
d.box(c3[0], c3[1], c3[2], c3[3], "", style="sram", sw=1.05)
d.text(c3[0] + 37, c3[1] + 16, "TPU 8i (C3)", fs=10.0, bold=True, layer="blocks")
math_text(c3[0] + 37, c3[1] + 33, "K_{4} Gateway", fs=10.0, bold=True, color="green_d", layer="blocks")


# --- (b) Tier 2: Group G0 (Real physical group boundary only!) ---
g_x, g_y, g_w, g_h = 230, 6, 212, 152
card_bg(g_x, g_y, g_w, g_h, style="control", rx=4, sw=1.15)
math_text(g_x + 6, g_y + 10, "Group G_{0} (K_{8} Cu, 28 links)", fs=10.4, bold=True, anchor="start", color="blue_d")

ocx, ocy = 336.0, 88.0
orx, ory = 74.0, 50.0
bb_w2, bb_h2 = 34.0, 18.0
bb_centers = []
for k in range(8):
    ang = math.pi + k * (2.0 * math.pi / 8.0)
    bx = round((ocx + orx * math.cos(ang)) / 2.0) * 2.0
    by = round((ocy + ory * math.sin(ang)) / 2.0) * 2.0
    bb_centers.append((bx, by))

# 27 background orange chords, then unified 1.65px bold red BB0<->BB4 chord ON TOP!
for i in range(8):
    for j in range(i + 1, 8):
        if (i, j) != (0, 4):
            raw_chord(bb_centers[i], bb_centers[j], color="orange_c", sw=0.72)
raw_chord(bb_centers[0], bb_centers[4], color="red_c", sw=1.65)

for k, (bx, by) in enumerate(bb_centers):
    st = "orange_b" if k == 0 else ("highlight" if k == 4 else "interface")
    sw_k = 1.4 if k in (0, 4) else 0.95
    d.box(bx - bb_w2 / 2.0, by - bb_h2 / 2.0, bb_w2, bb_h2, "", style=st, rx=2, sw=sw_k)
    math_text(bx, by, f"BB_{{{k}}}", fs=10.5, bold=True, layer="blocks")

masked_label(ocx, ocy, "Cu Hop (1)", PALETTE["blue_a"], fs=10.5, color="red_d", bold=True, pad_x=3.0, pad_y=1.0)

# Terse uplink annotation at bottom-right of Group G0
d.text(g_x + g_w - 6, g_y + g_h - 5, "40 opt. → OCS", fs=9.5, bold=True, color="blue_d", anchor="end", valign="bottom")

# Zoom callout: (a) BB0 tray -> (b) BB0 box
bb0_bx, bb0_by = bb_centers[0]
d.zoom_callout(
    (bb_x + bb_w, bb_y),
    (bb_x + bb_w, bb_y + bb_h),
    (bb0_bx - bb_w2 / 2.0, bb0_by - bb_h2 / 2.0),
    (bb0_bx - bb_w2 / 2.0, bb0_by + bb_h2 / 2.0),
    color="orange_d", sw=0.85, dashed=True,
)


# --- (c) Tier 3: Pod (36 Groups via OCS — completely open on white canvas!) ---
ocs_cx, ocs_cy = 570.0, 82.0
ocs_w, ocs_h = 84.0, 46.0
grx, gry = 86.0, 62.0
gw, gh = 34.0, 20.0

grp_nodes = [
    (math.pi,        "G_{0}",  True,  False),
    (math.pi * 1.25, "G_{1}",  False, False),
    (math.pi * 1.50, "G_{2}",  False, False),
    (0.0,            "G_{k}",  False, True),
    (math.pi * 0.50, "G_{34}", False, False),
    (math.pi * 0.75, "G_{35}", False, False),
]

g0_box = None
grp_pos = []
for ang, glbl, is_g0, is_gk in grp_nodes:
    gx = round((ocs_cx + grx * math.cos(ang)) / 2.0) * 2.0
    gy_c = round((ocs_cy + gry * math.sin(ang)) / 2.0) * 2.0
    grp_pos.append((gx, gy_c, glbl, is_g0, is_gk))
    if is_g0:
        g0_box = (gx - gw / 2.0, gy_c - gh / 2.0, gw, gh)
    if not (is_g0 or is_gk):
        raw_chord((gx, gy_c), (ocs_cx, ocs_cy), color="ctrl_blue", sw=1.05, dashed=True)

# Red circuit-switched optical hop G0 -- OCS -- Gk (unified 1.65px critical path!)
raw_chord((ocs_cx - grx, ocs_cy), (ocs_cx + grx, ocs_cy), color="red_c", sw=1.65)

# Central OCS Box
d.box(ocs_cx - ocs_w / 2.0, ocs_cy - ocs_h / 2.0, ocs_w, ocs_h, "", style="blue_b", rx=4, sw=1.3)
d.text(ocs_cx, ocs_cy - 12, "Optical Circuit", fs=10.5, bold=True, layer="blocks")
d.text(ocs_cx, ocs_cy + 0.5, "Switches (OCS)", fs=10.5, bold=True, layer="blocks")
math_text(ocs_cx, ocs_cy + 13.5, "All-to-All K_{36}", fs=10.3, bold=True, color="blue_d", layer="blocks")

for gx, gy_c, glbl, is_g0, is_gk in grp_pos:
    st = "blue_b" if is_g0 else ("highlight" if is_gk else "control")
    sw_g = 1.4 if (is_g0 or is_gk) else 0.95
    d.box(gx - gw / 2.0, gy_c - gh / 2.0, gw, gh, "", style=st, rx=3, sw=sw_g)
    math_text(gx, gy_c, glbl, fs=10.5, bold=True, layer="blocks")

d.text(ocs_cx + 60, ocs_cy - 44, "···", fs=14.0, bold=True, color="blue_d", rotate=38)
d.text(ocs_cx + 58, ocs_cy + 48, "···", fs=14.0, bold=True, color="blue_d", rotate=-38)
# Placed cleanly in open white space beside red OCS--Gk hop (ZERO overlap with unbroken OCS--G34 wire!)
d.text(644, 102, "Opt. Hop (1)", fs=9.8, bold=True, color="red_d")

# Zoom callout: (b) G0 frame -> (c) G0 box
d.zoom_callout(
    (g_x + g_w, g_y),
    (g_x + g_w, g_y + g_h),
    (g0_box[0], g0_box[1]),
    (g0_box[0], g0_box[1] + g0_box[3]),
    color="blue_d", sw=0.85, dashed=True,
)

# Flush open-paper subpanel captions for Row 1!
math_text(108, 163, "(a) Building Block (4 Chips, K_{4})", fs=10.8, bold=True, valign="top")
math_text(336, 163, "(b) Group (8 BBs = 32 Chips, K_{8})", fs=10.8, bold=True, valign="top")
d.subpanel_caption(570, 163, "(c) Pod (36 Groups = 1,152 Chips, OCS)", fs=10.8, bold=True)


# ---------------------------------------------------------------------------
# ROW 2: OPEN-CANVAS 7-HOP ROUTE (d) + COMPACT TORUS COMPARISON TABLE (e)
# Subtle horizontal rule separating zoom tiers from path/comparison row
# ---------------------------------------------------------------------------
d.wire([(8, 184), (674, 184)], arrow_end=False, color="gray_mid", sw=0.7, dashed=True)

# --- (d) Worst-Case 7-Hop Path (x=8..444, y=192..256 — open canvas, NO heavy poster border!) ---
hop_nodes = [
    ("Src",    "Chip", "sram"),
    ("BB_{a}", "Gw",   "interface"),
    ("BB_{e}", "In",   "interface"),
    ("Opt",    "TX",   "control"),
    ("Opt",    "RX",   "control"),
    ("BB_{i}", "Out",  "interface"),
    ("BB_{b}", "In",   "interface"),
    ("Dst",    "Chip", "sram"),
]
hop_labels = [
    ("1", "PCB", "green_d"),
    ("2", "Cu",  "orange_d"),
    ("3", "PCB", "green_d"),
    ("4", "OCS", "red_c"),
    ("5", "PCB", "green_d"),
    ("6", "Cu",  "orange_d"),
    ("7", "PCB", "green_d"),
]

# 8 * 34px = 272; 6 * 20px = 120; 1 * 34px center OCS = 34 -> total = 426px (nh=28 for >=3.5px subscript clearance!)
nw, nh = 34.0, 28.0
g_reg, g_ocs = 20.0, 34.0
ny = 197.0

xs = [13.0]
for i in range(7):
    xs.append(xs[-1] + nw + (g_ocs if i == 3 else g_reg))

src_x0 = xs[0] - 5.0
src_w = (xs[3] + nw + 5.0) - src_x0
dst_x0 = xs[4] - 5.0
dst_w = (xs[7] + nw + 5.0) - dst_x0
card_bg(src_x0, ny - 5, src_w, nh + 23, style="gray_bg", rx=2, sw=0.75)
card_bg(dst_x0, ny - 5, dst_w, nh + 23, style="gray_bg", rx=2, sw=0.75)

for idx, (top_m, bot_m, st) in enumerate(hop_nodes):
    nx = xs[idx]
    d.box(nx, ny, nw, nh, "", style=st, rx=2, sw=0.95)
    math_text(nx + nw / 2.0, ny + 8.0, top_m, fs=10.2, bold=True, layer="blocks")
    math_text(nx + nw / 2.0, ny + 21.0, bot_m, fs=10.0, bold=True, layer="blocks")

for idx, (num, kind, col) in enumerate(hop_labels):
    x1 = xs[idx] + nw
    x2 = xs[idx + 1]
    mx = (x1 + x2) / 2.0
    my = ny + nh / 2.0
    sw_h = 1.65 if idx == 3 else 1.2
    d.wire([(x1, my), (x2, my)], arrow_end=True, color=col, sw=sw_h, arrow_size="xs")
    hop_badge(mx, my - 9.0, num, col, fill_hex=PALETTE["red_a"] if idx == 3 else "#ffffff")
    d.text(mx, ny + nh + 9.5, kind, fs=9.8, bold=(idx == 3), color=col)

math_text(src_x0 + src_w / 2.0, 251, "Source G_{0} (3 hops)", fs=10.2, bold=True, color="blue_d")
d.text((xs[3] + nw + xs[4]) / 2.0, 251, "1 hop", fs=10.0, bold=True, color="red_d")
math_text(dst_x0 + dst_w / 2.0, 251, "Dest. G_{k} (3 hops)", fs=10.2, bold=True, color="blue_d")


# --- (e) Naked Compact Comparison Table (x=460..674, w=214, y=192..256 — NO outer poster frame!) ---
tx, ty = 460, 192
c0_w, c1_w, c2_w = 54, 74, 86  # Total = 214px (460..674)
rh = 16.0
rows = [
    ("Metric",   "TPU 8t",       "TPU 8i",         True),
    ("Topology", "3D Torus",     "Boardfly",       False),
    ("Pod Size", "~1,024",       "1,152 (1K act.)",False),
    ("Max Hops", "~16 hops",     "7 hops (-56%)",  False),
]
for r_idx, (m, v_t, v_i, is_hdr) in enumerate(rows):
    ry = ty + r_idx * rh
    st0 = "gray" if is_hdr else "gray_bg"
    st1 = "gray" if is_hdr else "neutral"
    st2 = "green_b" if is_hdr else ("highlight" if r_idx == 3 else "sram")
    d.box(tx,               ry, c0_w, rh, m,   style=st0, sw=0.75, fs=10.4, bold=True)
    d.box(tx + c0_w,        ry, c1_w, rh, v_t, style=st1, sw=0.75, fs=10.4, bold=is_hdr)
    d.box(tx + c0_w + c1_w, ry, c2_w, rh, v_i, style=st2, sw=0.75, fs=10.4, bold=(is_hdr or r_idx in (1, 3)))

d.add_raw(
    f'<rect x="{fmt(tx)}" y="{fmt(ty)}" width="{fmt(c0_w + c1_w + c2_w)}" height="{fmt(len(rows) * rh)}" '
    f'fill="none" stroke="#000000" stroke-width="1.0"/>',
    layer="blocks",
    bbox=(tx, ty, tx + c0_w + c1_w + c2_w, ty + len(rows) * rh),
)

# Flush open-paper subpanel captions for Row 2!
d.subpanel_caption(226, 260, "(d) Worst-Case 7-Hop Inter-Group Path", fs=10.8, bold=True)
d.subpanel_caption(567, 260, "(e) 3D Torus vs. Boardfly", fs=10.8, bold=True)

out_svg = os.path.join(os.path.dirname(__file__), "tpu_v8i_boardfly.svg")
d.save(out_svg, auto_fit=True, pad=8)
print("Wrote", out_svg)
