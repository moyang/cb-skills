"""
Example 2 (General ML / Systems Architecture — Helvetica/Arial, Double-Column Paper Scale):
LLM Speculative Inference & Quantized Serving Flow.
Demonstrates Batten principles beyond hardware: slim vertical shared weights rail,
tight auto-hugging boxes, dashed verification step, 3D stacked replicas, restrained Red
bottleneck highlight, and borderless corner glossary.
"""
import os, sys
SCRIPT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
sys.path.insert(0, SCRIPT_DIR)
from batten_svg import BattenDiagram

d = BattenDiagram(
    width=580, height=280, font_mode="helvetica",
    title="LLM Speculative Inference & Quantized Serving Flow",
    desc="Compact Batten-style ML systems architecture combining offline quantization and online speculative decoding."
)

# Left vertical shared weights/KV-cache rail
rail = d.box(10, 62, 30, 206, "Model Weights & KV Pool", style="control", rx=5, rotate_label=-90, bold=True, fs=10.5)

# Top-left pocket glossary (borderless, crisp!)
d.glossary(10, 8, [
    ("FP16", "Base Weights"),
    ("INT4", "Quantized Wts"),
    ("KV",   "Paged Cache"),
], fs=9.5, key_w=28, line_h=13)

# Offline Preparation Container (top row, compact)
d.container(140, 8, 430, 74, title="Offline Preparation", dashed=True,
            fill="none", stroke="gray_divider", sw=1.0, title_pos="top-left", fs=10.0)
src_m  = d.box(150, 28, 86, 44, "Pretrained\nLLM (FP16)", style="neutral", fs=10.5, bold=True)
quant  = d.tool_box(264, 28, 96, 44, "AWQ / GPTQ\nQuantizer", verify=False, fs=10.5, bold=True)
eval_q = d.tool_box(388, 28, 96, 44, "Perplexity &\nEval Suite", verify=True, fs=10.5)
ckpt   = d.box(508, 28, 52, 44, "INT4\nCkpt", style="sram", fs=10.5, bold=True)

d.wire([src_m.right(), quant.left()], label="FP16", label_dy=-6, label_fs=9.5)
d.wire([quant.right(), eval_q.left()], label="INT4", label_dy=-6, label_fs=9.5)
d.wire([eval_q.right(), ckpt.left()])

# Online Serving Engine Container
d.container(76, 98, 494, 170, title="Online Serving Engine (Continuous Batching)", dashed=True,
            fill="none", stroke="blue_d", sw=1.15, title_pos="top-left", fs=10.5)

req_in = d.box(86, 124, 80, 44, "Tokenized\nPrompts", style="interface", fs=10.5, bold=True)
sched  = d.box(192, 124, 84, 44, "Batch\nScheduler", style="control", fs=10.5, bold=True)
draft  = d.tool_box(306, 124, 92, 44, "Draft Model\n(K Tokens)", verify=False, fs=10.5, bold=True)
verify = d.box(432, 124, 126, 44, "Target Verifier\n(Speculative Check)", style="highlight", fs=10.5, bold=True)

# Bottom row: tightly aligned beneath Scheduler, Draft, Verifier
kv_mgr = d.sram(192, 208, 84, 46, "Paged KV\nBlock Table", clk=False, stack=2, fs=10.5, bold=True)
heads  = d.stacked_box(306, 208, 88, 46, "FlashAttn\nWorkers", copies=3, offset=3.5, style="sram", fs=10.5, bold=True)
stream = d.box(438, 208, 118, 46, "Detokenizer &\nSSE Stream", style="neutral", fs=10.5, bold=True)

# Rail feeds
d.wire([(rail.right_x, req_in.cy), req_in.left()], label="vocab", label_dy=-6, label_fs=9.5)
d.wire([(rail.right_x, kv_mgr.cy), kv_mgr.left()], label="KV pages", label_dy=-6, label_fs=9.5)

# INT4 ckpt -> Target Verifier
d.wire([ckpt.bottom(), (ckpt.cx, 108), (verify.cx, 108), verify.top()],
       label="INT4 weights", label_pos=(530, 90), label_anchor="end", label_fs=9.5)

# Forward serving flow
d.wire([req_in.right(), sched.left()])
d.wire([sched.right(), draft.left()], label="batch", label_dy=-6, label_fs=9.5)
d.wire([draft.right(), verify.left()], label="K draft", label_dy=-6, label_fs=9.5)

# Control & memory interactions
d.ctrl_wire([sched.bottom(), kv_mgr.top()], label="alloc", label_pos="mid", label_dx=-16, label_dy=0, label_fs=9.5)
d.wire([kv_mgr.right(), heads.left()], label="blocks", label_dy=-8, label_fs=9.5)
d.wire([heads.top(), (heads.cx, 194), (verify.cx - 26, 194), (verify.cx - 26, verify.bottom_y)],
       arrow_end=True, arrow_start=True, label="logits", label_pos=(414, 187), label_fs=9.5)

# Output & rollback loop
d.wire([(verify.cx + 16, verify.bottom_y), (verify.cx + 16, stream.y)], label="accept", label_dx=22, label_dy=0, label_fs=9.5)
d.wire([(verify.x + 16, verify.bottom_y), (verify.x + 16, 180), (draft.cx, 180), draft.bottom()],
       color="red_c", sw=1.0, dashed=True, label="reject / rollback", label_color="red_d", label_pos=(400, 174), label_fs=9.5)

out_svg = os.path.join(os.path.dirname(__file__), "ex2_llm_serving_flow.svg")
d.save(out_svg, auto_fit=True, pad=8)
print("Wrote", out_svg)
