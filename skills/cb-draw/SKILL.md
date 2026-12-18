---
name: cb-draw
description: >-
  Generate sleek, high-density, publication-grade technical SVG diagrams and high-DPI PNG
  renders in Prof. Christopher Batten's authentic Cornell/BRG academic paper & course visual
  style using Times New Roman or Helvetica typography, semantic cbatten.gpl block color grouping
  on clean white/lightest backgrounds, crisp hairline strokes, Inkscape feathered dart arrowheads,
  micro-glyphs, and a mandatory two-stage audit loop (pastel-proof + style-restraint deterministic
  auditor + spawned independent comparative Visual Judge subagent). Use whenever the user asks to
  draw, design, or reproduce hardware/computer architecture diagrams (datapaths, pipelines, caches,
  SoCs, NoCs, FSMs), ASIC/compiler toolflows, or systems/ML/algorithm architecture diagrams.
---

# Batten-Style Technical SVG Diagram Skill (`cb-draw` V4)

Create crisp, sleek, publication-dense, Inkscape-editable technical SVG diagrams and high-DPI PNG renders embodying **Prof. Christopher Batten's** authentic Cornell/BRG academic-paper and course visual style—paired with a mandatory **Two-Stage Hybrid Judge** (deterministic structural-ink + authentic color-hierarchy + alignment-drift auditor + independent comparative Visual Judge subagent).

## Quick Reference Map (Load Only What You Need)

| Purpose | File |
| :--- | :--- |
| The 10 Batten Principles & V3 Sleekness Rules | [references/principles.md](./references/principles.md) |
| `batten_svg.py` V3 Primitives, Darts, Curves, Math & Micro-Glyphs | [references/primitives.md](./references/primitives.md) |
| V3 Comparative & Forced-Defect Visual Judge Rubric | [references/judge_rubric.md](./references/judge_rubric.md) |
| Authentic Palette (`.gpl` & JSON) | [resources/cbatten.gpl](./resources/cbatten.gpl), [resources/palette.json](./resources/palette.json) |
| Working Reference Examples | [examples/](./examples/) |

---

## Mandatory 5-Step Workflow

### Step 1 — Structure Plan + Batten Stylist & Subtraction Budget (Before Writing Any SVG)

Never jump straight to coordinates or rainbow pastel boxes. Read [references/principles.md](./references/principles.md) and write a brief internal plan covering **two distinct passes**:

1. **Structure & Print-Scale Budget**:
   - **True-to-print canvas width**:
     - Single-column paper / vertical toolflow: **`340–460 px`** (`med_fs / W ≥ 2.1%`).
     - Compact SoC / Val-Rdy block diagram: **`480–580 px`**.
     - Double-column paper / complex datapath / 3-panel explanation: **`580–760 px`** (`med_fs / W ≥ 1.40%`).
   - **Font mode**: **`font_mode="times"`** (**Times New Roman** — default for academic papers, microarchitecture, algorithms, formal toolflows) OR **`font_mode="helvetica"`** (**Helvetica/Arial** — default for modern Val/Rdy SoCs, slides, course handouts). Box labels **`10.5–12.5 px`**, headers **`11.5–13.5 px`**, port/wire labels **`9.5–10.5 px`**.
   - **No default title/subtitle banner**: Omit top title/subtitle banners, decorative outer poster frames around `(a)`/`(b)`/`(c)`, and prose takeaway footer boxes unless the user explicitly asks for a standalone poster. Use terse technical tokens (`19.2 Tb/s`, `K₄`, `32b /`, `Top-2`) instead of sentences.
   - **Strict Leaf-Box Text Budget (`1–2` lines, `≤ 4–6` words, `≤ ~38` chars)**:
     - **Line 1**: short block/module name (`≤ 3` words, e.g., `Stage M Control`, `Lane RF`, `FSM Next-State`).
     - **Optional Line 2**: compact dimension or role token (`16×32b`, `9-state`, `4-to-1`, `Pure Moore`).
     - **Push details *out* of boxes**: put signal names on **wires**, draw hardware structure with **primitives** (`d.register`, `d.mux`, `d.alu`, `d.array_box`, `d.micro_*`), and leave code-level prose (`LOC`, `<<=`, `@=`, semicolons, `"drives ..."`, `"mixes ..."`) for the figure caption or surrounding text (or at most a 2–3 word callout badge like `4 latches` / `val ← rdy`).
   - **Zero-bloat box sizing**: Leaf boxes tightly hug their label (`d.auto_box(..., pad_x=6..10, pad_y=4..6)`), slim stage/crossbar ribbons are **`18–26 px`** tall, sibling gaps are **`8–24 px`**.

2. **V3 Batten Stylist, Color-Grouping & Subtraction Pass (CRITICAL for Clarity & Sleekness!)**:
   - **Subtraction test**: For every planned box, divider, badge, and label, ask *"If I delete this, does the reader lose the core mechanism?"* If not, delete it.
   - **V4 Authentic Prof. Batten Color Architecture (Empirically Verified across 93 Technical SVGs, 110+ Lecture Pages & 12 BRG Papers!)**:
     - **Canvas & Outer Structural Containers = Pure `#ffffff` White**: Keep the canvas and all outer grouping frames/containers/stage zones pure `#ffffff` white (with crisp `#000000` or same-hue `Tier D` frame strokes like `frame_blue`, `frame_yellow`). **NEVER tint a loose background container darker than large white child cards inside it!**
     - **Primary Grouped Blocks = `Tier A` Fill + Sturdy `1.05–1.30 px` Same-Hue `Tier D` Dark Border (`89.8%` of Prof. Batten's chromatic shapes!)**:
       - `green` (`#ecffd7` + `#2b5400`), `blue` (`#e8f6ff` + `#004455`), `yellow_warm` / `yellow` (`#f7f3cc` / `#fffbd7` + `#544300`), `orange` (`#ffedd7` + `#9e5500`), `red` (`#fed9d9` + `#800000`, delta/spotlight ONLY).
       - The dark same-hue `Tier D` border (`1.05–1.25 px`) on pure `#ffffff` white gives `Tier A` fills rich, crisp visual definition without harsh neon saturation!
     - **Sole Tier-B Workhorse = `Green B` (`#ccf59f`) / Sage (`#bee3a9`)**: Strictly for narrow clocked registers, pipeline regs, FIFOs, and small optimal highlights. **NEVER use `Blue B` (`#9be3f5`), `Yellow B` (`#fce94f`), `Orange B` (`#f5cd9e`), or `Red B` (`#f6a79d`) on diagram blocks** (`0 / 93` authentic SVGs; reserved for `cb-plot` charts!).
     - **2-Level Same-Hue Nesting (ONLY when nested children sit inside a `Tier A` parent of the same hue)**: Step darker using Prof. Batten's authentic **desaturated muted Inkscape siblings** (`green_nest` `#bee3a9`, `blue_nest` `#b7cee9`, `yellow_nest` `#decd87` / `yellow_gold` `#d5cd7c`, `gray_tint` `#cccccc`) — NEVER neon Tier B!
     - **Combinational Logic & Monochrome Paper Mode**: Keep RTL combinational gates (`alu`, `mux`, `+`, `cmp`) **pure `#ffffff` white + `#000000`**; pure grayscale (`#ffffff`, `#f2f2f2`, `#cccccc`) is also an authentic Batten paper style (`big.VLITTLE`, `EVE`).
     - Assign chromatic semantic groups strictly along the **Batten Color Priority Ladder**:
       **`0. White / Light Gray (Canvas, Outer Containers, Combinational Logic, Idle)` → `1. Green` → `2. Blue` → `3. Yellow (Warm Cream)` → `4. Orange` → `5. Red (Reserved Delta / Spotlight Only)`**.
   - **Black-Default Arrow Discipline**: Keep **all primary dataflow & inter-block arrows (and their wire labels) pure `#000000` black** (`81%` of authentic Prof. Batten arrows are pure black, even between colored blocks!). Reserve colored arrows strictly for an orthogonal secondary signal plane—soft steel-blue `#4588d6` (`ctrl_blue`) for RTL control signals, `#c51717` Red C for a single proposed delta/overlay, or `#5ca212` Green C for clock/metric planes—never paint all primary dataflow arrows in competing bright hues!
   - **Typographic Lightness Budget**: Keep **75–95% of all text regular weight (`bold=False`) pure `#000000` black** — including leaf box labels, formulas, and `(a)`/`(b)`/`(c)` captions! Reserve `bold=True` strictly for primary top-level headers/panel names.
   - **Visual Encoding Over Text Walls**: Use **micro-glyphs** (`d.micro_alu`, `d.micro_regfile`, `d.micro_grid`, `d.micro_tokens`), **sharp `rx=0` geometry** (reserve rounding for software/tool stages only), **sleek Inkscape dart arrowheads** (V3 default `arrow_style="dart"`), and **organic curved callouts** (`d.callout_arrow` with `●───➤`, `d.scurve`) where zooming or fanning out.

### Step 2 — Generate Clean, Inkscape-Editable SVG with `batten_svg.py` (V3)

Write a reproducible Python generator using [scripts/batten_svg.py](./scripts/batten_svg.py) (see [references/primitives.md](./references/primitives.md)):
- Use returned `Node` handles (`.n`, `.s`, `.e`, `.w_pt`, `.port_left(...)`, `.edge(...)`) with `d.connect(...)` / `d.scurve(...)` / `d.callout_arrow(...)` so sibling edges snap cleanly with zero alignment drift!
- Use native `d.math_text(...)` for equations, subscripts, superscripts, and italic math variables instead of raw regex hacks.
- Save with `d.save("<out>.svg", auto_fit=True, pad=8)`.

### Step 3 — Stage-1 Deterministic Audit + Print-Scale Thumbnail (`audit_svg.py`)

Run the V3 auditor (automatically renders 2× PNG + optional 1× print-scale thumbnail + pastel-proof structural ink + V3 style restraint & alignment-drift linters):

```bash
python <skill_dir>/scripts/audit_svg.py <diagram.svg> --png <diagram.png> --thumb <diagram_thumb.png>
```

Inspect **both** metrics and warnings:
- **Zero errors**, **`bloated == 0`**, **`verboseBoxes == 0`** (`maxBoxLines ≤ 2` on standard leaf boxes), **`text-vertical-cramped == 0`**, **`structInk ≥ 6.0%`** (`7.5–15%` papers), **`structDz ≤ 12%`**, **`fs/W`** above floor.
- **V4 Style Line**: aim for **`bold ≤ 35%`**, **`colorTxt ≤ 25%`**, **`hues = 0–4` purposeful semantic groups** (zero banned Tier-B fills `#fce94f`/`#9be3f5`/`#f5cd9e`/`#f6a79d`, zero container-darker-than-white-cards inversions, **`tierDBorder ≥ 75%`** on standalone chromatic blocks), **`medSw = 0.85–1.20 px`**, **`alignDrifts == 0`**.
- **Mandatory `6×` zoomed micro-crop** whenever the diagram contains tight small cells (`h ≤ 18 px`), micro-token strips, subscripted badges, or dense wire junctions (`node <skill_dir>/scripts/render_svg.mjs <diagram.svg> zoom.png --crop x0,y0,x1,y1 --scale 6`) so the Visual Judge can inspect internal box padding and subscript/descender clearance at surgical magnification!

### Step 4 — Stage-2 Independent Comparative Visual Judge Subagent (MANDATORY)

After Stage-1 passes, **spawn a fresh independent Visual Judge subagent** via `invoke_subagent`:
- `TypeName`: `"research"`
- `Role`: `"Batten Diagram Visual Judge"`
- `Prompt`: Include:
  1. Path to [references/judge_rubric.md](./references/judge_rubric.md) (V3 comparative rubric).
  2. Path to the rendered high-DPI PNG, the 1× print-scale thumbnail PNG, **and any `6×` zoomed micro-crop PNG** covering tight badges, micro-token cells (`h ≤ 18 px`), or dense junctions.
  3. The Stage-1 audit summary (including `Style:` metrics).
  4. The original user request / technical spec.
  5. Instruction to inspect the PNGs via `read_file`, perform a **Cold-Read print-scale check**, trace **every wire endpoint-to-endpoint**, identify concrete sleekness/restraint improvements on Round 1 (no rubber-stamping!), and return `VERDICT: PASS` or `VERDICT: REVISE`.

### Step 5 — Iterate Until `PASS` (Max 3 Rounds) & Deliver

- On `REVISE`, fix every prioritized geometry/restraint/routing item in the Python generator, re-run Stage-1 (`audit_svg.py`), and re-submit to the Visual Judge (up to 3 rounds).
- Deliver the clean `.svg`, high-DPI `.png`, reproducible `.py` generator (and optional vector `.pdf` via `render_svg.mjs --pdf`), reporting key metrics and Visual Judge score.
