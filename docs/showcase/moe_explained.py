"""
Mixture of Experts (MoE) Architecture, Sparse Top-K Routing & Expert Parallelism
— Prof. Christopher Batten Open-Canvas Academic Paper Style (Rev 2).

Double-column IEEE/MICRO/NeurIPS figure (~680x266 px, Times New Roman, cbatten.gpl):
  - NO top title/subtitle banner, NO decorative outer poster frames, NO prose footer cards.
  (a) Transformer MoE Layer (x -> [RMSNorm -> MHA -> + -> RMSNorm -> Sparse MoE FFN -> +] x L -> y)
      with both residual skip connections cleanly inside x L and sharp zoom callouts into (b).
  (b) Sparse Top-2 Routing (N=4 Experts): concrete 2-token trace (t1 Red -> E0 0.7, E2 0.3;
      t2 Blue -> E1 0.6, E2 0.4; E3 idle) through Router softmax(Wg x) and weighted Sigma combine.
  (c) Distributed Expert Parallelism (EP=2): Dev 0 (E0, E1) & Dev 1 (E2, E3) with Yellow A
      All-to-All Dispatch/Combine bars keeping Red/Blue strictly dedicated to tokens t1/t2.
"""
import math
import os
import re
import sys

SKILL_SCRIPTS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "skills", "batten-draw", "scripts"))
sys.path.insert(0, SKILL_SCRIPTS)
from batten_svg import BattenDiagram, PALETTE, fmt, xml_esc, est_text_width

d = BattenDiagram(
    width=680,
    height=266,
    font_mode="times",
    title="Mixture of Experts (MoE) Layer, Sparse Top-2 Routing, and Expert Parallelism",
    desc="Open-canvas Batten-style academic figure explaining Transformer MoE layer, sparse Top-2 token routing across N=4 experts, and Expert Parallelism All-to-All execution.",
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


def card_bg(x, y, w, h, style="neutral", rx=0.0, dashed=False, sw=1.0):
    d.box(x, y, w, h, "", style=style, rx=rx, dashed=dashed, sw=sw, layer="containers")


def sum_node(cx, cy, r=8.0, label="+", style="neutral", sw=1.0, fs=11.0):
    d.fsm_state(cx, cy, r=r, label=label, style=style, sw=sw, fs=fs, bold=True)


# ---------------------------------------------------------------------------
# PANEL (a): Transformer MoE Layer (Bottom-to-Top, x=8..146, y=6..238)
# Both residual skip taps cleanly INSIDE dashed x L scope (y=22..226)!
# ---------------------------------------------------------------------------
d.container(18, 22, 128, 204, title="× L", style="neutral", dashed=True,
            fill="none", stroke="gray_divider", sw=0.95, title_pos="top-left", fs=10.2, bold=True)

cx_a = 88.0
bw_a = 98.0
bx_a = cx_a - bw_a / 2.0  # 39..137

# Clean vertical rhythm with >=14px stems around both residual tap dots!
n1   = d.box(bx_a, 190, bw_a, 18, "RMSNorm",         style="gray_bg",   sw=0.9,  fs=10.2)
mha  = d.box(bx_a, 158, bw_a, 22, "Multi-Head Attn", style="neutral",   sw=1.0,  fs=10.4, bold=True)
add1 = (cx_a, 141.0)
n2   = d.box(bx_a, 98,  bw_a, 18, "RMSNorm",         style="gray_bg",   sw=0.9,  fs=10.2)
moe  = d.box(bx_a, 54,  bw_a, 34, "Sparse MoE\nFFN", style="interface", sw=1.25, fs=10.6, bold=True, line_height=1.12)
add2 = (cx_a, 37.0)

sum_node(add1[0], add1[1], r=7.5, label="+")
sum_node(add2[0], add2[1], r=7.5, label="+")

# Vertical backbone arrows (bottom -> top)
d.wire([(cx_a, 238), (cx_a, 208)], arrow_end=True, sw=1.05, arrow_size="xs")
d.text(cx_a + 10, 235, "x", fs=10.8, italic=True, bold=True, anchor="start")
d.wire([(cx_a, 190), (cx_a, 180)], arrow_end=True, sw=1.05, arrow_size="xs")
d.wire([(cx_a, 158), (cx_a, 148.5)], arrow_end=True, sw=1.05, arrow_size="xs")
# Generous 17.5px stem between lower + (133.5) and upper RMSNorm (116) -> dot at 126 clears arrowhead (116..120.8) & circle!
d.wire([(cx_a, 133.5), (cx_a, 116)], arrow_end=True, sw=1.05, arrow_size="xs")
d.wire([(cx_a, 98),  (cx_a, 88)], arrow_end=True, sw=1.05, arrow_size="xs")
d.wire([(cx_a, 54),  (cx_a, 44.5)], arrow_end=True, sw=1.05, arrow_size="xs")
d.wire([(cx_a, 29.5), (cx_a, 10)], arrow_end=True, sw=1.05, arrow_size="xs")
d.text(cx_a + 10, 13, "y", fs=10.8, italic=True, bold=True, anchor="start")

# Both residual skip connections cleanly INSIDE dashed x L box (y=22..226)!
skip_x = 27.0
d.dot(cx_a, 218, r=2.0)
d.wire([(cx_a, 218), (skip_x, 218), (skip_x, add1[1]), (add1[0] - 7.5, add1[1])], arrow_end=True, sw=0.95, arrow_size="xs")
d.dot(cx_a, 126, r=2.0)
d.wire([(cx_a, 126), (skip_x, 126), (skip_x, add2[1]), (add2[0] - 7.5, add2[1])], arrow_end=True, sw=0.95, arrow_size="xs")


# ---------------------------------------------------------------------------
# PANEL (b): Sparse Top-2 Routing Inside MoE FFN (x=176..464, w=288, y=10..238)
# Sharp rx=0 container matches Sparse MoE FFN so zoom lines terminate exact on corners!
# ---------------------------------------------------------------------------
card_bg(176, 10, 288, 228, style="interface", rx=0, sw=1.15)

# Pure Times-native equation (ZERO Unicode U+2208 fallback — true bold Times New Roman!)
math_text(320, 22, "y = Σ_{i=1..K} g_{i}(x) · E_{i}(x)   (Top-2 of N=4)", fs=10.8, bold=True, color="orange_d")

# Zoom callout lines meeting exact sharp corners of Sparse MoE FFN & Panel (b)!
d.zoom_callout(
    (moe.right_x, moe.y),
    (moe.right_x, moe.bottom_y),
    (176, 10),
    (176, 238),
    color="orange_d", sw=0.85, dashed=True,
)

# 1. Input Token Column (t1 Red, t2 Blue) aligned directly to Router for ZERO-dogleg straight arrows!
t1 = d.box(184, 100, 24, 22, "", style="highlight", rx=2, sw=1.05)
math_text(196, 111, "t_{1}", fs=10.6, bold=True, color="red_d", layer="blocks")
t2 = d.box(184, 134, 24, 22, "", style="control",   rx=2, sw=1.05)
math_text(196, 145, "t_{2}", fs=10.6, bold=True, color="blue_d", layer="blocks")
d.text(196, 89, "Tokens", fs=9.8, italic=True, color="gray_dark")

# 2. Router / Gate Block at x=220..280 (w=60, y=94..162, rounded Yellow A transform)
rtr = d.tool_box(220, 94, 60, 68, "", verify=False, style="tool", rx=5, sw=1.05)
d.text(250, 109, "Router", fs=10.8, bold=True, layer="blocks")
d.text(250, 123, "Top-2", fs=10.2, bold=True, color="yellow_d", layer="blocks")
math_text(250, 137, "softmax", fs=9.8, italic=True, layer="blocks")
math_text(250, 150, "(W_{g} x)", fs=9.8, italic=True, layer="blocks")

# Straight horizontal Token -> Router arrows (zero doglegs!)
d.wire([t1.right(), (220, 111)], arrow_end=True, color="red_c", sw=1.25, arrow_size="xs")
d.wire([t2.right(), (220, 145)], arrow_end=True, color="ctrl_blue", sw=1.25, arrow_size="xs")

# 3. Four Expert FFN Blocks stacked vertically at x=326..388 (w=62, h=34)
ex_x, ex_w, ex_h = 326, 62, 34
e_ys = [40, 88, 138, 186]
e_specs = [
    ("FFN E_{0}", "t_{1}",       "sram",    False, "red_d"),
    ("FFN E_{1}", "t_{2}",       "sram",    False, "blue_d"),
    ("FFN E_{2}", "t_{1}, t_{2}","green_b", False, "black"),
    ("FFN E_{3}", "idle",        "gray_bg", True,  "gray_dark"),
]
experts = []
for idx, (ey, (etitle, esub, est, edash, esub_c)) in enumerate(zip(e_ys, e_specs)):
    nd = d.box(ex_x, ey, ex_w, ex_h, "", style=est, dashed=edash, sw=1.0)
    math_text(ex_x + ex_w / 2.0, ey + 11.5, etitle, fs=10.4, bold=True, layer="blocks")
    math_text(ex_x + ex_w / 2.0, ey + 24.5, esub,   fs=9.6, bold=(idx < 3), italic=(idx == 3), color=esub_c, layer="blocks")
    experts.append(nd)

# Clean orthogonal Top-2 routed dispatch wires:
# Red bus x=292, Blue bus x=302, Weights centered cleanly at x=314 (12px clear of blue wire & Expert edge!)
# Red Router exit at y=111 -> E0 (y=57) and E2 top-port (y=149)
d.wire([(280, 111), (292, 111), (292, 57),  (ex_x, 57)],  arrow_end=True, color="red_c", sw=1.35, arrow_size="xs")
d.dot(292, 111, color="red_c", r=2.0)
d.wire([(292, 111), (292, 149), (ex_x, 149)], arrow_end=True, color="red_c", sw=1.35, arrow_size="xs")
d.text(314, 49.5,  "0.7", fs=9.6, bold=True, color="red_d")
d.text(314, 141.5, "0.3", fs=9.6, bold=True, color="red_d")

# Blue Router exit at y=135 (14px clean gap ABOVE red crossing at y=149!) -> E1 (y=105) and E2 bot-port (y=163)
d.wire([(280, 135), (302, 135), (302, 105), (ex_x, 105)], arrow_end=True, color="ctrl_blue", sw=1.35, arrow_size="xs")
d.dot(302, 135, color="ctrl_blue", r=2.0)
d.wire([(302, 135), (302, 163), (ex_x, 163)], arrow_end=True, color="ctrl_blue", sw=1.35, arrow_size="xs")
d.text(314, 97.5,  "0.6", fs=9.6, bold=True, color="blue_d")
d.text(314, 172.5, "0.4", fs=9.6, bold=True, color="blue_d")

# 4. Weighted Combine Nodes (Sigma) and Final Token Outputs (y1 Red, y2 Blue)
# Red Sigma at (420, 86), Blue Sigma at (420, 163) -> ZERO stubby backward arrowheads!
sum1_xy = (420.0, 86.0)
sum2_xy = (420.0, 163.0)
sr = 9.0
sum_node(sum1_xy[0], sum1_xy[1], r=sr, label="Σ", style="highlight", sw=1.05, fs=10.8)
sum_node(sum2_xy[0], sum2_xy[1], r=sr, label="Σ", style="control",   sw=1.05, fs=10.8)

# Outputs y1, y2
y1 = d.box(436, 75,  22, 22, "", style="highlight", rx=2, sw=1.05)
math_text(447, 86, "y_{1}", fs=10.6, bold=True, color="red_d", layer="blocks")
y2 = d.box(436, 152, 22, 22, "", style="control",   rx=2, sw=1.05)
math_text(447, 163, "y_{2}", fs=10.6, bold=True, color="blue_d", layer="blocks")

# Exact circumference entry points for Red Sigma (dy = ±4 -> dx = sqrt(81 - 16) = 8.06 -> x = 411.94, clean 10px stub from x=402!)
red_cx_hit = sum1_xy[0] - math.sqrt(sr * sr - 16.0)
d.wire([(ex_x + ex_w, 57),  (402, 57),  (402, 82), (red_cx_hit, 82)], arrow_end=True, color="red_c", sw=1.25, arrow_size="xs")
d.wire([(ex_x + ex_w, 149), (402, 149), (402, 90), (red_cx_hit, 90)], arrow_end=True, color="red_c", sw=1.25, arrow_size="xs")

# Blue Sigma: E2 blue enters DEAD STRAIGHT horizontally (388->411, y=163); E1 blue drops cleanly into TOP (x=420, y=105->154)!
# Note Red Sigma bottom is y=95 -> 10px clean vertical gap above E1 wire at y=105!
d.wire([(ex_x + ex_w, 163), (sum2_xy[0] - sr, 163)], arrow_end=True, color="ctrl_blue", sw=1.25, arrow_size="xs")
d.wire([(ex_x + ex_w, 105), (sum2_xy[0], 105), (sum2_xy[0], sum2_xy[1] - sr)], arrow_end=True, color="ctrl_blue", sw=1.25, arrow_size="xs")

# Sigma -> y1, y2 arrows
d.wire([(sum1_xy[0] + sr, sum1_xy[1]), (y1.x, y1.cy)], arrow_end=True, color="red_c", sw=1.25, arrow_size="xs")
d.wire([(sum2_xy[0] + sr, sum2_xy[1]), (y2.x, y2.cy)], arrow_end=True, color="ctrl_blue", sw=1.25, arrow_size="xs")

# Compact sparse-compute ratio tucked cleanly in lower-left pocket
d.text(250, 212, "50% FFN active\n(K / N = 2 / 4)", fs=9.8, italic=True, color="gray_dark", line_height=1.15)


# Subtle vertical dashed divider between (b) and (c)
d.wire([(476, 10), (476, 238)], arrow_end=False, color="gray_mid", sw=0.75, dashed=True)


# ---------------------------------------------------------------------------
# PANEL (c): Expert Parallelism (EP = 2 Devices, x=486..674, y=10..238)
# Yellow A collective bars keep Red/Blue strictly reserved for tokens t1/t2!
# ---------------------------------------------------------------------------
d0_x, d1_x, dw = 488, 588, 86
d0_cx, d1_cx = d0_x + dw / 2.0, d1_x + dw / 2.0  # 531, 631

d.stage_band(d0_x, 10, dw, 228, title="", band="gray")
d.stage_band(d1_x, 10, dw, 228, title="", band="gray")

# Device headers + home input tokens
d.box(d0_x, 10, dw, 24, "", style="neutral", sw=1.05)
math_text(d0_cx, 22, "Dev 0  (t_{1})", fs=10.5, bold=True, color="red_d", layer="blocks")
d.box(d1_x, 10, dw, 24, "", style="neutral", sw=1.05)
math_text(d1_cx, 22, "Dev 1  (t_{2})", fs=10.5, bold=True, color="blue_d", layer="blocks")

# Step 1: All-to-All Dispatch bar (Yellow A tool/collective primitive!)
d.tool_box(d0_x, 54, 186, 24, "All-to-All (Dispatch)", verify=False, style="tool", rx=4, sw=1.1, fs=10.5, bold=True)

d.wire([(d0_cx, 34), (d0_cx, 54)], arrow_end=True, color="red_c", sw=1.25, arrow_size="xs")
d.wire([(d1_cx, 34), (d1_cx, 54)], arrow_end=True, color="ctrl_blue", sw=1.25, arrow_size="xs")

# Step 2: Parallel Local Expert Shards on Dev 0 (E0, E1) & Dev 1 (E2, E3)
d.box(d0_x + 4, 102, 37, 36, "", style="sram", sw=1.0)
math_text(d0_x + 22.5, 113, "E_{0}", fs=10.4, bold=True, layer="blocks")
math_text(d0_x + 22.5, 127, "(t_{1})", fs=9.8, bold=True, color="red_d", layer="blocks")

d.box(d0_x + 45, 102, 37, 36, "", style="sram", sw=1.0)
math_text(d0_x + 63.5, 113, "E_{1}", fs=10.4, bold=True, layer="blocks")
math_text(d0_x + 63.5, 127, "(t_{2})", fs=9.8, bold=True, color="blue_d", layer="blocks")

d.box(d1_x + 4, 102, 39, 36, "", style="green_b", sw=1.0)
math_text(d1_x + 23.5, 113, "E_{2}", fs=10.4, bold=True, layer="blocks")
math_text(d1_x + 23.5, 127, "t_{1}, t_{2}", fs=9.4, bold=True, color="black", layer="blocks")

d.box(d1_x + 47, 102, 35, 36, "", style="gray_bg", dashed=True, sw=0.9)
math_text(d1_x + 64.5, 113, "E_{3}", fs=10.2, bold=True, color="gray_dark", layer="blocks")
d.text(d1_x + 64.5, 127, "idle", fs=9.2, italic=True, color="gray_dark", layer="blocks")

# Dispatch -> Experts
d.wire([(d0_x + 22.5, 78), (d0_x + 22.5, 102)], arrow_end=True, color="red_c", sw=1.2, arrow_size="xs")
d.wire([(d0_x + 63.5, 78), (d0_x + 63.5, 102)], arrow_end=True, color="ctrl_blue", sw=1.2, arrow_size="xs")
d.wire([(d1_x + 17.0, 78), (d1_x + 17.0, 102)], arrow_end=True, color="red_c", sw=1.2, arrow_size="xs")
d.wire([(d1_x + 30.0, 78), (d1_x + 30.0, 102)], arrow_end=True, color="ctrl_blue", sw=1.2, arrow_size="xs")

# Step 3: All-to-All Combine bar (Yellow A tool/collective primitive!)
d.tool_box(d0_x, 162, 186, 24, "All-to-All (Combine)", verify=False, style="tool", rx=4, sw=1.1, fs=10.5, bold=True)

# Experts -> Combine
d.wire([(d0_x + 22.5, 138), (d0_x + 22.5, 162)], arrow_end=True, color="red_c", sw=1.2, arrow_size="xs")
d.wire([(d0_x + 63.5, 138), (d0_x + 63.5, 162)], arrow_end=True, color="ctrl_blue", sw=1.2, arrow_size="xs")
d.wire([(d1_x + 17.0, 138), (d1_x + 17.0, 162)], arrow_end=True, color="red_c", sw=1.2, arrow_size="xs")
d.wire([(d1_x + 30.0, 138), (d1_x + 30.0, 162)], arrow_end=True, color="ctrl_blue", sw=1.2, arrow_size="xs")

# Step 4: Home Weighted Outputs y1 (Dev 0) & y2 (Dev 1)
d.wire([(d0_cx, 186), (d0_cx, 210)], arrow_end=True, color="red_c", sw=1.25, arrow_size="xs")
d.wire([(d1_cx, 186), (d1_cx, 210)], arrow_end=True, color="ctrl_blue", sw=1.25, arrow_size="xs")

d.box(d0_x, 210, dw, 28, "", style="highlight", sw=1.05)
math_text(d0_cx, 224, "y_{1} = Σ g_{i}E_{i}(t_{1})", fs=10.0, bold=True, color="red_d", layer="blocks")
d.box(d1_x, 210, dw, 28, "", style="control", sw=1.05)
math_text(d1_cx, 224, "y_{2} = Σ g_{i}E_{i}(t_{2})", fs=10.0, bold=True, color="blue_d", layer="blocks")


# ---------------------------------------------------------------------------
# Flush Open-Paper Subpanel Captions
# ---------------------------------------------------------------------------
d.subpanel_caption(82,  246, "(a) Transformer MoE Layer", fs=10.8, bold=True)
d.subpanel_caption(320, 246, "(b) Sparse Top-2 Routing (N = 4 Experts)", fs=10.8, bold=True)
d.subpanel_caption(581, 246, "(c) Expert Parallelism (EP = 2)", fs=10.8, bold=True)

out_svg = os.path.join(os.path.dirname(__file__), "moe_explained.svg")
d.save(out_svg, auto_fit=True, pad=8)
print("Wrote", out_svg)
