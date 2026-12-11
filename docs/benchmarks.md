# `batten-draw` V2 Blind Benchmark Evaluation Summary

To verify that `batten-draw` generalizes reliably without hand-holding, we ran a **strictly blind evaluation** across **6 technical figures**:
- **B1–B3**: 3 course &amp; RTL architecture diagrams (Cornell ECE 4750/5745 style), comparing our initial V1 prototype directly against the paper-calibrated V2 skill.
- **B4–B6**: 3 complex published academic paper figures from Prof. Christopher Batten's research group (**IEEE Micro '20**, **MICRO '14**, and **MICRO '22**).

## Evaluation Protocol
1. Each benchmark was run by a **fresh-context subagent** given *only* the installed `batten-draw` skill and a text-only structural specification (`spec.md`).
2. The agent had **zero access** to original source figures, paper PDFs, or prior attempts.
3. Every output ran through the full mandatory 5-step workflow: compact print-scale planning, Python SVG generation, **Stage-1 deterministic audit** (`audit_svg.py`), and an independent **Stage-2 Visual Judge** (`references/judge_rubric.md`) with up to 2 targeted refinement passes.

---

## 1. V1 vs. V2 Direct Before/After Comparison (B1–B3)

| Benchmark | Version | Canvas (px) | `structInk` | `structOcc` | `structDz` | Median `fs` / `fs/W` | Bloated Boxes | Stage-1 Audit | Visual Judge |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B1. Cache Datapath**<br>*(Course RTL)* | V1 | 886×514 | 4.7% | 70.5% | 3.5% | 8.6 px / `0.97%` | 0 | FAIL (1 err, 2 warn) | — |
| | **V2** | **721×443** | **6.4%** | **70.7%** | **6.8%** | **10.5 px / `1.46%`** | **0** | **PASS (0 err, 0 warn)** | **29 / 30** |
| **B2. ASIC Toolflow**<br>*(Vertical Flow)* | V1 | 469×679 | 5.7% | 68.6% | 5.2% | 9.0 px / `1.92%` | 1 | PASS (0 err, 3 warn) | — |
| | **V2** | **391×546** | **6.3%** | **72.9%** | **4.3%** | **11.5 px / `2.94%`** | **0** | **PASS (0 err, 0 warn)** | **29 / 30** |
| **B3. Proc-Xcel SoC**<br>*(Val/Rdy SoC)* | V1 | 685×545 | 5.3% | 62.8% | 4.2% | 9.2 px / `1.34%` | **7** | FAIL (1 err, 2 warn) | — |
| | **V2** | **511×350** | **7.4%** | **65.1%** | **6.1%** | **11.3 px / `2.21%`** | **0** | **PASS (0 err, 0 warn)** | **29 / 30** |

### Key V1 → V2 Improvements
- **Canvas area reduced by 28%–52%**: eliminated sprawling whitespace corridors (`B3`: 373k → 179k px²; `B2`: 318k → 213k px²; `B1`: 455k → 319k px²).
- **Relative print font scale (`fs/W`) increased +50% to +65%**: authentic **Times New Roman** (`B2`) and **Helvetica/Arial** (`B1`, `B3`) remain crisp at print column width.
- **Hollow bloated leaf boxes cut from 8 → 0**: `B3` dropped from 7 hollow pastel boxes + an unsolicited filler legend to 0 bloated boxes.
- **Dark structural ink (`structInk`) rose +11% to +40%**, tracking authentic reference figures within `0.0–0.7` percentage points.

---

## 2. Published Academic Paper Benchmarks (B4–B6)

| Benchmark (Venue &amp; Figure Type) | Font Mode | Canvas (px) | `structInk` | `structOcc` | `structDz` | Median `fs` / `fs/W` | Bloated Boxes | Stage-1 Audit | Visual Judge |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B4. PyMTL3 Framework**<br>*(IEEE Micro '20 — Multi-level Framework)* | `times` | **418×261** | **9.2%** | **78.1%** | **3.8%** | **10.5 px / `2.51%`** | **0** | **PASS (0 err, 0 warn)** | **29 / 30** |
| **B5. XLOOPS Microarchitecture**<br>*(MICRO '14 — Dense OoO Pipeline)* | `times` | **420×527** | **12.1%** | **99.5%** | **0.4%** | **10.0 px / `2.38%`** | **0** | **PASS (0 err, 0 warn)** | **29 / 30** |
| **B6. big.VLITTLE System**<br>*(MICRO '22 — Multi-Panel Hetero SoC)* | `times` | **724×310** | **12.0%** | **85.8%** | **3.6%** | **10.5 px / `1.45%`** | **0** | **PASS (0 err, 0 warn)** | **30 / 30** |

---

## 3. Open-Canvas Concept Showcase Figures

In addition to blind paper reproductions, three open-ended technical explanation figures were generated and verified in the open-canvas academic paper style (zero top title banners, zero decorative poster borders, terse math/token labels):

| Showcase Figure | Canvas (px) | `structInk` | `structDz` | `fs/W` | Stage-1 Audit | Visual Judge |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| [**PBQP Explained**](showcase/pbqp_explained.png) | `689×271` | `8.8%` | `3.1%` | `1.51%` | PASS (0 err, 0 warn) | **30 / 30** |
| [**TPU 8i Boardfly Topology**](showcase/tpu_v8i_boardfly.png) | `684×281` | `10.5%` | `4.2%` | `1.49%` | PASS (0 err, 0 warn) | **29 / 30** |
| [**Mixture of Experts (MoE) — V3 Sleek**](showcase/moe_explained.png) | `672×256` | `7.0%` | `4.2%` | `1.56%` | PASS (0 err, 0 warn; `bold=8.8%`, `hues=2`, `alignDrifts=0`) | **28 / 30** *(V3 Strict)* |

---

## 4. Refinements Harvested Back Into `batten-draw`

Visual Judge critiques across B4–B6 and the showcase figures directly produced permanent library upgrades in `skills/batten-draw/scripts/batten_svg.py` and `references/primitives.md`:
1. **Paper-scale ultra-slim arrowheads**: added `"xxs"` (`3.8×3.0 px`) and tightened `"xs"`/`"sm"` SVG 1.1 markers so dense 6–10 px interior drops never graze neighboring borders.
2. **Orientation-aware rotated labels on `mini_queue`**: added `label_rotate` support for vertical queues (`UopQ`, `DataQ`, `SAQ`).
3. **Raised horizontal `bit_width` slash clearance**: eliminated diagonal slash-to-glyph touching on compact RTL buses.
4. **No-default-title &amp; open-canvas discipline**: removed poster-like banners and prose takeaway footers unless explicitly requested by the user.
5. **V3 Sleek Batten Style Engine (`v1.1.0`)**:
   - Switched default arrowheads to **Inkscape `Arrow1Mend` concave-notched feathered darts**, default internal strokes to **`0.85 px` crisp `#000000` hairlines**, and added white-first `paper_*` styles (`paper`, `paper_gray`, `paper_red`/`blue`/`green`/`yellow`/`orange`).
   - Added **handle-based routing** (`Node` anchors `.n`/`.s`/`.e`/`.w_pt` + `d.connect()`), smooth cubic Bézier `d.scurve()`, organic UE-CGRA `d.callout_arrow()` (`●───➤`), native publication **`d.math_text()`** (italic variables, upright operators/subcaptions), and the **Batten Micro-Glyph Kit** (`micro_alu`, `micro_regfile`, `micro_grid`, `micro_tokens`, `metric_table`).
   - Upgraded `audit_svg.py` &amp; `render_svg.mjs` with **over-bolding, rainbow-bloat, white-baseline, stroke-weight, and `0.5–2.0 px` alignment-drift linters**, plus `--thumb`, `--crop`, and `--pdf` modes, paired with a strict **V3 Comparative Visual Judge** (`MoE V2 → V3`: `bold` `83% → 8.8%`, chromatic fill hues `5 → 2`, alignment drifts `5 → 0`, Round-1 `22/30 REVISE` → Round-2 `28/30 PASS`).
