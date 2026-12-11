"""
Example 3 (V3.2 Academic Paper Microarchitecture — Times New Roman, Single-Column 3.5in Scale):
2-Lane Vectorized Loop Unit with Focused Red Delta Highlighting (Authentic XLOOPS Style).
Demonstrates paper-grade packing: Times New Roman regular-weight typography (bold <= 25%),
semantic cbatten.gpl grouping (Green L1 caches, Blue lanes & crossbars, Red proposed CIB/LSQ
deltas), pure #000000 black baseline datapath arrows, zero behind-box occlusion, connected IDQ,
and dedicated L1 I$ instruction feed cleanly routed up to Loop Dispatch.
"""
import os, sys
SCRIPT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
sys.path.insert(0, SCRIPT_DIR)
from batten_svg import BattenDiagram

d = BattenDiagram(
    width=384, height=364, font_mode="times", arrow_style="dart",
    title="Dual-Lane Vector Loop Unit (Paper Single-Column Example)",
    desc="Authentic V3.2 Batten paper-density microarchitecture showing tight packing, clean routing, and Red delta highlights."
)

# Outer chip boundary (pure white background; left channel x=16..28 carries dedicated L1 I$ -> Dispatch bus!)
d.container(8, 8, 368, 294, dashed=False, fill="white", stroke="black", sw=1.20)

# Top control bar (Priority 2 Blue A, crisp black hairline, regular weight)
ctrl = d.box(34, 16, 334, 22, "Loop Dispatch & Dependency Controller", style="paper_blue", sw=0.90, fs=10.8, bold=False)

# Two identical tightly packed vertical lanes (ultra-light band_blue background!)
lane_xs = [34, 208]
cibs = []
lsqs = []
for idx, lx in enumerate(lane_xs):
    lw = 160.0
    d.container(lx, 46, lw, 214, title=f"Lane {idx}", style="paper_blue", dashed=False,
                fill="band_blue", stroke="blue_d", sw=0.90, title_pos="top-left", fs=10.8, bold=True)
    # Open-top index queue tucked in top-right of lane — connected cleanly into Inst Buf!
    iq = d.mini_queue(lx + 112, 52, 34, 22, cells=3, orient="v", open_top=True, label="IDQ", label_fs=9.4)
    d.wire([(iq.cx, ctrl.bottom_y), (iq.cx, iq.y)], sw=0.85, arrow_size="xs")

    # Instruction buffer & Register file with entry ticks (white interior against band_blue lane)
    ibuf = d.array_box(lx + 14, 84, 132, 24, "Inst Buf (64×)", ticks=2, sw=0.85, fs=10.2)
    rf   = d.array_box(lx + 14, 114, 132, 30, "Lane RF (32×32b, 2r1w)", ticks=3, sw=0.85, fs=9.8)
    # Connect IDQ bottom cleanly into Inst Buf top (no dead-end block!)
    d.wire([(iq.cx, iq.bottom_y), (iq.cx, ibuf.y)], sw=0.85, arrow_size="xs")

    # Red delta: Cross-Iteration Buffer (CIB) — narrowed to w=96 so black RF->Mux wires route cleanly OUTSIDE CIB!
    cib  = d.array_box(lx + 32, 152, 96, 20, "CIB 8× (Proposed)", ticks=2, style="highlight", sw=1.05, fs=9.8, bold=True)
    cibs.append(cib)

    # Vertical mux + generous 14px gap to vertical ALU (9px straight dart entry!) + Red delta LSQ
    m0 = d.vertical_mux(lx + 24, 182, w=26, h=9, inputs=2, facing="down")
    m1 = d.vertical_mux(lx + 110, 182, w=26, h=9, inputs=2, facing="down")
    fu = d.vertical_alu(lx + 46, 205, w=68, h=24, label="ALU", facing="down", fs=10.4)
    lsq = d.array_box(lx + 14, 238, 132, 15, "LSQ 8×", ticks=1, style="highlight", sw=1.0, fs=9.4, bold=False)
    lsqs.append(lsq)

    # Pure #000000 black baseline datapath wires — RF bypass routes cleanly OUTSIDE CIB (zero occlusion!)
    d.wire([(ibuf.cx, ctrl.bottom_y), ibuf.top()], sw=0.85, arrow_size="xs")
    d.wire([ibuf.bottom(), rf.top()], sw=0.85, arrow_size="xs")
    # Outer left & right bypass channels clear of CIB (CIB is lx+32..lx+128; channels at lx+22 & lx+138!)
    m0_in0 = m0.port("in0")
    m1_in1 = m1.port("in1")
    d.wire([(lx + 22, rf.bottom_y), (lx + 22, 177), (m0_in0[0], 177), m0_in0], sw=0.85, arrow_size="xs")
    d.wire([(lx + 138, rf.bottom_y), (lx + 138, 177), (m1_in1[0], 177), m1_in1], sw=0.85, arrow_size="xs")
    # Red CIB feed directly from CIB bottom into inner mux ports!
    d.wire([(m0.port("in1")[0], cib.bottom_y), m0.port("in1")], color="red_c", sw=0.90, arrow_size="xs")
    d.wire([(m1.port("in0")[0], cib.bottom_y), m1.port("in0")], color="red_c", sw=0.90, arrow_size="xs")
    # Generous 9px vertical entry stem into ALU (jog at y=196, ALU top at y=205)
    d.wire([m0.port("out"), (m0.cx, 196), (fu.port("in_left")[0], 196), fu.port("in_left")], sw=0.85, arrow_size="xs")
    d.wire([m1.port("out"), (m1.cx, 196), (fu.port("in_right")[0], 196), fu.port("in_right")], sw=0.85, arrow_size="xs")
    d.wire([fu.port("out"), lsq.top()], sw=0.85, arrow_size="xs")

# Focal Red C inter-lane forwarding bus between proposed CIBs
d.wire([cibs[0].right(), cibs[1].left()], arrow_end=True, arrow_start=True, color="red_c", sw=1.25, arrow_size="xs")

# Slim D$ crossbar aligned beneath the two lanes (x=34..368)
xbar = d.box(34, 272, 334, 22, "D$ Request / Response Crossbar", style="paper_blue", sw=0.90, fs=10.6, bold=False)
for lsq in lsqs:
    d.wire([(lsq.cx - 8, lsq.bottom_y), (lsq.cx - 8, xbar.y)], arrow_end=True, sw=0.85, arrow_size="xs")
    d.wire([(lsq.cx + 8, xbar.y), (lsq.cx + 8, lsq.bottom_y)], arrow_end=True, sw=0.85, arrow_size="xs")

# Memory subsystem container (generous 18px inter-frame gap y=302..320 for 32b / slash & inst!)
d.container(8, 320, 368, 36, dashed=False, fill="white", stroke="black", sw=1.15)
l1i = d.box(16, 327, 172, 22, "L1 I$ 16 KB", style="paper_green", sw=0.90, fs=10.6, bold=False)
l1d = d.box(196, 327, 172, 22, "L1 D$ 16 KB", style="paper_green", sw=0.90, fs=10.6, bold=False)

# Dedicated L1 I$ -> Loop Dispatch instruction fetch bus cleanly up the left outer channel (x=21)!
d.wire([(21, l1i.y), (21, ctrl.cy), (ctrl.x, ctrl.cy)], sw=0.90, arrow_size="xs",
       label="inst", label_pos=(33, 311), label_fs=9.5)

# L1 D$ <-> D$ Crossbar request/response with cleanly centered 32b slash in the 18px gap (y=311)!
d.wire([(l1d.cx - 14, xbar.bottom_y), (l1d.cx - 14, l1d.y)], bit_width="32b", bit_width_pos=(l1d.cx - 14, 311), sw=0.90, arrow_size="xs", label_fs=9.5)
d.wire([(l1d.cx + 14, l1d.y), (l1d.cx + 14, xbar.bottom_y)], sw=0.90, arrow_size="xs")

out_svg = os.path.join(os.path.dirname(__file__), "ex3_paper_microarch.svg")
d.save(out_svg, auto_fit=True, pad=8)
print("Wrote", out_svg)
