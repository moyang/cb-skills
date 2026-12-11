"""
Example 3 (Academic Paper Microarchitecture — Times New Roman, Single-Column 3.5in Scale):
2-Lane Vectorized Loop Unit with Red Delta Highlighting.
Demonstrates paper-grade packing: Times New Roman typography, array_box with entry ticks,
mini_queue (open-top FIFO), vertical_alu, vertical_mux, slim crossbar & L1 bars, and
focused Red A+D / Red C delta highlights (~360px wide, >10% structural ink!).
"""
import os, sys
SCRIPT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
sys.path.insert(0, SCRIPT_DIR)
from batten_svg import BattenDiagram

d = BattenDiagram(
    width=360, height=340, font_mode="times",
    title="Dual-Lane Vector Loop Unit (Paper Single-Column Example)",
    desc="Authentic Batten paper-density microarchitecture showing tight packing, Times New Roman labels, and Red delta highlights."
)

# Outer chip boundary
d.container(8, 8, 344, 278, dashed=False, fill="none", stroke="black", sw=1.25)

# Top control bar
ctrl = d.box(16, 16, 328, 22, "Loop Dispatch & Dependency Controller", style="control", sw=1.0, fs=11.0, bold=True)

# Two identical tightly packed vertical lanes
lane_xs = [16, 186]
cibs = []
lsqs = []
for idx, lx in enumerate(lane_xs):
    d.container(lx, 46, 158, 198, title=f"Lane {idx}", style="control", dashed=False,
                fill="blue_a", stroke="blue_d", sw=1.0, title_pos="top-left", fs=11.0, bold=True)
    # Compact open-top index queue tucked in top-right of lane
    iq = d.mini_queue(lx + 108, 52, 36, 24, cells=3, orient="v", open_top=True, label="IDQ", label_fs=9.5)
    d.wire([(iq.cx, ctrl.bottom_y), (iq.cx, iq.y)], sw=0.9)

    # Instruction buffer & Register file with entry ticks
    ibuf = d.array_box(lx + 14, 82, 130, 28, "Inst Buf (64×)", ticks=2, fs=10.5)
    rf   = d.array_box(lx + 14, 118, 130, 34, "Lane RF (32×32b, 2r1w)", ticks=3, fs=10.0)
    # Red delta: Cross-Iteration Buffer (CIB)
    cib  = d.array_box(lx + 14, 158, 130, 20, "CIB 8× (Proposed)", ticks=1, style="highlight", sw=1.1, fs=10.0, bold=True)
    cibs.append(cib)

    # Vertical mux + vertical ALU + Red delta LSQ
    m0 = d.vertical_mux(lx + 28, 184, w=26, h=9, inputs=2, facing="down")
    m1 = d.vertical_mux(lx + 104, 184, w=26, h=9, inputs=2, facing="down")
    fu = d.vertical_alu(lx + 44, 198, w=70, h=26, label="ALU", facing="down", fs=10.5)
    lsq = d.array_box(lx + 14, 228, 130, 12, "LSQ 8×", ticks=1, style="highlight", sw=1.0, fs=9.5, bold=True)
    lsqs.append(lsq)

    # Vertical datapath connections inside lane
    d.wire([(ibuf.cx, ctrl.bottom_y), ibuf.top()], sw=0.9)
    d.wire([ibuf.bottom(), rf.top()], sw=0.9)
    d.wire([(m0.port("in0")[0], rf.bottom_y), m0.port("in0")], sw=0.85)
    d.wire([(m1.port("in1")[0], rf.bottom_y), m1.port("in1")], sw=0.85)
    d.wire([(m0.port("in1")[0], cib.bottom_y), m0.port("in1")], color="red_c", sw=0.9)
    d.wire([(m1.port("in0")[0], cib.bottom_y), m1.port("in0")], color="red_c", sw=0.9)
    d.wire([m0.port("out"), (m0.cx, 195), (fu.port("in_left")[0], 195), fu.port("in_left")], sw=0.9)
    d.wire([m1.port("out"), (m1.cx, 195), (fu.port("in_right")[0], 195), fu.port("in_right")], sw=0.9)
    d.wire([fu.port("out"), lsq.top()], sw=0.9)

# Red inter-lane forwarding bus between CIBs
d.wire([cibs[0].right(), cibs[1].left()], arrow_end=True, arrow_start=True, color="red_c", sw=1.35)

# Slim crossbar & L1 caches below
xbar = d.box(16, 256, 328, 22, "D$ Request / Response Crossbar", style="control", sw=1.0, fs=11.0, bold=True)
for lsq in lsqs:
    d.wire([(lsq.cx - 8, lsq.bottom_y), (lsq.cx - 8, xbar.y)], arrow_end=True, sw=0.9)
    d.wire([(lsq.cx + 8, xbar.y), (lsq.cx + 8, lsq.bottom_y)], arrow_end=True, sw=0.9)

# Memory subsystem container
d.container(8, 294, 344, 38, dashed=False, fill="none", stroke="black", sw=1.2)
l1i = d.box(16, 302, 158, 22, "L1 I$ 16 KB", style="sram", sw=1.0, fs=11.0)
l1d = d.box(186, 302, 158, 22, "L1 D$ 16 KB", style="sram", sw=1.0, fs=11.0)
d.wire([(l1d.cx - 12, xbar.bottom_y), (l1d.cx - 12, l1d.y)], bit_width="32b", sw=0.95, label_fs=9.5)
d.wire([(l1d.cx + 12, l1d.y), (l1d.cx + 12, xbar.bottom_y)], sw=0.95)
d.wire([(l1i.cx, l1i.y), (l1i.cx, xbar.bottom_y)], sw=0.95, label="inst", label_dx=-16, label_dy=-2, label_fs=9.5)

out_svg = os.path.join(os.path.dirname(__file__), "ex3_paper_microarch.svg")
d.save(out_svg, auto_fit=True, pad=8)
print("Wrote", out_svg)
