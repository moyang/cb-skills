---
name: batten-draw
description: >-
  Generate high-density, publication-grade technical SVG diagrams and high-DPI PNG renders
  in Prof. Christopher Batten's authentic Cornell/BRG academic paper & course visual style
  using Times New Roman or Helvetica typography, the cbatten.gpl palette, tight zero-bloat
  packing, clean Inkscape-editable SVG layers, and a mandatory two-stage audit loop
  (pastel-proof deterministic structural-ink/box-tightness auditor + spawned independent
  Visual Judge subagent). Use whenever the user asks to draw, design, or reproduce hardware/
  computer architecture diagrams (datapaths, pipelines, caches, SoCs, NoCs, FSMs), ASIC/
  compiler toolflows, or general systems/ML/software architecture diagrams as SVG and PNG.
---

# Batten-Style Technical SVG Diagram Skill (`batten-draw`)

Create crisp, publication-dense, Inkscape-editable technical SVG diagrams and high-DPI PNG renders embodying **Prof. Christopher Batten's** authentic Cornell/BRG academic-paper and course visual style—paired with a mandatory **Two-Stage Hybrid Judge** (pastel-proof structural-ink + box-tightness + print-scale AST/pixel auditor + independent strict Visual Judge subagent).

## Quick Reference Map (Load Only What You Need)

| Purpose | File |
| :--- | :--- |
| The 10 Batten Principles & Anti-Patterns (V2 Paper-Calibrated) | [references/principles.md](./references/principles.md) |
| `batten_svg.py` Primitives & Paper Compaction Recipes | [references/primitives.md](./references/primitives.md) |
| Strict Visual Judge Subagent Prompt & Rubric | [references/judge_rubric.md](./references/judge_rubric.md) |
| Authentic Palette (`.gpl` & JSON) | [resources/cbatten.gpl](./resources/cbatten.gpl), [resources/palette.json](./resources/palette.json) |
| Working Reference Examples | [examples/](./examples/) |

---

## Mandatory 5-Step Workflow

### Step 1 — Plan the Compact Print-Scale Budget (Before Writing Any SVG)

Never jump straight to bloated coordinates. Read [references/principles.md](./references/principles.md) and write a brief internal spatial plan covering:
1. **True-to-print canvas width & default font mode**:
   - **Single-column paper / vertical toolflow**: **`340–460 px` wide** (target `med_fs / W ≥ 2.1%`).
   - **Compact SoC / Val-Rdy block diagram**: **`480–580 px` wide**.
   - **Double-column paper / complex RTL datapath**: **`580–760 px` wide** (target `med_fs / W ≥ 1.40%`).
   - **Font mode**: Choose **`font_mode="times"`** (**Times New Roman** — default for academic papers, microarchitecture, frameworks, formal toolflows) OR **`font_mode="helvetica"`** (**Helvetica/Arial** — default for modern systems, Val/Rdy SoCs, slides, course handouts). Keep box labels **`11–13 px`**, headers **`12–14 px`**, port/wire labels **`9.5–11 px`**.
2. **Zero-bloat box sizing, tight corridors & minimal prose**:
   - **No default title/subtitle block**: Omit top title/subtitle banners and prose takeaway footer boxes unless the user explicitly asks for a standalone poster or self-contained sheet. Let `(a)`/`(b)`/`(c)` subpanels sit directly on open white paper (borders only for real hardware/logical scopes), using terse technical tokens (`19.2 Tb/s`, `K₄`, `32b /`, `argmin`) instead of descriptive sentences.
   - Leaf boxes MUST tightly hug their text (`d.auto_box(..., pad_x=6..10, pad_y=4..6)`). Slim bars (`Front End`, `Issue`, `Back End`, `Funnel/Router`, `Crossbar`, `L1 I$/D$`) should be **`18–26 px` tall**!
   - Keep sibling gaps tight (**`8–24 px`**; `30–46 px` only where multi-wire bundles or Val/Rdy lassos physically sit).
   - Never add an unrequested filler legend box to disguise a too-wide layout—shrink the layout instead!
3. **Restrained `cbatten.gpl` semantic color discipline**:
   - Decide whether crisp **monochrome/grayscale paper style** (white baseline + `#d9d9d9` shaded deltas, like `big.VLITTLE` / `PyMTL3` / `tut09-proc-xcel`) OR **focused `cbatten.gpl` semantic accents** (1–3 Tier A/B + matching Tier D pairs: `reg`/`sram` Green, `control` Blue + `ctrl_blue` wires, `tool` soft Yellow A, `interface` Orange, `highlight` Red A+D + `Red C` delta arrows) best serves the figure. Avoid rainbow pastel bloat!
4. **Refined paper strokes**: Use `sw=0.9–1.05` for internal blocks/wires, `sw=1.15–1.4` for outer containers/frames, `sw=0.75–0.85` for dashed dividers/lassos/leaders.

### Step 2 — Author the Clean, Inkscape-Editable SVG

Read [references/primitives.md](./references/primitives.md). Write a concise Python generator script using [scripts/batten_svg.py](./scripts/batten_svg.py) (`auto_box`, `array_box`, `mini_queue`, `compact_list_box`, `vertical_alu`, `vertical_mux`, `register`, `sram`, `stacked_box`, `mux`, `alu`, `bitstruct_bar`, `val_rdy`, `zoom_callout`, `subpanel_caption`, `wire`, `ctrl_wire`, `dot`, `glossary`). For bespoke shapes/curves, use `d.add_raw(..., layer=..., bbox=...)` or refine standard SVG directly—**never use `<foreignObject>`, `<filter>` drop shadows, gradients, or external URLs**.

Save with `d.save("<output>.svg", auto_fit=True, pad=8)` so outer margins stay crisp (~2%).

### Step 3 — Render High-DPI PNG & Run Stage-1 Pastel-Proof Structural Audit

Run [scripts/audit_svg.py](./scripts/audit_svg.py) (invokes [scripts/render_svg.mjs](./scripts/render_svg.mjs) with explicit Times New Roman + Arial/Helvetica font mapping and computes both AST tightness/font-scale checks and **pastel-proof structural-ink** pixel metrics):

```bash
python <skill_dir>/scripts/audit_svg.py <output>.svg --png <output>.png --scale 2
```

- If `audit_svg.py` reports **ANY errors** (`errors > 0`) — OR density/typography warnings like `bloated-hollow-box`, `font-scale-borderline`, `low-structural-ink`, `canvas-too-wide` — **fix the root layout immediately** (shrink hollow boxes, trim horizontal/vertical corridors, bump labels relative to canvas width) and re-run until `errors == 0` and structural density is strong (`structInk ≥ 6.0%`, `structDz ≤ 12%`, `bloated == 0`)!
- For custom DPI export: `node <skill_dir>/scripts/render_svg.mjs <output>.svg <output>.png --scale 3` (or `--width 1800`).

### Step 4 — Spawn Independent Strict Visual Judge Subagent (`invoke_subagent`)

Once Stage-1 passes cleanly (`errors == 0`), **you MUST spawn an independent Visual Judge subagent** via `invoke_subagent` (`TypeName: "research"` or `"self"`, `Role: "Batten Diagram Visual Judge"`, `Model: "inherit"`).

Pass the Judge subagent:
1. Exact path to [references/judge_rubric.md](./references/judge_rubric.md) (instruct it to read and enforce the strict anti-inflation rubric).
2. Exact path to the rendered `<output>.png` (instruct it to visually inspect via `read_file`).
3. Exact path to `<output>.svg`.
4. The full Stage-1 `audit_svg.py` output (including `structInk`, `structOcc`, `structDz`, `fs/W`, `boxFill`, `bloated`, and any warnings).
5. The original user diagram specification (components, connections, domain, form factor).

### Step 5 — Critique-and-Revise Loop (Max 3 Rounds) & Deliver

- **If `VERDICT: REVISE`**:
  1. Apply **all** priority fixes from the Judge (structural compaction, shrinking hollow boxes, increasing print-scale typography, rerouting/aligning wires).
  2. Re-generate `<output>.svg`, re-run `audit_svg.py` (`errors == 0`), and message the same Judge subagent via `send_message` with the updated PNG path and metrics for re-audit.
  3. Repeat until `VERDICT: PASS` (≥ 26/30, every dimension ≥ 4/5) or **3 revision rounds** are completed.
- **If `VERDICT: PASS`** (or max 3 rounds reached):
  - Deliver clickable links to both `<output>.svg` and high-DPI `<output>.png` (plus generator `.py`), summarizing the final Stage-1 structural metrics (`structInk`, `structOcc`, `structDz`, `fs/W`, `bloated`) and Visual Judge score.
