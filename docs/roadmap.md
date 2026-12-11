# `cb-skills` Roadmap

`cb-skills` is designed as a unified, open-source suite of academic visual skills sharing a single aesthetic DNA — **Prof. Christopher Batten's Cornell/BRG publication style** — and a single verification discipline (**Two-Stage Deterministic + Independent Visual Judge auditing**).

Every skill added to `skills/<name>/` follows three invariants:
1. **Shared palette &amp; typography**: uses [resources/cbatten.gpl](../resources/cbatten.gpl) (`cbatten` families A/B/C/D + crisp grayscale) and true-to-print **Times New Roman** or **Helvetica / Arial**.
2. **Zero-bloat academic density**: sized directly for 1-column (`3.33 in`) or 2-column (`7.0 in`) IEEE/ACM/NeurIPS layouts with minimal prose and clean vector output.
3. **Two-Stage Hybrid Audit**: deterministic metric gate (ink density, font-to-width ratio, clipping/overlap checks, palette conformance) followed by an independent Visual Judge subagent.

---

## Skill Pipeline

### 1. `batten-draw` — Technical &amp; Architecture SVG Diagrams *(v1.0 — Shipped)*
- **Scope**: Hardware datapaths, pipelines, caches, SoCs, NoCs, FSMs, ASIC/compiler toolflows, ML/systems architecture, and algorithmic visual explanations.
- **Stack**: Stdlib-only Python SVG 1.1 builder (`batten_svg.py`), `@resvg/resvg-js` / Inkscape renderer (`render_svg.mjs`), pastel-proof auditor (`audit_svg.py`), strict Visual Judge rubric.
- **Next enhancements (`v1.1`)**:
  - Native math sub/superscript helper (`d.math_text(...)`) folded directly into `batten_svg.py`
  - Built-in compact comparison table primitive (`d.metric_table(...)`) and 2D/3D mesh &amp; torus topology helpers
  - Optional PDF vector export alongside SVG + PNG for direct `\includegraphics{}` in LaTeX

---

### 2. `batten-style` — Python/PyMTL3 &amp; Rust/PyO3 Coding Style Guide &amp; Auditor *(v1.0 — Shipped)*
- **Scope**: Enforces Prof. Batten's Cornell/BRG code discipline — 2-space indentation, 74-column 4-tier comment banners (`===` / `---` / block / aligned inline), tabular vertical alignment, clean import grouping, PyMTL3 RTL idioms, and Rust/PyO3 safety &amp; formatting rules (Classic &amp; `rustfmt`-friendly modes).
- **Stack**: Zero-dependency Python 3 stdlib checkers (`check_style.py`, `check_python_style.py`, `check_rust_style.py` with `--git-diff` and JSON support), `resources/rustfmt.toml`, and verified canonical examples (`ex1_arbiter_rtl.py`, `ex2_bits_ops.rs`).
- **Next enhancements (`v1.1`)**:
  - Add SystemVerilog (`references/systemverilog.md` + `check_sv_style.py`) covering `vc_*` module headers, aligned port declarations, and `always_comb`/`always_ff` conventions
  - Add C/C++ (`references/cpp.md`) covering Cornell ECE 2400 / Verilator wrapper conventions

---

### 3. `batten-plot` — Publication-Grade Scientific Plots *(Next Up)*
- **Scope**: High-density empirical evaluation plots tailored for computer architecture, systems, and ML papers:
  - **Grouped &amp; stacked bar charts** (execution-time breakdowns, normalized speedups with `gmean` bar highlighted, energy/area breakdowns)
  - **Line, scaling &amp; Pareto frontiers** (latency vs. throughput, accuracy vs. FLOPs, roofline models)
  - **Heatmaps, CDFs, and small-multiples grids** aligned cleanly to single-column (`3.3–3.5 in`) and double-column (`6.8–7.1 in`) paper footprints
- **Design principles planned for `batten-plot`**:
  - **Authentic `cbatten.gpl` colorblind-aware &amp; grayscale-safe series mapping**: combines `cbatten` hues (`Blue C`, `Green C`, `Orange C`, `Red C`, `Yellow C`) with crisp black bar outlines (`0.6–0.8 pt`) and subtle hatching patterns so plots stay legible in B&amp;W print.
  - **Zero-chartjunk typography**: exact `8–9 pt` Times New Roman / Helvetica matching paper body captions, thin horizontal gridlines behind bars, direct on-plot annotations / compact single-row top legends (never huge side legends wasting 30% width), and tight bounding boxes (`bbox_inches="tight", pad_inches=0.02`).
  - **Two-Stage Plot Auditor**:
    - *Stage 1 (Deterministic)*: checks label/tick overlaps, clipped annotations, aspect ratio vs. column width, minimum print font size, legend occlusion of data ink, and exact `cbatten.gpl` color compliance.
    - *Stage 2 (Visual Judge)*: inspects the rendered PNG for data-ink ratio, bar/line legibility, axis clarity, baseline/geomean callout readability, and print-scale fidelity.
  - **Dual Vector Export**: clean Matplotlib / pure-SVG generator outputting editable **SVG**, LaTeX-ready **PDF**, and high-DPI **PNG**.

---

### 4. `batten-table` — Compact Academic Tables &amp; Architecture Matrices *(Planned)*
- **Scope**: Clean `booktabs` LaTeX tables and vector SVG architectural spec tables (microarchitecture parameters, hardware cost comparisons, system-level feature matrices) with restrained `cbatten.gpl` row/cell highlights (`Green A` for wins, `Red A` for bottlenecks, `Gray Light` for headers).

---

### 5. `batten-slides` — Dense Technical Talk &amp; Lecture Figures *(Planned)*
- **Scope**: 16:9 lecture and conference-talk diagrams in Prof. Batten's ECE 4750/5745 slide aesthetic — Helvetica/Arial primary typography, clean step-by-step highlight layers (`layer="step1"`, `layer="step2"`) for seamless slide animation builds in Beamer / Keynote / PowerPoint.

---

## Note on Unimplemented Skills

To keep agent skill auto-discovery clean in Antigravity and Claude Code, planned skills are tracked here in `docs/roadmap.md` and are only added under `skills/<skill-name>/SKILL.md` once their scripts, examples, auditor, and blind evaluation suite are complete and verified.
