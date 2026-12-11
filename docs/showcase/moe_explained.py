"""
Mixture of Experts (MoE) — V3 Sleek Prof. Christopher Batten Academic Paper Style.

Double-column IEEE/MICRO/ISCA figure (~672x256 px, Times New Roman, Inkscape feathered darts):
  - White-first restraint: crisp #ffffff / #f2f2f2 hairline blocks (sw=0.85px, rx=0, uniform #000000 borders)
  - Strict Batten color priority ladder (White/Gray -> 1. Green -> 2. Blue -> 3. Yellow -> 4. Orange -> 5. Red):
      * Token t1 = Priority 1 Green (paper_green / green_c / green_d)
      * Token t2 = Priority 2 Blue  (paper_blue  / ctrl_blue)
      * Zero unmotivated Red (no errors/hazards in nominal MoE forward pass)
  - Typographic lightness: ~90% regular-weight pure #000000 text (UE-CGRA / big.VLITTLE style)
  - Organic UE-CGRA curved zoom callout (●───➤) from sole shaded focal block (Sparse MoE FFN) into (b)
  - Single-crossing Router fan-out + symmetric cardinal top/left entries on both Σ combine nodes
  - Embedded micro-token slot strips inside experts + slim XLOOPS-style All-to-All crossbars
"""
import os
import sys

SKILL_SCRIPTS = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "skills", "batten-draw", "scripts")
)
sys.path.insert(0, SKILL_SCRIPTS)
from batten_svg import BattenDiagram, PALETTE, accent_tier, fmt

T1 = accent_tier(1)  # Priority 1: Green (paper_green, green_a, green_c, green_d)
T2 = accent_tier(2)  # Priority 2: Blue  (paper_blue,  blue_a,  ctrl_blue, ctrl_blue)

d = BattenDiagram(
    width=676,
    height=252,
    font_mode="times",
    arrow_style="dart",
    title="Mixture of Experts (MoE) Layer, Sparse Top-2 Routing, and Expert Parallelism",
    desc="Sleek white-first Batten-style academic figure explaining Transformer MoE layer, sparse Top-2 token routing across N=4 experts, and Expert Parallelism All-to-All execution using Batten Green/Blue color priority.",
)


def sum_circle(cx, cy, r=8.0, label="Σ", fs=10.5, fill="white", stroke="black", sw=0.9):
    fc = PALETTE.get(fill, fill)
    sc = PALETTE.get(stroke, stroke)
    d.add_raw(
        f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" fill="{fc}" stroke="{sc}" stroke-width="{fmt(sw)}"/>',
        layer="blocks",
        bbox=(cx - r, cy - r, cx + r, cy + r),
    )
    d.text(cx, cy, label, fs=fs, bold=False, color="black", layer="blocks")


def token_chip(x, y, w, h, markup, style, sw=0.85, fs=10.5):
    node = d.box(x, y, w, h, "", style=style, sw=sw, rx=0)
    d.math_text(node.cx, node.cy, markup, fs=fs, color="black", layer="blocks")
    return node


def expert_block(x, y, w, h, idx, active_slots, idle=False):
    """Crisp white hairline FFN Expert block with embedded micro-token slot strip."""
    if idle:
        node = d.box(x, y, w, h, "", style="paper_gray", dashed=True, sw=0.80, rx=0)
        d.math_text(node.cx, node.y + 11.5, f"FFN E_{{{idx}}}", fs=10.5, color="gray_dark", layer="blocks")
        d.text(node.cx, node.y + 24.5, "idle", fs=9.5, italic=True, color="gray_dark", layer="blocks")
        return node

    node = d.box(x, y, w, h, "", style="paper", sw=0.85, rx=0)
    d.math_text(node.cx, node.y + 11.5, f"FFN E_{{{idx}}}", fs=10.5, color="black", layer="blocks")
    sw_cell, sh_cell = 18.0, 10.5
    gx = node.cx - sw_cell
    gy = node.y + h - sh_cell - 4.0
    hl = {}
    lbls = []
    for s_i, tok in enumerate(active_slots):
        if tok == "t1":
            hl[s_i] = T1["fill"]
            lbls.append("t_{1}")
        elif tok == "t2":
            hl[s_i] = T2["fill"]
            lbls.append("t_{2}")
        else:
            hl[s_i] = "gray_bg"
            lbls.append("–")
    d.micro_tokens(gx, gy, n=2, cell_w=sw_cell, cell_h=sh_cell, highlights=hl, labels=lbls, fs=8.5, sw=0.65)
    return node


# ===========================================================================
# PANEL (a): Transformer MoE Layer  [x = 12..144] — Monochrome + Sole Shaded Focal Block
# ===========================================================================
a_cx = 84.0
a_bw = 94.0
a_bx = a_cx - a_bw / 2.0  # 37..131
skip_x = 22.0

# Dashed layer repeat scope (× L) aligned cleanly with Panel (b)/(c) top y=14, ending at y=212
d.container(12, 14, 132, 198, "", style="neutral", dashed=True,
            fill="none", stroke="gray_divider", sw=0.80, rx=0)
d.math_text(138, 25, "× L", fs=10.2, anchor="end", color="black", layer="annotations")

# Input x cleanly outside below the y=212 dashed scope
d.wire([(a_cx, 224), (a_cx, 193)], arrow_end=True, color="black", sw=0.90, arrow_size="xs")
d.math_text(a_cx + 9, 219.5, "x", fs=10.8, color="black")

# Sub-block 1: pure white RMSNorm -> Multi-Head Attn -> (+)
norm1 = d.box(a_bx, 173, a_bw, 20, "RMSNorm", style="paper", sw=0.85, fs=10.5)
d.connect(norm1.n, (a_cx, 163), arrow_end=True, sw=0.90, arrow_size="xs")

mha = d.box(a_bx, 139, a_bw, 24, "Multi-Head Attn", style="paper", sw=0.85, fs=10.5)
d.connect(mha.n, (a_cx, 130.5), arrow_end=True, sw=0.90, arrow_size="xs")
sum_circle(a_cx, 123, r=7.5, label="+", fs=11.0)

# Residual skip 1
d.dot(a_cx, 203, r=1.8)
d.wire([(a_cx, 203), (skip_x, 203), (skip_x, 123), (a_cx - 7.5, 123)],
       arrow_end=True, color="black", sw=0.85, arrow_size="xs")

# Sub-block 2: pure white RMSNorm -> SOLE shaded Sparse MoE FFN -> (+)
d.wire([(a_cx, 115.5), (a_cx, 103)], arrow_end=True, color="black", sw=0.90, arrow_size="xs")
norm2 = d.box(a_bx, 83, a_bw, 20, "RMSNorm", style="paper", sw=0.85, fs=10.5)
d.connect(norm2.n, (a_cx, 74), arrow_end=True, sw=0.90, arrow_size="xs")

moe_blk = d.box(a_bx, 44, a_bw, 30, "Sparse MoE\nFFN", style="paper_gray", sw=1.35, fs=10.8, bold=True)
d.connect(moe_blk.n, (a_cx, 35.5), arrow_end=True, sw=0.90, arrow_size="xs")
sum_circle(a_cx, 28, r=7.5, label="+", fs=11.0)

# Residual skip 2
d.dot(a_cx, 109.5, r=1.8)
d.wire([(a_cx, 109.5), (skip_x, 109.5), (skip_x, 28), (a_cx - 7.5, 28)],
       arrow_end=True, color="black", sw=0.85, arrow_size="xs")

# Output y cleanly outside above the y=14 dashed scope
d.wire([(a_cx, 20.5), (a_cx, 2)], arrow_end=True, color="black", sw=0.90, arrow_size="xs")
d.math_text(a_cx + 9, 8, "y", fs=10.8, color="black")


# ===========================================================================
# PANEL (b): Sparse Top-2 Routing (N = 4 Experts)  [x = 180..460]
# ===========================================================================
pb = d.container(180, 14, 280, 206, "", style="neutral", dashed=False,
                 fill="white", stroke="black", sw=1.20, rx=0)

# Organic UE-CGRA curved zoom callout arrow (●───➤) kissing Panel (b)'s border flush at x=179.4
d.callout_arrow(
    src=(moe_blk.right_x - 6, moe_blk.cy),
    dst=(pb.x - 0.6, 59),
    c1=(152, 50),
    c2=(163, 66),
    dot_r=2.3,
    color="black",
    sw=1.25,
    arrow_size="md",
)

# Clean centered publication math equation at top of (b)
d.math_text(pb.cx, 28, "y = Σ_{i=1..K} g_{i}(x) · E_{i}(x)   (Top-2 of N = 4)", fs=10.4, color="black")

# Input token chips t1 (Priority 1 Green) & t2 (Priority 2 Blue) — uniform crisp #000000 hairlines!
d.text(200, 77, "Tokens", fs=9.5, italic=True, color="gray_dark")
t1 = token_chip(190, 86, 22, 22, "t_{1}", style=T1["style"], sw=0.85, fs=10.5)   # cy = 97
t2 = token_chip(190, 130, 22, 22, "t_{2}", style=T2["style"], sw=0.85, fs=10.5)  # cy = 141

# Router block — sharp crisp white hairline block
router = d.box(226, 86, 54, 70, "", style="paper", sw=0.85, rx=0)
d.text(router.cx, 101, "Router", fs=10.8, bold=True, color="black", layer="blocks")
d.text(router.cx, 117, "Top-2", fs=10.0, color="black", layer="blocks")
d.math_text(router.cx, 132, "softmax", fs=9.5, color="gray_dark", layer="blocks")
d.math_text(router.cx, 144, "(W_{g} x)", fs=9.5, color="gray_dark", layer="blocks")

# Token wires into Router
d.connect(t1.e, (router.x, t1.cy), color=T1["wire"], sw=1.05, arrow_size="xs")
d.connect(t2.e, (router.x, t2.cy), color=T2["wire"], sw=1.05, arrow_size="xs")

# 4 Experts (strictly aligned x = 326, w = 64, h = 36, 8px vertical gap!)
ex_x, ex_w, ex_h = 326.0, 64.0, 36.0
e0 = expert_block(ex_x, 42,  ex_w, ex_h, 0, ["t1", None])  # cy = 60
e1 = expert_block(ex_x, 86,  ex_w, ex_h, 1, [None, "t2"])  # cy = 104
e2 = expert_block(ex_x, 130, ex_w, ex_h, 2, ["t1", "t2"])  # top=142, bot=156
e3 = expert_block(ex_x, 174, ex_w, ex_h, 3, [], idle=True)

# Sparse note tucked cleanly in lower-left pocket of (b)
d.text(236, 186, "50% active", fs=9.5, italic=True, color="gray_dark")
d.math_text(236, 198, "(K / N = 2 / 4)", fs=9.5, color="gray_dark")

# Single-crossing Router fan-out: blue trunk x=292, green trunk x=301!
tx_t2 = 292.0
tx_t1 = 301.0

# t1 (Green): exits straight at y=97 -> trunk x=301 -> E0 (y=60, 0.7) & E2 top-port (y=142, 0.3)
d.wire([(router.right_x, t1.cy), (tx_t1, t1.cy)], arrow_end=False, color=T1["wire"], sw=1.05)
d.dot(tx_t1, t1.cy, color=T1["wire"], r=1.8)
d.wire([(tx_t1, t1.cy), (tx_t1, e0.cy), (e0.x, e0.cy)], arrow_end=True, color=T1["wire"], sw=1.05, arrow_size="xs",
       label="0.7", label_pos=(314, e0.cy - 7.5), label_fs=9.5, label_color=T1["label"])
d.wire([(tx_t1, t1.cy), (tx_t1, e2.y + 12), (e2.x, e2.y + 12)], arrow_end=True, color=T1["wire"], sw=1.05, arrow_size="xs",
       label="0.3", label_pos=(314, e2.y + 4.5), label_fs=9.5, label_color=T1["label"])

# t2 (Blue): exits straight at y=141 -> trunk x=292 -> E1 (y=104, 0.6) & E2 bot-port (y=156, 0.4)
d.wire([(router.right_x, t2.cy), (tx_t2, t2.cy)], arrow_end=False, color=T2["wire"], sw=1.05)
d.dot(tx_t2, t2.cy, color=T2["wire"], r=1.8)
d.wire([(tx_t2, t2.cy), (tx_t2, e1.cy), (e1.x, e1.cy)], arrow_end=True, color=T2["wire"], sw=1.05, arrow_size="xs",
       label="0.6", label_pos=(314, e1.cy - 7.5), label_fs=9.5, label_color=T2["label"])
d.wire([(tx_t2, t2.cy), (tx_t2, e2.y + 26), (e2.x, e2.y + 26)], arrow_end=True, color=T2["wire"], sw=1.05, arrow_size="xs",
       label="0.4", label_pos=(314, e2.y + 34), label_fs=9.5, label_color=T2["label"])

# Weighted Σ combine nodes — symmetric cardinal top + left entries & uniform #000000 borders!
s1_cx, s1_cy, sr = 415.0, 82.0, 8.0
s2_cx, s2_cy = 415.0, e2.y + 26.0  # y = 156.0
sum_circle(s1_cx, s1_cy, r=sr, label="Σ", fs=10.5, fill="white", stroke="black", sw=0.90)
sum_circle(s2_cx, s2_cy, r=sr, label="Σ", fs=10.5, fill="white", stroke="black", sw=0.90)

# Green Σ: E0 -> top pole (415, 74) and E2 -> left pole (407, 82)
d.wire([(e0.right_x, e0.cy), (s1_cx, e0.cy), (s1_cx, s1_cy - sr)],
       arrow_end=True, color=T1["wire"], sw=1.00, arrow_size="xs")
d.wire([(e2.right_x, e2.y + 12), (401, e2.y + 12), (401, s1_cy), (s1_cx - sr, s1_cy)],
       arrow_end=True, color=T1["wire"], sw=1.00, arrow_size="xs")

# Blue Σ: E1 -> top pole (415, 148) and E2 -> left pole (407, 156)
d.wire([(e1.right_x, e1.cy), (s2_cx, e1.cy), (s2_cx, s2_cy - sr)],
       arrow_end=True, color=T2["wire"], sw=1.00, arrow_size="xs")
d.wire([(e2.right_x, s2_cy), (s2_cx - sr, s2_cy)],
       arrow_end=True, color=T2["wire"], sw=1.00, arrow_size="xs")

# Output chips y1 (Green) & y2 (Blue) — uniform #000000 hairlines!
y1 = token_chip(432, s1_cy - 11, 22, 22, "y_{1}", style=T1["style"], sw=0.85, fs=10.5)
y2 = token_chip(432, s2_cy - 11, 22, 22, "y_{2}", style=T2["style"], sw=0.85, fs=10.5)
d.wire([(s1_cx + sr, s1_cy), (y1.x, s1_cy)], arrow_end=True, color=T1["wire"], sw=1.05, arrow_size="xs")
d.wire([(s2_cx + sr, s2_cy), (y2.x, s2_cy)], arrow_end=True, color=T2["wire"], sw=1.05, arrow_size="xs")


# ===========================================================================
# PANEL (c): Expert Parallelism (EP = 2)  [x = 480..668]
# ===========================================================================
d0_x, d1_x, dw = 480.0, 580.0, 88.0
d0_cx, d1_cx = d0_x + dw / 2.0, d1_x + dw / 2.0
tot_w = (d1_x + dw) - d0_x  # 188 px

# Ultra-subtle borderless device column bands
d.stage_band(d0_x, 14, dw, 206, "", band="gray")
d.stage_band(d1_x, 14, dw, 206, "", band="gray")

# Device headers
dev0 = d.box(d0_x, 14, dw, 22, "", style="paper", sw=0.85, rx=0)
d.math_text(dev0.cx, dev0.cy, "Dev 0 (t_{1})", fs=10.5, bold=True, color="black", layer="blocks")
dev1 = d.box(d1_x, 14, dw, 22, "", style="paper", sw=0.85, rx=0)
d.math_text(dev1.cx, dev1.cy, "Dev 1 (t_{2})", fs=10.5, bold=True, color="black", layer="blocks")

# Slim sharp-cornered All-to-All (Dispatch) crossbar ribbon
disp = d.box(d0_x, 54, tot_w, 22, "All-to-All (Dispatch)", style="paper", sw=0.95, fs=10.5)
d.connect(dev0.s, (d0_cx, disp.y), color=T1["wire"], sw=1.05, arrow_size="xs")
d.connect(dev1.s, (d1_cx, disp.y), color=T2["wire"], sw=1.05, arrow_size="xs")

# Sharded Local Experts (E0, E1 on Dev 0; E2, E3 on Dev 1)
c_ey, c_eh, c_ew = 98.0, 38.0, 40.0
ce0 = d.box(d0_x + 2,       c_ey, c_ew, c_eh, "", style="paper", sw=0.85)
d.math_text(ce0.cx, c_ey + 12, "E_{0}", fs=10.5, color="black", layer="blocks")
d.micro_tokens(ce0.cx - 10, c_ey + 22, n=1, cell_w=20, cell_h=10.5, highlights={0: T1["fill"]}, labels=["t_{1}"], fs=8.5, sw=0.65)

ce1 = d.box(d0_x + dw - 42, c_ey, c_ew, c_eh, "", style="paper", sw=0.85)
d.math_text(ce1.cx, c_ey + 12, "E_{1}", fs=10.5, color="black", layer="blocks")
d.micro_tokens(ce1.cx - 10, c_ey + 22, n=1, cell_w=20, cell_h=10.5, highlights={0: T2["fill"]}, labels=["t_{2}"], fs=8.5, sw=0.65)

ce2 = d.box(d1_x + 2,       c_ey, c_ew, c_eh, "", style="paper", sw=0.85)
d.math_text(ce2.cx, c_ey + 12, "E_{2}", fs=10.5, color="black", layer="blocks")
d.micro_tokens(ce2.cx - 16, c_ey + 22, n=2, cell_w=16, cell_h=10.5, highlights={0: T1["fill"], 1: T2["fill"]}, labels=["t_{1}", "t_{2}"], fs=8.2, sw=0.65)

ce3 = d.box(d1_x + dw - 42, c_ey, c_ew, c_eh, "", style="paper_gray", dashed=True, sw=0.80)
d.math_text(ce3.cx, c_ey + 12, "E_{3}", fs=10.5, color="gray_dark", layer="blocks")
d.text(ce3.cx, c_ey + 26, "idle", fs=9.0, italic=True, color="gray_dark", layer="blocks")

# Dispatch -> Local Experts wires (centered exactly over E2 micro-token slots at x=594 and x=610)
e2_t1_x = ce2.cx - 8.0
e2_t2_x = ce2.cx + 8.0
d.wire([(ce0.cx, disp.bottom_y), (ce0.cx, ce0.y)], arrow_end=True, color=T1["wire"], sw=1.05, arrow_size="xs")
d.wire([(ce1.cx, disp.bottom_y), (ce1.cx, ce1.y)], arrow_end=True, color=T2["wire"], sw=1.05, arrow_size="xs")
d.wire([(e2_t1_x, disp.bottom_y), (e2_t1_x, ce2.y)], arrow_end=True, color=T1["wire"], sw=1.05, arrow_size="xs")
d.wire([(e2_t2_x, disp.bottom_y), (e2_t2_x, ce2.y)], arrow_end=True, color=T2["wire"], sw=1.05, arrow_size="xs")

# Slim All-to-All (Combine) crossbar ribbon
comb = d.box(d0_x, 158, tot_w, 22, "All-to-All (Combine)", style="paper", sw=0.95, fs=10.5)
d.wire([(ce0.cx, ce0.bottom_y), (ce0.cx, comb.y)], arrow_end=True, color=T1["wire"], sw=1.05, arrow_size="xs")
d.wire([(ce1.cx, ce1.bottom_y), (ce1.cx, comb.y)], arrow_end=True, color=T2["wire"], sw=1.05, arrow_size="xs")
d.wire([(e2_t1_x, ce2.bottom_y), (e2_t1_x, comb.y)], arrow_end=True, color=T1["wire"], sw=1.05, arrow_size="xs")
d.wire([(e2_t2_x, ce2.bottom_y), (e2_t2_x, comb.y)], arrow_end=True, color=T2["wire"], sw=1.05, arrow_size="xs")

# Home Weighted Outputs y1 & y2
out0 = d.box(d0_x, 196, dw, 24, "", style=T1["style"], sw=0.85, rx=0)
d.math_text(out0.cx, out0.cy, "y_{1} = Σ g_{i} · E_{i}(t_{1})", fs=9.8, color="black", layer="blocks")
out1 = d.box(d1_x, 196, dw, 24, "", style=T2["style"], sw=0.85, rx=0)
d.math_text(out1.cx, out1.cy, "y_{2} = Σ g_{i} · E_{i}(t_{2})", fs=9.8, color="black", layer="blocks")

d.connect((d0_cx, comb.bottom_y), out0.n, color=T1["wire"], sw=1.05, arrow_size="xs")
d.connect((d1_cx, comb.bottom_y), out1.n, color=T2["wire"], sw=1.05, arrow_size="xs")


# ===========================================================================
# Authentic Regular-Weight Times New Roman Subpanel Captions
# ===========================================================================
cap_y = 229.0
d.subpanel_caption(78,    cap_y, "(a) Transformer MoE Layer", fs=11.0, bold=False)
d.math_text(pb.cx,        cap_y, "(b) Sparse Top-2 Routing (N = 4)", fs=11.0, valign="top", color="black")
d.subpanel_caption(d0_x + tot_w / 2.0, cap_y, "(c) Expert Parallelism (EP = 2)", fs=11.0, bold=False)

out_svg = os.path.join(os.path.dirname(__file__), "moe_explained.svg")
d.save(out_svg, auto_fit=True, pad=8)
print("Wrote", out_svg)
