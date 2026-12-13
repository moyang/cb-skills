"""
Example 2 (V4 Authentic Batten Systems Architecture — Helvetica/Arial, Double-Column Paper Scale):
LLM Speculative Inference & Quantized Serving Flow.
Demonstrates V4 authentic Prof. Batten coloring: pure #ffffff white containers, Tier A fills
paired with sturdy 1.15px matching Tier D dark borders (Green A storage, Blue A inference compute,
Warm Parchment Yellow A tools/scheduler, Red A speculative rollback verifier ONLY), 100% pure
#000000 black forward flow arrows, and ZERO saturated Tier-B fills.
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

# Priority 1 Green A + sturdy Green D border: Stateful Model Weights & KV Cache Storage
rail = d.box(10, 62, 30, 224, "Model Weights & KV Pool", style="green", rx=0, sw=1.15, rotate_label=-90, bold=True, fs=10.5)

# Top-left pocket glossary (borderless, crisp!)
d.glossary(10, 8, [
    ("FP16", "Base Weights"),
    ("INT4", "Quantized Wts"),
    ("KV",   "Paged Cache"),
], fs=9.5, key_w=28, line_h=13)

# Offline Preparation Container (pure #ffffff white container, crisp sharp rx=0 Tier A + Tier D boxes!)
d.container(144, 8, 460, 72, title="Offline Preparation", dashed=True,
            fill="white", stroke="gray_divider", sw=0.90, title_pos="top-left", fs=10.0)
src_m  = d.box(154, 28, 86, 42, "Pretrained\nLLM (FP16)", style="green", rx=0, sw=1.15, fs=10.5)
quant  = d.box(274, 28, 96, 42, "AWQ / GPTQ\nQuantizer", style="yellow_warm", rx=0, sw=1.15, fs=10.5)
eval_q = d.box(406, 28, 96, 42, "Perplexity &\nEval Suite", style="yellow_warm", dashed=True, rx=0, sw=1.15, fs=10.5)
ckpt   = d.box(534, 28, 60, 42, "INT4\nCkpt", style="green", rx=0, sw=1.15, fs=10.5)

d.wire([src_m.right(), quant.left()], label="FP16", label_dy=-6, label_fs=9.5)
d.wire([quant.right(), eval_q.left()], label="INT4", label_dy=-6, label_fs=9.5)
d.wire([eval_q.right(), ckpt.left()])

# Online Serving Engine Container (pure #ffffff white container, 22px clean inter-container gap!)
d.container(84, 102, 520, 184, title="Online Serving Engine (Continuous Batching)", dashed=True,
            fill="white", stroke="black", sw=1.05, title_pos="top-left", fs=10.5)

req_in = d.box(94,  128, 78, 42, "Tokenized\nPrompts", style="gray_cache", rx=0, sw=1.00, fs=10.5)
sched  = d.box(198, 128, 82, 42, "Batch\nScheduler", style="yellow_warm", rx=0, sw=1.15, fs=10.5)
draft  = d.box(324, 128, 92, 42, "Draft Model\n(K Tokens)", style="blue", rx=0, sw=1.15, fs=10.5)
verify = d.box(460, 128, 134, 42, "Target Verifier\n(Speculative Check)", style="red", rx=0, sw=1.20, fs=10.5)

# Bottom row: generous 56px mid-corridor (y=170..226) AND generous 44px horizontal gap for 'blocks'!
kv_mgr = d.sram(198, 226, 82, 44, "Paged KV\nBlock Table", clk=False, stack=2, style="green", sw=1.15, fs=10.5, bold=False)
heads  = d.stacked_box(324, 226, 92, 44, "FlashAttn\nWorkers", copies=3, offset=3.5, style="blue", sw=1.15, fs=10.5)
stream = d.box(460, 226, 134, 44, "Detokenizer &\nSSE Stream", style="gray_cache", rx=0, sw=1.00, fs=10.5)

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
