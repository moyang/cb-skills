"""
Example 2 (V3.2 General ML / Systems Architecture — Helvetica/Arial, Double-Column Paper Scale):
LLM Speculative Inference & Quantized Serving Flow.
Demonstrates V3.2 semantic block color grouping on clean pure white backgrounds following
the Batten Color Priority Ladder (Green -> Blue -> Yellow -> Red [rollback hazard only]),
100% pure #000000 black dataflow/software arrows, sharp uniform rx=0 geometry, and
generous descender/wire spacing across all corridors.
"""
import os, sys
SCRIPT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
sys.path.insert(0, SCRIPT_DIR)
from batten_svg import BattenDiagram

d = BattenDiagram(
    width=616, height=300, font_mode="helvetica", arrow_style="dart",
    title="LLM Speculative Inference & Quantized Serving Flow",
    desc="V3.2 Batten-style ML systems architecture with semantic block color grouping on clean white backgrounds."
)

# Priority 1 Green: Stateful Model Weights & KV Cache Storage (rail, Pretrained LLM, INT4 Ckpt, Paged KV)
rail = d.box(10, 62, 30, 224, "Model Weights & KV Pool", style="paper_green", rx=0, rotate_label=-90, bold=True, fs=10.5)

# Top-left pocket glossary (borderless, crisp!)
d.glossary(10, 8, [
    ("FP16", "Base Weights"),
    ("INT4", "Quantized Wts"),
    ("KV",   "Paged Cache"),
], fs=9.5, key_w=28, line_h=13)

# Offline Preparation Container (pure white background, crisp sharp rx=0 boxes!)
d.container(144, 8, 460, 72, title="Offline Preparation", dashed=True,
            fill="white", stroke="gray_divider", sw=0.85, title_pos="top-left", fs=10.0)
src_m  = d.box(154, 28, 86, 42, "Pretrained\nLLM (FP16)", style="paper_green", rx=0, fs=10.5)
quant  = d.box(274, 28, 96, 42, "AWQ / GPTQ\nQuantizer", style="paper_yellow", rx=0, fs=10.5)
eval_q = d.box(406, 28, 96, 42, "Perplexity &\nEval Suite", style="paper_yellow", dashed=True, rx=0, fs=10.5)
ckpt   = d.box(534, 28, 60, 42, "INT4\nCkpt", style="paper_green", rx=0, fs=10.5)

d.wire([src_m.right(), quant.left()], label="FP16", label_dy=-6, label_fs=9.5)
d.wire([quant.right(), eval_q.left()], label="INT4", label_dy=-6, label_fs=9.5)
d.wire([eval_q.right(), ckpt.left()])

# Online Serving Engine Container (22px clean inter-container gap for INT4 weights!)
d.container(84, 102, 520, 184, title="Online Serving Engine (Continuous Batching)", dashed=True,
            fill="white", stroke="black", sw=1.00, title_pos="top-left", fs=10.5)

req_in = d.box(94,  128, 78, 42, "Tokenized\nPrompts", style="paper_gray", rx=0, fs=10.5)
sched  = d.box(198, 128, 82, 42, "Batch\nScheduler", style="paper_yellow", rx=0, fs=10.5)
draft  = d.box(324, 128, 92, 42, "Draft Model\n(K Tokens)", style="paper_blue", rx=0, fs=10.5)
verify = d.box(460, 128, 134, 42, "Target Verifier\n(Speculative Check)", style="paper_red", rx=0, fs=10.5, sw=1.05)

# Bottom row: generous 56px mid-corridor (y=170..226) AND generous 44px horizontal gap for 'blocks'!
kv_mgr = d.sram(198, 226, 82, 44, "Paged KV\nBlock Table", clk=False, stack=2, style="paper_green", sw=0.85, fs=10.5, bold=False)
heads  = d.stacked_box(324, 226, 92, 44, "FlashAttn\nWorkers", copies=3, offset=3.5, style="paper_blue", sw=0.85, fs=10.5)
stream = d.box(460, 226, 134, 44, "Detokenizer &\nSSE Stream", style="paper_gray", rx=0, fs=10.5)

# Rail feeds (54px clear run so 'vocab' & 'KV pages' sit cleanly centered!)
d.wire([(rail.right_x, req_in.cy), req_in.left()], label="vocab", label_dy=-6, label_fs=9.5)
d.wire([(rail.right_x, kv_mgr.cy), kv_mgr.left()], label="KV pages", label_dy=-6, label_fs=9.5)

# INT4 ckpt -> Target Verifier (generous clearance above Online Serving Engine border y=102!)
d.wire([ckpt.bottom(), (ckpt.cx, 112), (verify.cx, 112), verify.top()],
       label="INT4 weights", label_pos=(556, 91), label_anchor="end", label_fs=9.5)

# Pure #000000 black forward serving flow
d.wire([req_in.right(), sched.left()])
d.wire([sched.right(), draft.left()], label="batch", label_dy=-6, label_fs=9.5)
d.wire([draft.right(), verify.left()], label="K draft", label_dy=-6, label_fs=9.5)

# Pure #000000 black software allocation & KV block wires (obeys black-default non-RTL arrow rule!)
d.wire([sched.bottom(), kv_mgr.top()], dashed=True, color="black", sw=0.90, label="alloc", label_pos="mid", label_dx=-16, label_dy=0, label_fs=9.5)
d.wire([kv_mgr.right(), heads.left()], label="blocks", label_dy=-7, label_fs=9.5)

# Bidirectional FlashAttn <-> Verifier QKV / attn exchange (y=208, label at y=200 -> >5px clear of wires!)
d.wire([heads.top(), (heads.cx, 208), (verify.cx - 28, 208), (verify.cx - 28, verify.bottom_y)],
       arrow_end=True, arrow_start=True, label="QKV / attn", label_pos=(438, 200), label_fs=9.5)

# Output & Red speculative rollback hazard path (y=188, label at y=180 -> >5px descender clearance!)
d.wire([(verify.cx + 16, verify.bottom_y), (verify.cx + 16, stream.y)], label="accept", label_dx=22, label_dy=0, label_fs=9.5)
d.wire([(verify.x + 16, verify.bottom_y), (verify.x + 16, 188), (draft.cx, 188), draft.bottom()],
       color="red_c", sw=1.0, dashed=True, label="reject / rollback", label_color="red_d", label_pos=(424, 180), label_fs=9.5)

out_svg = os.path.join(os.path.dirname(__file__), "ex2_llm_serving_flow.svg")
d.save(out_svg, auto_fit=True, pad=8)
print("Wrote", out_svg)
