"""
Example 1 (V3.2 Hardware Datapath — Times New Roman, Single-Column Paper Scale):
2-Stage Pipelined Multiply-Accumulate (MAC) Unit.
Authentic Cornell ECE 4750 RTL style: ultra-light stage bands, Green B pipeline
registers, Yellow A datapath multiplier, Blue A control plane, pure #000000 black
data buses, authentic #4588d6 soft steel-blue control wires, zero wire/label collisions.
"""
import os, sys
SCRIPT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
sys.path.insert(0, SCRIPT_DIR)
from batten_svg import BattenDiagram

d = BattenDiagram(
    width=384, height=198, font_mode="times", arrow_style="dart",
    title="2-Stage Pipelined Multiply-Accumulate (MAC) Datapath",
    desc="Compact V3.2 paper-grade 2-stage pipelined MAC datapath with black data buses and authentic #4588d6 control signals."
)

# Whisper-light stage background bands (tight single-column print footprint)
d.stage_band(8, 25, 152, 141, title="Stage M (Multiply)", band="blue", title_pos="top", fs=11.0)
d.stage_band(160, 25, 216, 141, title="Stage A (Accumulate)", band="green", title_pos="top", fs=11.0)

# Top control plane (Priority 2 Blue M + Blue D borders, authentic #4588d6 control wire!)
ctrl_m = d.auto_box(84, 12, "Stage M Control", pad_x=7, pad_y=3.5, center_x=True, center_y=True, style="blue", sw=0.90, fs=10.5, bold=False)
ctrl_a = d.auto_box(268, 12, "Stage A Control", pad_x=7, pad_y=3.5, center_x=True, center_y=True, style="blue", sw=0.90, fs=10.5, bold=False)
d.ctrl_wire([ctrl_m.right(), ctrl_a.left()], label="val_MA", label_pos="mid", label_dy=-7.5, label_fs=9.5)

# Stage M components (Green B pipeline registers + Yellow M multiplier compute block)
reg_a = d.register(54, 62, w=16, h=30, label="a_reg", label_pos="top", fs=10.0)
reg_b = d.register(54, 117, w=16, h=30, label="b_reg", label_pos="top", fs=10.0)
mul   = d.box(94, 78, 46, 42, "mul\n16×16", style="yellow", sw=0.90, bold=False, fs=11.0)

# Pipeline register column — stage divider cleanly stops above prod_MA (never collides with reg or en_MA!)
reg_p = d.register(152, 76, w=16, h=46, label="prod_MA", label_pos="top", fs=10.0)
d.stage_divider(160, 25, 58, dashed=True)

# Stage A components — exact vertical alignment between mux out and ALU lower input (zero kink!)
alu_add = d.alu(246, 68, w=30, h=62, label="+", fs=13.5, bold=False)
alu_bot_y = alu_add.port("in_bot")[1]  # exact y of ALU lower input port
mux_h = 36.0
mux_acc = d.mux(208, alu_bot_y - mux_h / 2.0, w=14, h=mux_h, inputs=2, facing="right")
reg_acc = d.register(302, 76, w=16, h=46, label="acc_reg", label_pos="top", fs=10.0)

# Pure #000000 black dataflow buses (place 16b slashes at x=26 -> >10px clear of vertical en_M wire at x=44!)
d.wire([(12, reg_a.cy), reg_a.left()], bit_width="16b", bit_width_pos=(26, reg_a.cy), label="in_a", label_pos=(12, reg_a.cy + 10), label_anchor="start", label_fs=10.0)
d.wire([(12, reg_b.cy), reg_b.left()], bit_width="16b", bit_width_pos=(26, reg_b.cy), label="in_b", label_pos=(12, reg_b.cy + 10), label_anchor="start", label_fs=10.0)

d.wire([reg_a.right(), (82, reg_a.cy), (82, mul.port_left(0, 2)[1]), mul.port_left(0, 2)])
d.wire([reg_b.right(), (82, reg_b.cy), (82, mul.port_left(1, 2)[1]), mul.port_left(1, 2)])

d.wire([mul.right(), reg_p.left()])
# Route UP at x=196 well left of mux_acc (x=208) so horizontal wire clears mux_acc top by ~17px!
d.wire([reg_p.right(), (196, reg_p.cy), (196, alu_add.port("in_top")[1]), alu_add.port("in_top")],
       bit_width="32b", bit_width_pos=(182, reg_p.cy), label_fs=9.5)

# '0' mux input label cleanly separated from prod_MA (x=186, >= 12px clear of prod_MA right=168!)
d.wire([(192, mux_acc.port("in0")[1]), mux_acc.port("in0")], label="0", label_pos="start", label_dx=-4, label_dy=0, label_anchor="end", label_fs=10.0)
# Razor-straight horizontal wire from mux_acc out -> alu_add in_bot (0.0px vertical kink!)
d.wire([mux_acc.port("out"), alu_add.port("in_bot")])

d.wire([alu_add.port("out"), reg_acc.left()], bit_width="32b", label_fs=9.5)
# Place fb junction at x=327, 32b slash at x=348, and out_sum starting at x=335 (8px clear right of drop wire!)
d.wire([reg_acc.right(), (372, reg_acc.cy)], bit_width="32b", bit_width_pos=(348, reg_acc.cy),
       label="out_sum", label_pos=(335, reg_acc.cy + 12.5), label_anchor="start", label_fs=10.0)

# Feedback track cleanly below Stage A (y=147); all control labels sit cleanly BELOW at y=172!
fb_x, fb_y = 327, 147
d.dot(fb_x, reg_acc.cy)
d.wire([(fb_x, reg_acc.cy), (fb_x, fb_y), (194, fb_y), (194, mux_acc.port("in1")[1]), mux_acc.port("in1")],
       label="acc_fb", label_pos=(262, fb_y + 9.5), label_fs=9.5)

# Authentic #4588d6 soft steel-blue control signals — ALL 4 aligned on clean bottom rail y=163 -> labels y=172.5!
ctrl_y = 163.0
d.wire([(62, ctrl_y), reg_b.bottom()], color="ctrl_blue", sw=0.9, arrow_size="xs", label="en_M", label_pos="start", label_dy=9.5, label_fs=9.5, label_color="ctrl_blue")
# Generous 9px upward shaft (y=101 -> 92) with xs dart & vertical track at x=44 (>10px clear of 16b!)
d.wire([(62, 101), reg_a.bottom()], arrow_end=True, color="ctrl_blue", sw=0.9, arrow_size="xs")
d.wire([(44, 156), (44, 101), (62, 101)], arrow_end=False, color="ctrl_blue", sw=0.9)
d.wire([(62, 156), (44, 156)], arrow_end=False, color="ctrl_blue", sw=0.9)
d.dot(62, 156, color="ctrl_blue")

d.ctrl_wire([(160, ctrl_y), reg_p.bottom()], label="en_MA", label_pos="start", label_dy=9.5, label_fs=9.5)
d.ctrl_wire([(mux_acc.port("sel_bot")[0], ctrl_y), mux_acc.port("sel_bot")], label="clr_acc", label_pos="start", label_dy=9.5, label_fs=9.5)
d.ctrl_wire([(reg_acc.cx, ctrl_y), reg_acc.bottom()], label="en_A", label_pos="start", label_dy=9.5, label_fs=9.5)

out_svg = os.path.join(os.path.dirname(__file__), "ex1_pipelined_mac.svg")
d.save(out_svg, auto_fit=True, pad=6)
print("Wrote", out_svg)
