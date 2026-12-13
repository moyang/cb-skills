"""
Example 3 (V4 Authentic Batten Academic Paper Microarchitecture — Times New Roman, Single-Column 3.5in):
2-Lane Vectorized Loop Unit with Focused Red Delta Highlighting (Authentic XLOOPS / Batten Style).
Demonstrates V4 authentic figure-ground contrast: pure #ffffff white outer chip AND lane frames
(with sturdy Blue D borders — ZERO "background darker than blocks" inversion!), Blue A + Blue D
lane buffers/dispatch/crossbar, pure white combinational ALU & muxes, Red A + Red D proposed
CIB/LSQ deltas with Red C forwarding bus, and Green A + Green D L1 caches.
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

# Outer chip boundary (pure #ffffff white background; left channel x=16..28 carries dedicated L1 I$ -> Dispatch bus!)
d.container(8, 8, 368, 294, dashed=False, fill="white", stroke="black", sw=1.25)

# Top control bar (Priority 2 Blue A + sturdy Blue D border, regular weight — authentic XLOOPS style!)
ctrl = d.box(34, 16, 334, 22, "Loop Dispatch & Dependency Controller", style="blue", sw=1.10, fs=10.8, bold=False)

# Two identical tightly packed vertical lanes — PURE #ffffff WHITE frame with sturdy Blue D border!
# (Eliminates container-darker-than-white-blocks inversion while grouping lane state in crisp Blue A + Blue D!)
lane_xs = [34, 208]
cibs = []
lsqs = []
for idx, lx in enumerate(lane_xs):
    lw = 160.0
    d.container(lx, 46, lw, 214, title=f"Lane {idx}", style="frame_blue", dashed=False,
                fill="white", stroke="blue_d", sw=1.15, title_pos="top-left", fs=10.8, bold=True)
    # Closed-top IDQ array aligned right-edge with Inst Buf & Lane RF (w=42, short 3px ticks -> generous clearance!)
    iq = d.array_box(lx + 104, 52, 42, 22, "IDQ", ticks=2, tick_len=3.0, style="blue", sw=1.00, fs=9.8)
    d.wire([(iq.cx, ctrl.bottom_y), (iq.cx, iq.y)], sw=0.85, arrow_size="xs")

    # Instruction buffer & Register file with entry ticks — crisp Blue A + Blue D inside pure white Lane frame!
    ibuf = d.array_box(lx + 14, 84, 132, 24, "Inst Buf (64×)", ticks=2, style="blue", sw=1.05, fs=10.2)
    rf   = d.array_box(lx + 14, 114, 132, 30, "Lane RF (32×32b, 2r1w)", ticks=3, style="blue", sw=1.05, fs=9.8)
    # Connect IDQ bottom cleanly into Inst Buf top (no dead-end block!)
    d.wire([(iq.cx, iq.bottom_y), (iq.cx, ibuf.y)], sw=0.85, arrow_size="xs")

    # Red A + Red D proposed delta: Cross-Iteration Buffer (CIB) — explicit incoming write path from Lane RF!
    cib  = d.array_box(lx + 32, 154, 96, 20, "CIB 8× (Proposed)", ticks=2, style="red", sw=1.10, fs=9.8, bold=True)
    cibs.append(cib)

    # Pure white combinational muxes & vertical ALU + Red A + Red D proposed delta LSQ
    m0 = d.vertical_mux(lx + 24, 184, w=26, h=9, inputs=2, facing="down")
    m1 = d.vertical_mux(lx + 110, 184, w=26, h=9, inputs=2, facing="down")
    fu = d.vertical_alu(lx + 46, 207, w=68, h=23, label="ALU", facing="down", fs=10.4)
    lsq = d.array_box(lx + 14, 239, 132, 15, "LSQ 8×", ticks=1, style="red", sw=1.05, fs=9.4, bold=False)
    lsqs.append(lsq)

    # Pure #000000 black baseline datapath wires — RF bypass routes cleanly OUTSIDE CIB (zero occlusion!)
    d.wire([(ibuf.cx, ctrl.bottom_y), ibuf.top()], sw=0.85, arrow_size="xs")
    d.wire([ibuf.bottom(), rf.top()], sw=0.85, arrow_size="xs")
    # Explicit Red C incoming write path from Lane RF -> CIB (CIR live-out capture!)
    d.wire([(cib.cx, rf.bottom_y), cib.top()], color="red_c", sw=0.95, arrow_size="xs")
    # Outer left & right bypass channels clear of CIB (CIB is lx+32..lx+128; channels at lx+22 & lx+138!)
    m0_in0 = m0.port("in0")
    m1_in1 = m1.port("in1")
    d.wire([(lx + 22, rf.bottom_y), (lx + 22, 179), (m0_in0[0], 179), m0_in0], sw=0.85, arrow_size="xs")
    d.wire([(lx + 138, rf.bottom_y), (lx + 138, 179), (m1_in1[0], 179), m1_in1], sw=0.85, arrow_size="xs")
    # Red CIB feed directly from CIB bottom into inner mux ports!
    d.wire([(m0.port("in1")[0], cib.bottom_y), m0.port("in1")], color="red_c", sw=0.90, arrow_size="xs")
    d.wire([(m1.port("in0")[0], cib.bottom_y), m1.port("in0")], color="red_c", sw=0.90, arrow_size="xs")
    # Generous 9px vertical entry stem into ALU (jog at y=198, ALU top at y=207)
    d.wire([m0.port("out"), (m0.cx, 198), (fu.port("in_left")[0], 198), fu.port("in_left")], sw=0.85, arrow_size="xs")
    d.wire([m1.port("out"), (m1.cx, 198), (fu.port("in_right")[0], 198), fu.port("in_right")], sw=0.85, arrow_size="xs")
    d.wire([fu.port("out"), lsq.top()], sw=0.85, arrow_size="xs")

# Focal Red C inter-lane forwarding bus between proposed CIBs
d.wire([cibs[0].right(), cibs[1].left()], arrow_end=True, arrow_start=True, color="red_c", sw=1.25, arrow_size="xs")

# Slim D$ crossbar aligned beneath the two lanes (x=34..368) — Blue A + sturdy Blue D border!
xbar = d.box(34, 272, 334, 22, "D$ Request / Response Crossbar", style="blue", sw=1.10, fs=10.6, bold=False)
for lsq in lsqs:
    d.wire([(lsq.cx - 8, lsq.bottom_y), (lsq.cx - 8, xbar.y)], arrow_end=True, sw=0.85, arrow_size="xs")
    d.wire([(lsq.cx + 8, xbar.y), (lsq.cx + 8, lsq.bottom_y)], arrow_end=True, sw=0.85, arrow_size="xs")

# Memory subsystem container (pure #ffffff white container + Green A + sturdy Green D L1 caches!)
d.container(8, 320, 368, 36, dashed=False, fill="white", stroke="black", sw=1.20)
l1i = d.box(16, 327, 172, 22, "L1 I$ 16 KB", style="green", sw=1.10, fs=10.6, bold=False)
l1d = d.box(196, 327, 172, 22, "L1 D$ 16 KB", style="green", sw=1.10, fs=10.6, bold=False)

# Dedicated L1 I$ -> Loop Dispatch instruction fetch bus cleanly up the left outer channel (x=21)!
d.wire([(21, l1i.y), (21, ctrl.cy), (ctrl.x, ctrl.cy)], sw=0.90, arrow_size="xs",
       label="inst", label_pos=(33, 311), label_fs=9.5)

# L1 D$ <-> D$ Crossbar request/response with symmetric 32b slashes in the 18px gap (y=311, matching xloops_p5!)
d.wire([(l1d.cx - 14, xbar.bottom_y), (l1d.cx - 14, l1d.y)], bit_width="32b", bit_width_pos=(l1d.cx - 14, 311), sw=0.90, arrow_size="xs", label_fs=9.5)
d.wire([(l1d.cx + 14, l1d.y), (l1d.cx + 14, xbar.bottom_y)], bit_width="32b", bit_width_pos=(l1d.cx + 14, 311), sw=0.90, arrow_size="xs", label_fs=9.5)

out_svg = os.path.join(os.path.dirname(__file__), "ex3_paper_microarch.svg")
d.save(out_svg, auto_fit=True, pad=8)
print("Wrote", out_svg)
