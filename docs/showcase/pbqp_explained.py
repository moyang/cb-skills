"""
PBQP (Partitioned Boolean Quadratic Programming) Explained — Clean Open-Canvas Academic Paper Style.

Double-column IEEE/ACM paper figure (~686x270 px, Times New Roman, cbatten.gpl):
  - NO top title/subtitle banner (LaTeX caption owns the title and prose)
  - NO heavy decorative outer poster boxes framing (a), (b), (c)
  - NO prose callout boxes or wordy legend cards — pure math, graph structure, and terse tokens:
    (a) PBQP Objective & Concrete 3-Node Instance (v2 --C12-- v1 --C13-- v3, vectors c1..c3, matrices C12/C13)
    (b) Graph Reduction Rules (R0, R1, R2 exact solid Yellow A; RN heuristic dashed Yellow A)
    (c) Worked Reduction Trace & Zero-Crossing LIFO Stack Back-Propagation (Global Opt = 4)
"""
import os
import re
import sys

SKILL_SCRIPTS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "skills", "batten-draw", "scripts"))
sys.path.insert(0, SKILL_SCRIPTS)
from batten_svg import BattenDiagram, PALETTE, fmt, xml_esc, est_text_width

d = BattenDiagram(
    width=686,
    height=270,
    font_mode="times",
    title="Partitioned Boolean Quadratic Programming (PBQP)",
    desc="Open-canvas academic paper figure explaining PBQP formulation, R0/R1/R2/RN graph reductions, and worked LIFO back-propagation.",
)

# ---------------------------------------------------------------------------
# Helpers: Native SVG 1.1 sub/superscript math text & clean primitives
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


def draw_cost_matrix(x, y, title_markup, row_var, col_var, labels, cells, highlights, title_color="black"):
    hdr_w, col_w = 26.0, 26.0
    row_h, hdr_h = 16.0, 16.0
    tot_w = hdr_w + len(labels) * col_w
    tot_h = hdr_h + len(labels) * row_h

    math_text(x + tot_w / 2.0, y - 4, title_markup, fs=10.5, bold=True, color=title_color, valign="bottom")
    d.box(x, y, hdr_w, hdr_h, "", style="gray_bg", sw=0.75)
    math_text(x + hdr_w / 2.0, y + hdr_h / 2.0, f"{row_var}\\{col_var}", fs=9.4, italic=True, layer="blocks")
    for j, lbl in enumerate(labels):
        d.box(x + hdr_w + j * col_w, y, col_w, hdr_h, lbl, style="gray_bg", sw=0.75, fs=10.4, bold=True)
    for i, rlbl in enumerate(labels):
        ry = y + hdr_h + i * row_h
        d.box(x, ry, hdr_w, row_h, rlbl, style="gray_bg", sw=0.75, fs=10.4, bold=True)
        for j, val in enumerate(cells[i]):
            cx = x + hdr_w + j * col_w
            st = highlights.get((i, j), "neutral")
            d.box(cx, ry, col_w, row_h, str(val), style=st, sw=0.75, fs=10.6, bold=((i, j) in highlights))
    d.add_raw(
        f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(tot_w)}" height="{fmt(tot_h)}" '
        f'fill="none" stroke="#000000" stroke-width="1.05"/>',
        layer="blocks",
        bbox=(x, y, x + tot_w, y + tot_h),
    )


def draw_cost_vec(x0, y, var_markup, vals, opt_idx):
    cw, ch = 22.0, 16.0
    tw = 3 * cw
    cx = x0 + tw / 2.0
    math_text(cx, y - 3, var_markup, fs=10.2, valign="bottom")
    for k, v in enumerate(vals):
        st = "green_b" if k == opt_idx else "control"
        d.box(x0 + k * cw, y, cw, ch, str(v), style=st, sw=0.75, fs=10.6, bold=(k == opt_idx))
    d.add_raw(
        f'<rect x="{fmt(x0)}" y="{fmt(y)}" width="{fmt(tw)}" height="{fmt(ch)}" '
        f'fill="none" stroke="{PALETTE["blue_d"]}" stroke-width="0.95"/>',
        layer="blocks",
        bbox=(x0, y, x0 + tw, y + ch),
    )


def mini_node(cx, cy, r, lbl_markup, style="neutral", fs=9.8, bold=True):
    d.fsm_state(cx, cy, r=r, label="", style=style, sw=0.95)
    math_text(cx, cy, lbl_markup, fs=fs, bold=bold, layer="blocks")


def card_bg(x, y, w, h, style="tool", rx=4.0, dashed=False, sw=1.0):
    d.box(x, y, w, h, "", style=style, rx=rx, dashed=dashed, sw=sw, layer="containers")


# ---------------------------------------------------------------------------
# PANEL (a): Open-Canvas PBQP Instance (x=8..236, w=228, y=6..244)
# ZERO outer black frame, ZERO prose callout boxes!
# ---------------------------------------------------------------------------
# Compact formal objective directly above the graph (naked math, no poster banner!)
math_text(122, 14, "min Σ_{u} x_{u}^{T} c_{u} + Σ_{(u,v)} x_{u}^{T} C_{uv} x_{v}", fs=11.0, bold=True)
math_text(122, 28, "x_{u} ∈ {0, 1}^{d(u)},   Σ_{k} x_{u,k} = 1   ({r0, r1, sp})", fs=9.8, italic=True, color="gray_dark")

# 3-node graph: v2 --(C12, red)-- v1 --(C13, blue dashed)-- v3
gy = 58
n2_x, n1_x, n3_x = 41.0, 122.0, 203.0
nr = 13.5

d.wire([(n2_x + nr, gy), (n1_x - nr, gy)], arrow_end=False, color="red_c", sw=1.6)
math_text((n2_x + n1_x) / 2.0, gy - 9.5, "C_{12} (≠)", fs=10.2, bold=True, color="red_d")

d.wire([(n1_x + nr, gy), (n3_x - nr, gy)], arrow_end=False, color="ctrl_blue", sw=1.5, dashed=True)
math_text((n1_x + n3_x) / 2.0, gy - 9.5, "C_{13} (=)", fs=10.2, bold=True, color="blue_d")

mini_node(n2_x, gy, nr, "v_{2}", style="neutral", fs=11.5)
mini_node(n1_x, gy, nr, "v_{1}", style="neutral", fs=11.5)
mini_node(n3_x, gy, nr, "v_{3}", style="neutral", fs=11.5)

# Node cost vectors [r0 | r1 | sp] cleanly beneath each node (x=8..236 flush!)
d.text(122, 82, "Node costs [ r0 | r1 | sp ]", fs=9.8, italic=True, color="gray_dark")
draw_cost_vec(8.0,   102, "c_{2}", [1, 3, 4], opt_idx=0)
draw_cost_vec(89.0,  102, "c_{1}", [1, 2, 5], opt_idx=1)
draw_cost_vec(170.0, 102, "c_{3}", [3, 1, 5], opt_idx=1)

# Subtle dashed divider before edge matrices
d.wire([(8, 128), (236, 128)], arrow_end=False, color="gray_mid", sw=0.75, dashed=True)

# Side-by-side 3x3 edge cost matrices (x=8..112 and x=132..236 — flush x=8..236!)
opts = ["r0", "r1", "sp"]
draw_cost_matrix(
    8, 152, "C_{12} (Interf.)", "v_{1}", "v_{2}", opts,
    [["∞", "0", "0"], ["0", "∞", "0"], ["0", "0", "0"]],
    {(0, 0): "highlight", (1, 1): "highlight", (1, 0): "green_b"},
    title_color="red_d",
)
draw_cost_matrix(
    132, 152, "C_{13} (Move)", "v_{1}", "v_{3}", opts,
    [["0", "2", "2"], ["2", "0", "2"], ["2", "2", "0"]],
    {(1, 1): "green_b"},
    title_color="blue_d",
)

# Ultra-terse inline color key centered symmetrically on white canvas (x=8..236 -> cx=122!)
d.box(26, 226, 10, 10, "", style="highlight", sw=0.75)
d.text(39, 231, "∞ / elim.", fs=9.6, anchor="start")
d.box(96, 226, 10, 10, "", style="control", sw=0.75)
d.text(109, 231, "cost / fold", fs=9.6, anchor="start")
d.box(174, 226, 10, 10, "", style="green_b", sw=0.75)
d.text(187, 231, "optimal", fs=9.6, anchor="start")


# Subtle vertical hairline divider between (a) and (b) (NOT a heavy box!)
d.wire([(246, 8), (246, 240)], arrow_end=False, color="gray_mid", sw=0.7, dashed=True)


# ---------------------------------------------------------------------------
# PANEL (b): Graph Reduction Rules (x=256..478, w=222, y=6..242 — generous clearances!)
# ---------------------------------------------------------------------------
rx0, rw = 256, 222

# --- R0 (deg = 0, exact, y=6..50, h=44) ---
card_bg(rx0, 6, rw, 44, style="tool", rx=4, dashed=False, sw=1.0)
d.text(rx0 + 6, 15, "R0  (deg = 0, exact)", fs=10.5, bold=True, anchor="start")
d.wire([(rx0 + 30.5, 34), (rx0 + 54, 34)], arrow_end=True, sw=1.05, arrow_size="xs")
mini_node(rx0 + 21, 34, 9.2, "u", style="neutral", fs=10.2)
d.box(rx0 + 54, 24, 24, 20, "", style="green_b", sw=0.85)
math_text(rx0 + 66, 34, "k*_{u}", fs=10.4, bold=True, layer="blocks")
math_text(rx0 + 86, 34, "k*_{u} = argmin_{i} c_{u}[i]", fs=10.5, bold=True, anchor="start")

# --- R1 (deg = 1, exact, y=56..111, h=55) ---
card_bg(rx0, 56, rw, 55, style="tool", rx=4, dashed=False, sw=1.0)
d.text(rx0 + 6, 65.5, "R1  (deg = 1, exact)", fs=10.5, bold=True, anchor="start")
d.wire([(rx0 + 18, 86), (rx0 + 47, 86)], arrow_end=False, sw=1.15)
d.wire([(rx0 + 55.5, 86), (rx0 + 73, 86)], arrow_end=True, sw=1.05, arrow_size="xs")
mini_node(rx0 + 18, 86, 8.2, "v", style="neutral", fs=9.8)
mini_node(rx0 + 47, 86, 8.2, "u", style="highlight", fs=9.8)
mini_node(rx0 + 82, 86, 8.8, "v'", style="control", fs=10.0)
d.text(rx0 + 50, 102.5, "push u", fs=9.5, italic=True, color="gray_dark")
math_text(rx0 + 98, 81.5, "c'_{v}[j] += min_{i}(", fs=10.4, bold=True, anchor="start")
math_text(rx0 + 104, 95.5, "c_{u}[i] + C_{uv}[i,j])", fs=10.4, bold=True, anchor="start")

# --- R2 (deg = 2, exact, y=117..186, h=69 — >=5px clearance below title & ~7.7px before C'_vw!) ---
card_bg(rx0, 117, rw, 69, style="tool", rx=4, dashed=False, sw=1.0)
d.text(rx0 + 6, 126.5, "R2  (deg = 2, exact)", fs=10.5, bold=True, anchor="start")
d.wire([(rx0 + 13, 163.5), (rx0 + 28, 145.5), (rx0 + 43, 163.5)], arrow_end=False, sw=1.15)
d.wire([(rx0 + 48.5, 154.5), (rx0 + 60, 154.5)], arrow_end=True, sw=1.05, arrow_size="xs")
d.wire([(rx0 + 66, 163.5), (rx0 + 78, 145.5)], arrow_end=False, color="ctrl_blue", sw=1.35)
mini_node(rx0 + 13, 163.5, 7.2, "v", style="neutral", fs=9.4)
mini_node(rx0 + 28, 145.5, 7.2, "u", style="highlight", fs=9.4)
mini_node(rx0 + 43, 163.5, 7.2, "w", style="neutral", fs=9.4)
mini_node(rx0 + 66, 163.5, 7.0, "v", style="neutral", fs=9.2)
mini_node(rx0 + 78, 145.5, 7.0, "w", style="neutral", fs=9.2)
d.text(rx0 + 44, 177.5, "push u", fs=9.5, italic=True, color="gray_dark")
math_text(rx0 + 93, 148, "C'_{vw}[j,k] += min_{i}(", fs=10.2, bold=True, anchor="start")
math_text(rx0 + 95, 162, "c_{u}[i]+C_{uv}[i,j]+C_{uw}[i,k])", fs=9.5, bold=True, anchor="start")
d.text(rx0 + 93, 177.5, "Exact on series-parallel", fs=9.4, italic=True, color="green_d", anchor="start")

# --- RN (deg >= 3, heuristic, dashed!) ---
card_bg(rx0, 192, rw, 50, style="tool", rx=4, dashed=True, sw=1.0)
d.text(rx0 + 6, 202, "RN  (deg ≥ 3, heuristic)", fs=10.5, bold=True, anchor="start")
cx_s, cy_s = rx0 + 34, 224
for (ex, ey) in ((rx0 + 14, 213), (rx0 + 54, 213), (rx0 + 14, 235), (rx0 + 54, 235)):
    d.wire([(cx_s, cy_s), (ex, ey)], arrow_end=False, sw=1.05)
    d.dot(ex, ey, r=2.2)
mini_node(cx_s, cy_s, 8.2, "u", style="highlight", fs=9.6)
d.wire([(rx0 + 59, 224), (rx0 + 74, 224)], arrow_end=True, sw=1.05, arrow_size="xs")
d.text(rx0 + 80, 217, "Heuristic pick u,", fs=10.3, bold=True, anchor="start")
math_text(rx0 + 80, 231, "assign k_{u}, fold nbrs.", fs=10.2, anchor="start")


# Subtle vertical hairline divider between (b) and (c)
d.wire([(488, 8), (488, 240)], arrow_end=False, color="gray_mid", sw=0.7, dashed=True)


# ---------------------------------------------------------------------------
# PANEL (c): Worked Trace & LIFO Stack Back-Prop (x=498..680, w=182, y=6..242 — open canvas!)
# ---------------------------------------------------------------------------
s1_x, s1_w = 498, 124
s1_cx = s1_x + s1_w / 2.0  # 560

# Step 1: R1 folds v3 -> v1 (y=6..70, h=64 — ~4px bottom clearance!)
card_bg(s1_x, 6, s1_w, 64, style="neutral", rx=0, sw=0.95)
math_text(s1_x + 5, 15, "1. R1: v_{3} → v_{1}", fs=10.5, bold=True, anchor="start", color="blue_d")
d.wire([(s1_cx - 30, 34), (s1_cx + 30, 34)], arrow_end=False, color="red_c", sw=1.5)
math_text(s1_cx, 25, "C_{12}", fs=9.8, bold=True, color="red_d")
mini_node(s1_cx - 30, 34, 8.6, "v_{2}", style="neutral", fs=9.8)
mini_node(s1_cx + 30, 34, 8.6, "v'_{1}", style="control", fs=9.8)
math_text(s1_cx, 49, "c'_{1} = c_{1} + [3, 1, 3]", fs=10.0)
d.text(s1_cx, 60.5, "= [4, 3, 8]", fs=10.3, bold=True, color="green_d")

d.wire([(s1_cx, 70), (s1_cx, 78)], arrow_end=True, sw=1.05, arrow_size="xs")

# Step 2: R1 folds v'1 -> v2 (y=78..140, h=62 — ~4px bottom clearance!)
card_bg(s1_x, 78, s1_w, 62, style="neutral", rx=0, sw=0.95)
math_text(s1_x + 5, 87, "2. R1: v'_{1} → v_{2}", fs=10.5, bold=True, anchor="start", color="blue_d")
mini_node(s1_x + 26, 105, 8.5, "v'_{2}", style="control", fs=9.8)
d.text(s1_x + 42, 105, "deg = 0", fs=10.3, italic=True, bold=True, anchor="start", color="green_d")
math_text(s1_cx, 120, "c'_{2} = c_{2} + [3, 4, 3]", fs=10.0)
d.text(s1_cx, 131.5, "= [4, 7, 7]", fs=10.3, bold=True, color="green_d")

d.wire([(s1_cx, 140), (s1_cx, 148)], arrow_end=True, sw=1.05, arrow_size="xs")

# Zero-crossing downward-growing LIFO Stack on right (x=634..680, w=46)
stk_x, stk_w = 634, 46
stk_cx = stk_x + stk_w / 2.0
d.text(stk_cx, 25, "LIFO", fs=10.0, bold=True, color="yellow_d")
d.text(stk_cx, 37, "Stack", fs=10.4, bold=True)

d.box(stk_x, 46, stk_w, 28, "", style="tool", sw=0.95)
math_text(stk_cx, 55, "v_{3} (R1)", fs=10.0, bold=True, layer="blocks")
d.text(stk_cx, 66.5, "1st in", fs=9.0, italic=True, color="gray_dark", layer="blocks")

d.box(stk_x, 74, stk_w, 28, "", style="tool", sw=1.35)
math_text(stk_cx, 82.5, "v_{1} (R1)", fs=10.0, bold=True, layer="blocks")
d.text(stk_cx, 94, "top", fs=9.0, italic=True, bold=True, color="blue_d", layer="blocks")

# Straight horizontal zero-crossing push arrows!
d.wire([(s1_x + s1_w, 58), (stk_x, 58)], arrow_end=True, color="yellow_d", sw=1.05, arrow_size="xs")
d.wire([(s1_x + s1_w, 88), (stk_x, 88)], arrow_end=True, color="yellow_d", sw=1.05, arrow_size="xs")

# Flush connected blue Pop arrow directly into Step 3!
d.wire([(stk_cx, 102), (stk_cx, 148)], arrow_end=True, color="ctrl_blue", sw=1.2, arrow_size="xs",
       label="Pop", label_pos=(stk_cx, 124), label_fs=9.8, label_color="blue_d", mask_label=True)

# Step 3: R0 + Stack Back-Propagation (unified bold assignment rows!)
card_bg(498, 148, 182, 94, style="sram", rx=0, sw=1.05)
d.text(589, 158, "3. R0 & Back-Prop", fs=10.6, bold=True, color="green_d")
math_text(504, 173, "R0(v'_{2}): [4,7,7] → v_{2}=r0", fs=10.2, bold=True, anchor="start")
math_text(504, 188, "Pop v_{1}: [∞,3,8] → v_{1}=r1", fs=10.2, bold=True, anchor="start")
math_text(504, 203, "Pop v_{3}: [5,1,7] → v_{3}=r1", fs=10.2, bold=True, anchor="start")
d.box(504, 217, 170, 19, "Opt: 1 + 2 + 1 + 0 + 0 = 4", style="green_b", sw=0.85, fs=10.5, bold=True)

# Flush open-paper subpanel captions!
math_text(122, 249, "(a) PBQP Graph & Cost Matrices", fs=10.8, bold=True, valign="top")
d.subpanel_caption(367, 249, "(b) Reduction Rules", fs=10.8, bold=True)
d.subpanel_caption(589, 249, "(c) Worked Trace & Back-Prop", fs=10.8, bold=True)

out_svg = os.path.join(os.path.dirname(__file__), "pbqp_explained.svg")
d.save(out_svg, auto_fit=True, pad=8)
print("Wrote", out_svg)
