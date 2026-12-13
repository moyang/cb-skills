---
name: cb-plot
description: >-
  Generate publication-grade, high-density academic SVG and high-DPI PNG scientific plots in
  Prof. Christopher Batten's authentic Cornell/BRG MICRO/ISCA/HPCA paper style using zero-dependency
  pure Python SVG 1.1 (`batten_plot.py`), Times New Roman or Helvetica typography, authentic
  cbatten.gpl Color Priority Ladder (Green -> Blue -> Yellow -> Orange -> Red), grayscale-safe
  SVG hatching and markers, and a mandatory Two-Stage Audit (deterministic AST + pixel plot auditor
  + independent Visual Judge subagent). Use whenever the user asks to plot experimental results,
  speedup bar charts with gmean, stacked execution/energy/area breakdowns, line/scaling sweeps,
  scatter/Pareto frontiers with iso-power contours, roofline models, heatmaps, or multi-panel
  evaluation figures.
---

# Batten-Style Academic Plot Skill (`cb-plot`)

Generate crisp, truthful, Inkscape-editable SVG 1.1 and high-DPI PNG scientific plots embodying **Prof. Christopher Batten's** Cornell/BRG academic publication aesthetic — with zero Python third-party dependencies (`batten_plot.py`) and a mandatory **Two-Stage Hybrid Audit** (deterministic plot auditor + independent Visual Judge subagent).

## Quick Reference Map (Load Only What You Need)

| Purpose | File |
| :--- | :--- |
| The 10 Batten Academic Plot Principles | [references/principles.md](./references/principles.md) |
| `batten_plot.py` API & Archetype Recipes (+ `.mplstyle`) | [references/primitives.md](./references/primitives.md) |
| Strict 30-Point Comparative Plot Visual Judge Rubric | [references/judge_rubric.md](./references/judge_rubric.md) |
| Authentic Palette (`.gpl`, JSON & Matplotlib `.mplstyle`) | [resources/cbatten.gpl](./resources/cbatten.gpl), [resources/palette.json](./resources/palette.json), [resources/cbatten.mplstyle](./resources/cbatten.mplstyle) |
| Verified Reference Examples | [examples/](./examples/) |

---

## Mandatory 5-Step Workflow

### Step 1 — Archetype, Column Width & Color-Priority Plan (Before Writing Code)

Read [references/principles.md](./references/principles.md) and commit to four decisions:
1. **True-to-Print Column Footprint**:
   - **Single-column (`~3.4 in`)**: `width=340–400`, `height=175–230` (aspect `1.5:1–2.1:1`).
   - **Double-column (`~7.0 in`)**: `width=640–720`, `height=180–250` (aspect `2.6:1–3.8:1`).
   - **Typography**: `font_mode="times"` (**Times New Roman** — paper default) or `font_mode="helvetica"` (**Helvetica/Arial** — slides/handouts). Keep ticks `9.0–10.0 px`, axis labels `10.0–11.0 px`, legends `8.8–9.5 px`, regular weight (`bold=False`) except optional `gmean`.
2. **Chart Archetype & Truthfulness**:
   - **Grouped bars**: always start linear Y-axis at `0.0`; add `baseline=1.0` for speedups, `gmean_index=-1` for geometric mean divider, and `clip_cap=True` for extreme outliers.
   - **Stacked breakdowns**: use `normalize=True` (0–100%) or normalized time, crisp `0.6 px` `#000000` borders, and grayscale-safe SVG `<pattern>` hatches (`use_hatches=True`).
   - **Line / Scatter / Pareto / Roofline**: use distinct grayscale-safe markers (`● ■ ▲ ◆ ▼`), open L-axes (`boxed=False`, no upper or right boundary lines), and subtle dashed iso-power / Pareto hulls.
3. **Strict `cbatten.gpl` Color Priority Ladder**:
   - Climb strictly **`0. White/Gray (Baseline) → 1. Green → 2. Blue → 3. Yellow → 4. Orange → 5. Red (Alert / Bottleneck / Focal Delta Only)`**, or use a monotonic **`"green_ramp"`** (`white → Green A → B → C → D`) for progressive architecture configs.
4. **Zero-Chartjunk Framing**:
   - Compact frameless top horizontal legend (`fig.legend(loc="top", framed=False)`), open L-axes (`boxed=False`, strictly no upper or right boundary lines), subtle dashed gridlines strictly behind data, and **no** giant top banner titles (LaTeX captions own figure titles).

### Step 2 — Generate Reproducible SVG with `batten_plot.py`

Write a clean, self-contained Python script using [scripts/batten_plot.py](./scripts/batten_plot.py) (see [references/primitives.md](./references/primitives.md)) and save with tight framing:
```python
fig.save("<plot>.svg", auto_fit=True, pad=6)
```
*(If the user specifically requires a Matplotlib script instead of pure SVG, apply [resources/cbatten.mplstyle](./resources/cbatten.mplstyle) and export SVG/PDF/PNG.)*

### Step 3 — Stage-1 Deterministic Plot Audit + 1× Print-Scale Thumbnail (`audit_plot.py`)

Run the deterministic Stage-1 auditor (renders 2× high-DPI PNG + 1× print-scale thumbnail + runs AST truthfulness, overlap, clipping, legend-occlusion, palette, and grayscale-safety checks):

```bash
python <skill_dir>/scripts/audit_plot.py <plot.svg> --png <plot.png> --thumb <plot_thumb.png>
```

Resolve **all errors** and inspect every warning (`errors == 0`, zero text overlap, zero clipping, zero legend-vs-data occlusion, linear bar baseline = `0`, `cbatten.gpl` compliance, `bboxFill ≥ 80%`).

### Step 4 — Stage-2 Independent Visual Judge Subagent (MANDATORY)

After Stage-1 passes, **spawn a fresh independent Visual Judge subagent** via `invoke_subagent`:
- `TypeName`: `"research"`
- `Role`: `"Batten Plot Visual Judge"`
- `Prompt`: Provide:
  1. Path to [references/judge_rubric.md](./references/judge_rubric.md).
  2. Paths to the **2× PNG** AND **1× print-scale thumbnail PNG**.
  3. The Stage-1 `audit_plot.py` summary.
  4. The user's data/plot specification.
  5. Instruction to inspect both PNGs via `read_file`, run the 1× Cold-Read Print-Scale Test, check every tick/axis/legend/bar/marker against the 30-point rubric with Round-1 Forced-Defect discipline, and return `VERDICT: PASS` or `VERDICT: REVISE`.

### Step 5 — Iterate Until `PASS` (Max 3 Rounds) & Deliver

- On `REVISE`, fix every prioritized item in the Python generator, re-run Stage-1 (`audit_plot.py`), and re-submit to the Visual Judge until `VERDICT: PASS` (`≥ 26/30`, every dimension `≥ 4/5`, zero hard defects).
- Deliver the clean `.svg`, high-DPI `.png`, reproducible `.py` script (and optional `.pdf` via `render_svg.mjs --pdf`), reporting Stage-1 metrics and Visual Judge score.
