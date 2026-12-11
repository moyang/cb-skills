"""
Example 1 (Hardware Datapath — Times New Roman, Single-Column Paper Scale):
2-Stage Pipelined Multiply-Accumulate (MAC) Unit.
"""
import os, sys
SCRIPT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
sys.path.insert(0, SCRIPT_DIR)
from batten_svg import BattenDiagram

d = BattenDiagram(
    width=410, height=210, font_mode="times",
    title="2-Stage Pipelined Multiply-Accumulate (MAC) Datapath",
    desc="Compact paper-grade 2-stage pipelined MAC datapath with black data buses and blue control signals."
)

# Subtle stage background bands (tight vertical framing)
d.stage_band(12, 30, 182, 160, title="Stage M (Multiply)", band="blue", title_pos="top", fs=11.5)
d.stage_band(194, 30, 204, 160, title="Stage A (Accumulate)", band="green", title_pos="top", fs=11.5)

# Top control plane banner
ctrl_m = d.auto_box(104, 13, "Stage M Control", pad_x=8, pad_y=4, center_x=True, center_y=True, style="control", fs=10.5, bold=True)
ctrl_a = d.auto_box(296, 13, "Stage A Control", pad_x=8, pad_y=4, center_x=True, center_y=True, style="control", fs=10.5, bold=True)
d.ctrl_wire([ctrl_m.right(), ctrl_a.left()], label="val_MA", label_pos="mid", label_dy=-6, label_fs=9.5)

# Stage M components
reg_a = d.register(68, 64, w=16, h=34, label="a_reg", label_pos="top", fs=10.0)
reg_b = d.register(68, 122, w=16, h=34, label="b_reg", label_pos="top", fs=10.0)
mul   = d.box(116, 84, 52, 44, "mul\n16×16", style="neutral", bold=True, fs=11.5)

# Pipeline register column (divider runs through center)
reg_p = d.register(186, 82, w=16, h=48, label="prod_MA", label_pos="top", fs=10.0)
d.stage_divider(194, 30, 190, dashed=True)

# Stage A components
mux_acc = d.mux(236, 108, w=14, h=40, inputs=2, facing="right")
alu_add = d.alu(274, 72, w=32, h=66, label="+", fs=14.0, bold=True)
reg_acc = d.register(334, 80, w=16, h=48, label="acc_reg", label_pos="top", fs=10.0)

# Data wires (black, crisp orthogonal; clean separation between port name and bit-width slash)
d.wire([(16, reg_a.cy), reg_a.left()], bit_width="16b", label="in_a", label_pos=(16, reg_a.cy + 10), label_anchor="start", label_fs=10.0)
d.wire([(16, reg_b.cy), reg_b.left()], bit_width="16b", label="in_b", label_pos=(16, reg_b.cy + 10), label_anchor="start", label_fs=10.0)

d.wire([reg_a.right(), (98, reg_a.cy), (98, mul.port_left(0, 2)[1]), mul.port_left(0, 2)])
d.wire([reg_b.right(), (98, reg_b.cy), (98, mul.port_left(1, 2)[1]), mul.port_left(1, 2)])

d.wire([mul.right(), reg_p.left()])
d.wire([reg_p.right(), (256, reg_p.cy), (256, alu_add.port("in_top")[1]), alu_add.port("in_top")], bit_width="32b", label_fs=9.5)

d.wire([(214, mux_acc.port("in0")[1]), mux_acc.port("in0")], label="0", label_pos="start", label_dx=-4, label_dy=0, label_anchor="end", label_fs=10.0)
d.wire([mux_acc.port("out"), (262, mux_acc.port("out")[1]), (262, alu_add.port("in_bot")[1]), alu_add.port("in_bot")])

d.wire([alu_add.port("out"), reg_acc.left()], bit_width="32b", label_fs=9.5)
d.wire([reg_acc.right(), (394, reg_acc.cy)], bit_width="32b", label="out_sum", label_pos=(394, reg_acc.cy + 11), label_anchor="end", label_fs=10.0)

# Feedback track cleanly below Stage A
fb_x, fb_y = 366, 170
d.dot(fb_x, reg_acc.cy)
d.wire([(fb_x, reg_acc.cy), (fb_x, fb_y), (220, fb_y), (220, mux_acc.port("in1")[1]), mux_acc.port("in1")],
       label="acc_fb", label_pos=(302, fb_y + 10), label_fs=9.5)

# Control signals (authentic ctrl_blue — routed cleanly below b_reg label!)
d.ctrl_wire([(76, 180), reg_b.bottom()], label="en_M", label_pos="start", label_dy=9, label_fs=9.5)
d.ctrl_wire([(76, 104), reg_a.bottom()], arrow_end=True)
d.wire([(54, 166), (54, 104), (76, 104)], arrow_end=False, color="ctrl_blue", sw=0.9)
d.wire([(76, 166), (54, 166)], arrow_end=False, color="ctrl_blue", sw=0.9)
d.dot(76, 166, color="ctrl_blue")

d.ctrl_wire([(194, 180), reg_p.bottom()], label="en_MA", label_pos="start", label_dy=9, label_fs=9.5)
d.ctrl_wire([(mux_acc.port("sel_bot")[0], 180), mux_acc.port("sel_bot")], label="clr_acc", label_pos="start", label_dy=9, label_fs=9.5)
d.ctrl_wire([(reg_acc.cx, 154), reg_acc.bottom()], label="en_A", label_pos="start", label_dy=9, label_fs=9.5)

out_svg = os.path.join(os.path.dirname(__file__), "ex1_pipelined_mac.svg")
d.save(out_svg, auto_fit=True, pad=8)
print("Wrote", out_svg)
