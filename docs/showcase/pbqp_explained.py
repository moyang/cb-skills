"""
PBQP (Partitioned Boolean Quadratic Programming) Explained — V3.2 Prof. Batten Academic Paper Style.

Double-column IEEE/ACM paper figure (~686x268 px, Times New Roman, Inkscape feathered darts):
  - Clean pure white canvas + purposeful semantic cbatten.gpl block color grouping:
      * Priority 1 Green  (paper_green / green_b): Optimal selections & Step 3 R0/Back-Prop solution
      * Priority 2 Blue   (paper_blue):            Cost vectors, folded nodes (v', v'1, v'2), move edge
      * Priority 3 Yellow (paper_yellow):          Reduction rules R0..RN & LIFO Stack frames
      * Priority 5 Red    (paper_red / red_c):     Strictly ∞ interference conflicts & eliminated node u
  - Authentic black-default dataflow arrows & regular-weight pure #000000 black typography (bold <= 20%)
  - Native d.math_text optical subscript/superscript centering & zero alignment drift
"""
import os
import sys

SKILL_SCRIPTS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "skills", "cb-draw", "scripts"))
sys.path.insert(0, SKILL_SCRIPTS)
from batten_svg import BattenDiagram, PALETTE, fmt

d = BattenDiagram(
    width=686,
    height=268,
    font_mode="times",
    arrow_style="dart",
    title="Partitioned Boolean Quadratic Programming (PBQP)",
    desc="V3.2 Batten-style academic paper figure explaining PBQP formulation, R0/R1/R2/RN graph reductions, and worked LIFO back-propagation.",
)


def draw_cost_matrix(x, y, title_markup, row_var, col_var, labels, cells, highlights):
    hdr_w, col_w = 26.0, 26.0
    row_h, hdr_h = 16.0, 16.0
    tot_w = hdr_w + len(labels) * col_w
    tot_h = hdr_h + len(labels) * row_h

    d.math_text(x + tot_w / 2.0, y - 4.0, title_markup, fs=10.4, bold=False, color="black", valign="bottom")
    d.box(x, y, hdr_w, hdr_h, "", style="paper_gray", sw=0.75)
    d.math_text(x + hdr_w / 2.0, y + hdr_h / 2.0, f"{row_var}\\{col_var}", fs=9.2, color="black", layer="blocks")
    for j, lbl in enumerate(labels):
        d.box(x + hdr_w + j * col_w, y, col_w, hdr_h, "", style="paper_gray", sw=0.75)
        d.math_text(x + hdr_w + (j + 0.5) * col_w, y + hdr_h / 2.0, lbl, fs=10.0, bold=False, italic_vars=False, color="black", layer="blocks")
    for i, rlbl in enumerate(labels):
        ry = y + hdr_h + i * row_h
        d.box(x, ry, hdr_w, row_h, "", style="paper_gray", sw=0.75)
        d.math_text(x + hdr_w / 2.0, ry + row_h / 2.0, rlbl, fs=10.0, bold=False, italic_vars=False, color="black", layer="blocks")
        for j, val in enumerate(cells[i]):
            cx = x + hdr_w + j * col_w
            st = highlights.get((i, j), "paper")
            fill_ov = "green_b" if st == "opt" else None
            box_st = "paper_green" if st == "opt" else st
            d.box(cx, ry, col_w, row_h, "", style=box_st, fill=fill_ov, sw=0.75)
            d.text(cx + col_w / 2.0, ry + row_h / 2.0, str(val), fs=10.2, bold=(st == "opt"), color="black", layer="blocks")
    d.add_raw(
        f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(tot_w)}" height="{fmt(tot_h)}" '
        f'fill="none" stroke="#000000" stroke-width="0.95"/>',
        layer="blocks",
        bbox=(x, y, x + tot_w, y + tot_h),
    )


def draw_cost_vec(x0, y, var_markup, vals, opt_idx):
    cw, ch = 20.0, 16.0
    tw = 3 * cw
    cx = x0 + tw / 2.0
    d.math_text(cx, y - 3.0, var_markup, fs=10.2, color="black", valign="bottom")
    for k, v in enumerate(vals):
        is_opt = (k == opt_idx)
        d.box(x0 + k * cw, y, cw, ch, "", style="paper_green" if is_opt else "paper_blue",
              fill="green_b" if is_opt else None, sw=0.75)
        d.text(x0 + (k + 0.5) * cw, y + ch / 2.0, str(v), fs=10.2, bold=is_opt, color="black", layer="blocks")
    d.add_raw(
        f'<rect x="{fmt(x0)}" y="{fmt(y)}" width="{fmt(tw)}" height="{fmt(ch)}" '
        f'fill="none" stroke="#000000" stroke-width="0.90"/>',
        layer="blocks",
        bbox=(x0, y, x0 + tw, y + ch),
    )


def mini_node(cx, cy, r, lbl_markup, style="paper", fs=10.2, bold=False):
    st_map = {
        "paper": "white", "paper_red": "red_a", "paper_blue": "blue_a",
        "paper_green": "green_a", "paper_yellow": "yellow_a",
    }
    fc = PALETTE.get(st_map.get(style, "white"), "#ffffff")
    d.add_raw(
        f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" fill="{fc}" stroke="#000000" stroke-width="0.90"/>',
        layer="blocks",
        bbox=(cx - r, cy - r, cx + r, cy + r),
    )
    d.math_text(cx, cy, lbl_markup, fs=fs, bold=bold, color="black", layer="blocks")


def card_bg(x, y, w, h, style="paper_yellow", rx=0.0, dashed=False, sw=0.85):
    d.box(x, y, w, h, "", style=style, rx=rx, dashed=dashed, sw=sw, layer="containers")


# ---------------------------------------------------------------------------
# PANEL (a): Open-Canvas PBQP Instance  [x = 8..236]
# ---------------------------------------------------------------------------
d.math_text(122, 13, "min Σ_{u} x_{u}^{T} c_{u} + Σ_{(u,v)} x_{u}^{T} C_{uv} x_{v}", fs=10.8, bold=False, color="black")
d.math_text(122, 27, "x_{u} in {0, 1}^{d(u)},   Σ_{k} x_{u,k} = 1   ({r0, r1, sp})", fs=9.5, color="gray_dark")

# 3-node graph: v2 --(C12, red conflict)-- v1 --(C13, ctrl_blue dashed move)-- v3
gy = 56.0
n2_x, n1_x, n3_x = 41.0, 122.0, 203.0
nr = 13.0

d.wire([(n2_x + nr, gy), (n1_x - nr, gy)], arrow_end=False, color="red_c", sw=1.45)
d.math_text((n2_x + n1_x) / 2.0, gy - 9.0, "C_{12} (≠)", fs=10.0, color="red_d")

d.wire([(n1_x + nr, gy), (n3_x - nr, gy)], arrow_end=False, color="ctrl_blue", sw=1.35, dashed=True)
d.math_text((n1_x + n3_x) / 2.0, gy - 9.0, "C_{13} (=)", fs=10.0, color="black")

mini_node(n2_x, gy, nr, "v_{2}", style="paper", fs=11.0)
mini_node(n1_x, gy, nr, "v_{1}", style="paper", fs=11.0)
mini_node(n3_x, gy, nr, "v_{3}", style="paper", fs=11.0)

# Node cost vectors [r0 | r1 | sp] — exact even-2px grid (x=8, 92, 176) snapping EXACTLY to C12 (x=112) & C13 (x=132, 236)!
d.text(122, 80, "Node costs [ r0 | r1 | sp ]", fs=9.5, italic=True, color="gray_dark")
draw_cost_vec(8.0,   100, "c_{2}", [1, 3, 4], opt_idx=0)
draw_cost_vec(92.0,  100, "c_{1}", [1, 2, 5], opt_idx=1)
draw_cost_vec(176.0, 100, "c_{3}", [3, 1, 5], opt_idx=1)

# Subtle dashed horizontal divider
d.wire([(8, 126), (236, 126)], arrow_end=False, color="gray_mid", sw=0.70, dashed=True)

# Side-by-side 3x3 edge cost matrices (y=148..216, exact 17px row height!)
opts = ["r0", "r1", "sp"]
draw_cost_matrix(
    8, 148, "C_{12} (Interf.)", "v_{1}", "v_{2}", opts,
    [["∞", "0", "0"], ["0", "∞", "0"], ["0", "0", "0"]],
    {(0, 0): "paper_red", (1, 1): "paper_red", (1, 0): "opt"},
)
draw_cost_matrix(
    132, 148, "C_{13} (Move)", "v_{1}", "v_{3}", opts,
    [["0", "2", "2"], ["2", "0", "2"], ["2", "2", "0"]],
    {(1, 1): "opt"},
)

# Compact inline color key on white canvas (y=226..236)
d.box(24, 226, 10, 10, "", style="paper_red", sw=0.75)
d.text(37, 231, "∞ / elim.", fs=9.4, anchor="start", color="black")
d.box(94, 226, 10, 10, "", style="paper_blue", sw=0.75)
d.text(107, 231, "cost / fold", fs=9.4, anchor="start", color="black")
d.box(172, 226, 10, 10, "", style="paper_green", fill="green_b", sw=0.75)
d.text(185, 231, "optimal", fs=9.4, anchor="start", color="black")


# Subtle vertical dashed panel divider
d.wire([(246, 6), (246, 238)], arrow_end=False, color="gray_mid", sw=0.70, dashed=True)


# ---------------------------------------------------------------------------
# PANEL (b): Graph Reduction Rules  [x = 256..478, Yellow A software/algorithm rules]
# ---------------------------------------------------------------------------
rx0, rw = 256.0, 222.0

# --- R0 (deg = 0, exact, y=6..50, h=44 — sharp rx=0 Batten geometry!) ---
card_bg(rx0, 6, rw, 44, style="paper_yellow", rx=0, dashed=False, sw=0.85)
d.text(rx0 + 6, 15, "R0", fs=10.4, bold=True, anchor="start", color="black")
d.text(rx0 + 23, 15, "(deg = 0, exact)", fs=10.0, bold=False, anchor="start", color="gray_dark")
d.wire([(rx0 + 34, 34), (rx0 + 54, 34)], arrow_end=True, color="black", sw=0.90, arrow_size="xs")
mini_node(rx0 + 21, 34, 9.0, "u", style="paper", fs=10.0)
d.box(rx0 + 54, 24, 24, 20, "", style="paper_green", fill="green_b", sw=0.80)
d.math_text(rx0 + 66, 34, "k*_{u}", fs=10.2, bold=False, color="black", layer="blocks")
d.math_text(rx0 + 86, 34, "k*_{u} = argmin_{i} c_{u}[i]", fs=10.2, bold=False, anchor="start", color="black")

# --- R1 (deg = 1, exact, y=56..112, h=56 — clean 4px gap between node u and reduction arrow!) ---
card_bg(rx0, 56, rw, 56, style="paper_yellow", rx=0, dashed=False, sw=0.85)
d.text(rx0 + 6, 65, "R1", fs=10.4, bold=True, anchor="start", color="black")
d.text(rx0 + 23, 65, "(deg = 1, exact)", fs=10.0, bold=False, anchor="start", color="gray_dark")
d.wire([(rx0 + 16, 86), (rx0 + 44, 86)], arrow_end=False, color="black", sw=1.0)
d.wire([(rx0 + 56, 86), (rx0 + 73, 86)], arrow_end=True, color="black", sw=0.90, arrow_size="xs")
mini_node(rx0 + 16, 86, 8.0, "v", style="paper", fs=9.8)
mini_node(rx0 + 44, 86, 8.0, "u", style="paper_red", fs=9.8)
mini_node(rx0 + 82, 86, 8.6, "v'", style="paper_blue", fs=9.8)
d.text(rx0 + 46, 102.5, "push u", fs=9.2, italic=True, color="gray_dark")
d.math_text(rx0 + 98, 81, "c'_{v}[j] += min_{i}(", fs=10.1, bold=False, anchor="start", color="black")
d.math_text(rx0 + 104, 95, "c_{u}[i] + C_{uv}[i,j])", fs=10.1, bold=False, anchor="start", color="black")

# --- R2 (deg = 2, exact, y=118..186, h=68 — consistent italic math variables!) ---
card_bg(rx0, 118, rw, 68, style="paper_yellow", rx=0, dashed=False, sw=0.85)
d.text(rx0 + 6, 127, "R2", fs=10.4, bold=True, anchor="start", color="black")
d.text(rx0 + 23, 127, "(deg = 2, exact)", fs=10.0, bold=False, anchor="start", color="gray_dark")
d.wire([(rx0 + 13, 164), (rx0 + 28, 146), (rx0 + 43, 164)], arrow_end=False, color="black", sw=1.0)
d.wire([(rx0 + 49, 155), (rx0 + 60, 155)], arrow_end=True, color="black", sw=0.90, arrow_size="xs")
d.wire([(rx0 + 66, 164), (rx0 + 78, 146)], arrow_end=False, color="ctrl_blue", sw=1.25)
mini_node(rx0 + 13, 164, 7.2, "v", style="paper", fs=9.2)
mini_node(rx0 + 28, 146, 7.2, "u", style="paper_red", fs=9.2)
mini_node(rx0 + 43, 164, 7.2, "w", style="paper", fs=9.2)
mini_node(rx0 + 66, 164, 7.0, "v", style="paper", fs=9.0)
mini_node(rx0 + 78, 146, 7.0, "w", style="paper", fs=9.0)
d.text(rx0 + 44, 177.5, "push u", fs=9.2, italic=True, color="gray_dark")
d.math_text(rx0 + 93, 148, "C'_{vw}[j,k] += min_{i}(", fs=10.0, bold=False, anchor="start", color="black")
d.math_text(rx0 + 95, 162, "c_{u}[i]+C_{uv}[i,j]+C_{uw}[i,k])", fs=9.4, bold=False, anchor="start", color="black")
d.text(rx0 + 93, 177.5, "Exact on series-parallel", fs=9.2, italic=True, color="gray_dark", anchor="start")

# --- RN (deg >= 3, heuristic, dashed!) ---
card_bg(rx0, 192, rw, 48, style="paper_yellow", rx=0, dashed=True, sw=0.85)
d.text(rx0 + 6, 201, "RN", fs=10.4, bold=True, anchor="start", color="black")
d.text(rx0 + 25, 201, "(deg ≥ 3, heuristic)", fs=10.0, bold=False, anchor="start", color="gray_dark")
cx_s, cy_s = rx0 + 34, 223
for (ex, ey) in ((rx0 + 14, 212), (rx0 + 54, 212), (rx0 + 14, 234), (rx0 + 54, 234)):
    d.wire([(cx_s, cy_s), (ex, ey)], arrow_end=False, color="black", sw=0.95)
    d.dot(ex, ey, r=2.0)
mini_node(cx_s, cy_s, 8.0, "u", style="paper_red", fs=9.4)
d.wire([(rx0 + 59, 223), (rx0 + 74, 223)], arrow_end=True, color="black", sw=0.90, arrow_size="xs")
d.math_text(rx0 + 80, 216, "Heuristic pick u,", fs=10.0, bold=False, anchor="start", color="black")
d.math_text(rx0 + 80, 230, "assign k_{u}, fold nbrs.", fs=10.0, bold=False, anchor="start", color="black")


# Subtle vertical dashed divider between (b) and (c)
d.wire([(488, 6), (488, 238)], arrow_end=False, color="gray_mid", sw=0.70, dashed=True)


# ---------------------------------------------------------------------------
# PANEL (c): Worked Trace & LIFO Stack Back-Prop  [x = 498..680]
# ---------------------------------------------------------------------------
s1_x, s1_w = 498.0, 124.0
s1_cx = s1_x + s1_w / 2.0  # 560

# Step 1: R1 folds v3 -> v1 (y=6..70, h=64)
card_bg(s1_x, 6, s1_w, 64, style="paper", rx=0, sw=0.85)
d.math_text(s1_x + 6, 15, "1. R1: v_{3} → v_{1}", fs=10.2, bold=True, anchor="start", color="black")
d.wire([(s1_cx - 30, 34), (s1_cx + 30, 34)], arrow_end=False, color="red_c", sw=1.40)
d.math_text(s1_cx, 25, "C_{12}", fs=9.6, color="red_d")
mini_node(s1_cx - 30, 34, 8.6, "v_{2}", style="paper", fs=9.6)
mini_node(s1_cx + 30, 34, 8.6, "v'_{1}", style="paper_blue", fs=9.6)
d.math_text(s1_cx, 49, "c'_{1} = c_{1} + [3, 1, 3]", fs=9.8, color="black")
d.text(s1_cx, 60.5, "= [4, 3, 8]", fs=9.8, bold=False, color="black")

d.wire([(s1_cx, 70), (s1_cx, 78)], arrow_end=True, color="black", sw=0.90, arrow_size="xs")

# Step 2: R1 folds v'1 -> v2 (y=78..140, h=62)
card_bg(s1_x, 78, s1_w, 62, style="paper", rx=0, sw=0.85)
d.math_text(s1_x + 6, 87, "2. R1: v'_{1} → v_{2}", fs=10.2, bold=True, anchor="start", color="black")
mini_node(s1_x + 26, 105, 8.5, "v'_{2}", style="paper_blue", fs=9.6)
d.text(s1_x + 42, 105, "deg = 0", fs=10.0, italic=True, bold=False, anchor="start", color="black")
d.math_text(s1_cx, 120, "c'_{2} = c_{2} + [3, 4, 3]", fs=9.8, color="black")
d.text(s1_cx, 131.5, "= [4, 7, 7]", fs=9.8, bold=False, color="black")

d.wire([(s1_cx, 140), (s1_cx, 148)], arrow_end=True, color="black", sw=0.90, arrow_size="xs")

# Zero-crossing downward-growing LIFO Stack on right (x=634..680, w=46, Yellow A grouped with R0..RN!)
stk_x, stk_w = 634.0, 46.0
stk_cx = stk_x + stk_w / 2.0
d.text(stk_cx, 24, "LIFO", fs=10.0, bold=True, color="black")
d.text(stk_cx, 36, "Stack", fs=10.0, bold=True, color="black")

d.box(stk_x, 46, stk_w, 28, "", style="paper_yellow", sw=0.85)
d.math_text(stk_cx, 54.5, "v_{3} (R1)", fs=9.6, bold=False, color="black", layer="blocks")
d.text(stk_cx, 66.0, "1st in", fs=8.8, italic=True, color="gray_dark", layer="blocks")

d.box(stk_x, 74, stk_w, 28, "", style="paper_yellow", sw=1.15)
d.math_text(stk_cx, 82.5, "v_{1} (R1)", fs=9.6, bold=False, color="black", layer="blocks")
d.text(stk_cx, 94.0, "top", fs=8.8, italic=True, color="black", layer="blocks")

# Authentic pure #000000 black feathered darts for Push & Pop!
d.wire([(s1_x + s1_w, 58), (stk_x, 58)], arrow_end=True, color="black", sw=0.90, arrow_size="xs")
d.wire([(s1_x + s1_w, 88), (stk_x, 88)], arrow_end=True, color="black", sw=0.90, arrow_size="xs")
d.wire([(stk_cx, 102), (stk_cx, 148)], arrow_end=True, color="black", sw=0.95, arrow_size="xs",
       label="Pop", label_pos=(stk_cx, 124), label_fs=9.6, label_color="black", mask_label=True)

# Step 3: R0 + Stack Back-Propagation (Priority 1 Green solution box!)
card_bg(498, 148, 182, 92, style="paper_green", rx=0, sw=0.95)
d.text(589, 158, "3. R0 & Back-Prop", fs=10.4, bold=True, color="black")
d.math_text(504, 173, "R0(v'_{2}): [4,7,7] → v_{2}=r0", fs=9.8, bold=False, anchor="start", color="black")
d.math_text(504, 188, "Pop v_{1}: [∞,3,8] → v_{1}=r1", fs=9.8, bold=False, anchor="start", color="black")
d.math_text(504, 203, "Pop v_{3}: [5,1,7] → v_{3}=r1", fs=9.8, bold=False, anchor="start", color="black")
d.box(504, 216, 170, 19, "Opt: 1 + 2 + 1 + 0 + 0 = 4", style="paper_green", fill="green_b", sw=0.80, fs=10.2, bold=True)

# Regular-weight Times New Roman subpanel captions (aligned y=247)
d.subpanel_caption(122, 247, "(a) PBQP Graph & Cost Matrices", fs=10.8, bold=False)
d.subpanel_caption(367, 247, "(b) Reduction Rules", fs=10.8, bold=False)
d.subpanel_caption(589, 247, "(c) Worked Trace & Back-Prop", fs=10.8, bold=False)

out_svg = os.path.join(os.path.dirname(__file__), "pbqp_explained.svg")
d.save(out_svg, auto_fit=True, pad=8)
print("Wrote", out_svg)
