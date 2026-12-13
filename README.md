<p align="center">
  <img src="assets/logo.svg" width="96" height="96" alt="CB Visual Skills Logo" />
</p>

<h1 align="center">cb-skills</h1>

<p align="center">
  <strong>Publication-grade academic visual &amp; coding-style skills for AI coding agents</strong><br/>
  Inspired by Prof. Christopher Batten's (Cornell / BRG) technical diagram, scientific plot &amp; engineering code aesthetic — featuring <code>cb-draw</code>, <code>cb-plot</code>, and <code>cb-style</code>, and expanding to academic tables and lecture visuals.
</p>

<p align="center">
  <a href="#skills-catalog">Skills</a> &bull;
  <a href="#showcase">Showcase</a> &bull;
  <a href="#installation">Installation</a> &bull;
  <a href="#how-the-two-stage-judge-works">Two-Stage Judge</a> &bull;
  <a href="docs/benchmarks.md">Benchmarks</a> &bull;
  <a href="docs/roadmap.md">Roadmap</a>
</p>

---

## Why `cb-skills`?

Most AI-generated technical figures suffer from poster-like bloat: sprawling whitespace corridors, tiny unreadable labels, inconsistent neon colors, decorative outer frames, and broken SVG text/arrow geometry.

**`cb-skills`** packages a growing suite of self-contained agent skills that share one cohesive academic visual system:
- **Authentic `cbatten.gpl` palette** ([resources/cbatten.gpl](resources/cbatten.gpl) &amp; [resources/palette.json](resources/palette.json)): restrained pastel semantic fills (`A`/`B`) paired with dark strokes (`D`) and crisp white/black defaults.
- **True-to-print typography**: **Times New Roman** (for IEEE/ACM/NeurIPS papers) and **Helvetica / Arial** (for modern systems, slides, and course handouts) sized directly to 1-column (`340–460 px`) or 2-column (`580–760 px`) paper widths.
- **Open-canvas, zero-bloat density**: no unsolicited poster banners, decorative outer boxes, or wordy prose callouts — just crisp structure, math/token labels, and Inkscape-editable SVG 1.1 layers.
- **Mandatory Two-Stage Audit Loop**: every generated asset passes both a deterministic AST + pixel analyzer and an independent **Visual Judge** subagent before delivery.

---

## Skills Catalog

| Skill | Status | Purpose | Output / Tooling |
| :--- | :---: | :--- | :--- |
| [**`cb-draw`**](skills/cb-draw/SKILL.md) | **Ready (`v1.5` / V4)** | Sleek hardware/architecture datapaths, SoCs, NoCs, ASIC/compiler toolflows, ML &amp; systems figures using Prof. Batten's authentic empirical color architecture (pure `#ffffff` containers, `Tier A` fills + sturdy `Tier D` dark borders, `Green B` narrow clocked regs, muted Step-2 nesting, zero neon Tier B), black-default arrows &amp; optical micro-padding | Inkscape SVG 1.1 + High-DPI PNG (+ optional PDF) |
| [**`cb-plot`**](skills/cb-plot/SKILL.md) | **Ready (`v1.0`)** | Publication-grade grouped speedup bars (`gmean`, clipped-bar `~` breaks), stacked breakdowns with grayscale-safe SVG hatches, multi-panel Pareto/iso-power/roofline/scaling sweeps, heatmaps | Pure Python SVG 1.1 + High-DPI PNG (+ `.mplstyle` &amp; optional PDF) |
| [**`cb-style`**](skills/cb-style/SKILL.md) | **Ready (`v1.0`)** | Batten / Cornell BRG coding style enforcement &amp; auditing for **Python / PyMTL3** (RTL, CL, FL, pytest) and **Rust / PyO3** (Classic &amp; `rustfmt`-friendly modes) | Stdlib-only Python AST/lexical checkers (`--git-diff`) + `rustfmt.toml` |
| **`cb-table`** | *Planned* | Compact booktabs-style academic comparison tables &amp; architectural spec matrices | LaTeX / SVG + PNG |
| **`cb-slides`** | *Planned* | Dense 16:9 lecture &amp; conference talk figures with incremental overlay layers | Layered SVG + PNG |

See [docs/roadmap.md](docs/roadmap.md) for the detailed architecture of upcoming skills, and [CONTRIBUTING.md](CONTRIBUTING.md) if you want to build or propose a new skill.

---

## Showcase

All showcase figures below were produced with `cb-draw` using pure Python (`batten_svg.py`), passed Stage-1 structural-ink &amp; box-tightness checks with `0 errors / 0 warnings`, and scored `28–30 / 30` from an independent Visual Judge. Every script under [docs/showcase/](docs/showcase/) is self-contained and reproducible.

### Google TPU 8i "Boardfly" Network Topology *(V4 Authentic `Tier A + Tier D` + Muted Step-2 Nesting)*
> Open-canvas 5-panel paper figure (`684×282 px`, Times New Roman, Visual Judge **29/30 PASS**): pure `#ffffff` outer frames (`Yellow D` `BB₀`, `Blue D` `Group G₀` &amp; `Src`/`Dst` groups), `Tier A + sturdy Tier D` semantic blocks (`Green A` chips, `Warm Yellow A` BBs, `Blue A` groups/optics, `Red A`/`Red C` worst-case 7-hop critical path &amp; `−56%` delta), and authentic `background-phs.svg` muted Step-2 nesting (`#bee3a9` `SRAM`/`HBM`, `#b7cee9` `CAE`) inside `C0`.
> Sources: [tpu_v8i_boardfly.py](docs/showcase/tpu_v8i_boardfly.py) &bull; [tpu_v8i_boardfly.svg](docs/showcase/tpu_v8i_boardfly.svg)

<p align="center">
  <img src="docs/showcase/tpu_v8i_boardfly.png" alt="Google TPU 8i Boardfly Network Topology in Batten Style" width="760" />
</p>

### Mixture of Experts (MoE) Routing &amp; Expert Parallelism *(V4 Authentic `Tier A + Tier D` + Muted Step-2 Tokens)*
> Open-canvas 3-panel paper figure (`672×258 px`, Times New Roman, Visual Judge **28/30 PASS**): pure `#ffffff` outer scopes across all 3 panels, `Tier A + sturdy Tier D` cross-panel color linkage (**Green A** = `t₁`/Dev 0, **Blue A** = `t₂`/Dev 1, **Warm Parchment Yellow A** = `Sparse MoE FFN` &amp; experts, **Orange A** = Router &amp; All-to-All collectives), muted Step-2 (`#bee3a9` / `#b7cee9`) micro-token slots, pure `#000000` black dataflow arrows, and organic curved zoom callout (`●───➤`).
> Sources: [moe_explained.py](docs/showcase/moe_explained.py) &bull; [moe_explained.svg](docs/showcase/moe_explained.svg)

<p align="center">
  <img src="docs/showcase/moe_explained.png" alt="Mixture of Experts Architecture, Sparse Top-2 Routing, and Expert Parallelism" width="760" />
</p>

### Partitioned Boolean Quadratic Programming (PBQP) *(V4 Authentic White Rule Frames + `Tier A + Tier D`)*
> Open-canvas 3-panel algorithm figure (`689×269 px`, Times New Roman, Visual Judge **28/30 PASS**): pure `#ffffff` `R0..RN` rule cards with crisp `Yellow D` frames, warm parchment `#f7f3cc` LIFO stack, `Blue A` folded nodes/cost vectors, `Red A` `∞`/eliminated `u`, and authentic 2-step `Green A → Green B` nesting in `3. R0 &amp; Back-Prop`.
> Sources: [pbqp_explained.py](docs/showcase/pbqp_explained.py) &bull; [pbqp_explained.svg](docs/showcase/pbqp_explained.svg)

<p align="center">
  <img src="docs/showcase/pbqp_explained.png" alt="Partitioned Boolean Quadratic Programming Explained" width="760" />
</p>

### Built-In Reference Examples (`skills/cb-draw/examples/` — All V4 Visual Judge 27–29/30 PASS)

| Pipelined RTL MAC (`times`) | LLM Serving Toolflow (`helvetica`) | Paper Microarchitecture (`times`) |
| :---: | :---: | :---: |
| <img src="skills/cb-draw/examples/ex1_pipelined_mac.png" width="250" alt="Pipelined MAC example" /> | <img src="skills/cb-draw/examples/ex2_llm_serving_flow.png" width="250" alt="LLM Serving Flow example" /> | <img src="skills/cb-draw/examples/ex3_paper_microarch.png" width="250" alt="Paper Microarchitecture example" /> |
| [ex1_pipelined_mac.py](skills/cb-draw/examples/ex1_pipelined_mac.py) | [ex2_llm_serving_flow.py](skills/cb-draw/examples/ex2_llm_serving_flow.py) | [ex3_paper_microarch.py](skills/cb-draw/examples/ex3_paper_microarch.py) |

### Academic Evaluation Plots (`cb-plot` — `skills/cb-plot/examples/`)

> Built with pure-stdlib Python `batten_plot.py` (zero `matplotlib`/`numpy` dependencies!), authentic `cbatten.gpl` Color Priority Ladder (`Green → Blue → Yellow → Orange → Red`), grayscale-safe SVG `<pattern>` hatches &amp; markers, and verified at **`29–30 / 30`** by an independent Visual Judge across both 2× renders and 1× print-scale thumbnails.

**Grouped Speedup Bars with `gmean` Divider &amp; Clipped Outlier Break (`675×192 px`, Visual Judge 30/30)** — [ex1_speedup_bars.py](skills/cb-plot/examples/ex1_speedup_bars.py) &bull; [ex1_speedup_bars.svg](skills/cb-plot/examples/ex1_speedup_bars.svg)
<p align="center">
  <img src="skills/cb-plot/examples/ex1_speedup_bars.png" alt="Grouped Speedup Bar Chart in Batten Style" width="720" />
</p>

**Multi-Panel Perf. vs. Energy Efficiency (Iso-Power + Pareto) &amp; Scaling Sweep (`673×237 px`, Visual Judge 30/30)** — [ex3_pareto_roofline.py](skills/cb-plot/examples/ex3_pareto_roofline.py) &bull; [ex3_pareto_roofline.svg](skills/cb-plot/examples/ex3_pareto_roofline.svg)
<p align="center">
  <img src="skills/cb-plot/examples/ex3_pareto_roofline.png" alt="Multi-Panel Pareto Frontier and Scaling Sweep in Batten Style" width="720" />
</p>

**Single-Column Stacked Execution-Time Breakdown with Grayscale-Safe Hatches (`379×220 px`, Visual Judge 29/30)** — [ex2_exec_breakdown.py](skills/cb-plot/examples/ex2_exec_breakdown.py) &bull; [ex2_exec_breakdown.svg](skills/cb-plot/examples/ex2_exec_breakdown.svg)
<p align="center">
  <img src="skills/cb-plot/examples/ex2_exec_breakdown.png" alt="Normalized Stacked Execution-Time Breakdown in Batten Style" width="420" />
</p>

---

## Installation

**Prerequisites**:
- **Python 3.10+** (standard library only — zero Python package dependencies!)
- **Node.js 18+** (for fast crisp PNG rendering via `@resvg/resvg-js`, or **Inkscape CLI** as a fallback)

### Option 1 — Antigravity Plugin (Recommended)

`cb-skills` ships a valid [`plugin.json`](plugin.json) so Antigravity discovers all included skills automatically — and picks up future skills like `cb-plot` on `git pull`.

**Clone directly into Antigravity's plugins folder:**

```bash
# macOS / Linux
git clone https://github.com/yo96/cb-skills.git ~/.gemini/config/plugins/cb-skills
cd ~/.gemini/config/plugins/cb-skills/skills/cb-draw/scripts && npm install
cd ~/.gemini/config/plugins/cb-skills/skills/cb-plot/scripts && npm install
```

```powershell
# Windows (PowerShell)
git clone https://github.com/yo96/cb-skills.git "$env:USERPROFILE\.gemini\config\plugins\cb-skills"
cd "$env:USERPROFILE\.gemini\config\plugins\cb-skills\skills\cb-draw\scripts"; npm install
cd "$env:USERPROFILE\.gemini\config\plugins\cb-skills\skills\cb-plot\scripts"; npm install
```

### Option 2 — Automated Installer Script

Clone anywhere and run the bundled installer for **Antigravity Plugin**, **Antigravity Global Skills**, **Claude Code**, or a **project workspace (`.agents/skills/`)**:

```bash
# macOS / Linux
git clone https://github.com/yo96/cb-skills.git
cd cb-skills
./scripts/install.sh --target antigravity-plugin   # or: antigravity-skills | claude | workspace
```

```powershell
# Windows (PowerShell)
git clone https://github.com/yo96/cb-skills.git
cd cb-skills
.\scripts\install.ps1 -Target antigravity-plugin   # or: antigravity-skills | claude | workspace
```

### Option 3 — Standalone Single Skill Copy

Every folder under `skills/<name>/` is **100% self-contained**. Copy `skills/cb-draw/`, `skills/cb-plot/`, and/or `skills/cb-style/` into:
- Antigravity global skills: `~/.gemini/config/skills/<skill-name>/`
- Claude Code global skills: `~/.claude/skills/<skill-name>/`
- Project-local agents folder: `<your-repo>/.agents/skills/<skill-name>/`

For `cb-draw` and `cb-plot`, install the PNG renderer once (`cb-style` needs no Node dependencies):
```bash
cd <installed-path>/cb-draw/scripts && npm install
cd <installed-path>/cb-plot/scripts && npm install
```

---

## How the Two-Stage Judge Works

Every `cb-draw` diagram goes through a closed verification loop before completion:

1. **Stage 1 — Deterministic Pastel-Proof &amp; Style-Restraint Auditor (`scripts/audit_svg.py` + `scripts/render_svg.mjs`)**:
   - Measures **dark structural ink** (`lum < 185` — preventing pale pastel fills from faking high visual density!), structural grid occupancy, interior dead-zone fraction, median font-to-width print scale (`fs/W`), hollow bloated leaf boxes, `cbatten.gpl` palette pairing, and SVG 1.1 compatibility.
   - **V4 Empirical Style &amp; Color-Hierarchy Linters**: bans non-authentic saturated Tier-B block fills (`#fce94f`, `#9be3f5`, `#f5cd9e`, `#f6a79d`, reserved for `cb-plot`), flags inverted tinted containers darker than loose white child boxes (`inverted-container-contrast`), tracks `tierDBorder` matching on chromatic blocks, catches over-bolding (`bold > 42%`), random 5-hue rainbow bloat, color-priority violations, and `0.5–2.0 px` sibling alignment drift — plus supports `--thumb` (1× print-scale thumbnail), `--crop x0,y0,x1,y1 --scale 6` zoomed micro-inspection, and `--pdf` vector export.
2. **Stage 2 — Independent Comparative Visual Judge Subagent (`references/judge_rubric.md`)**:
   - A fresh-context critic inspects both the high-DPI PNG and 1× print-scale thumbnail (plus zoomed crops on dense junctions) against a strict anti-inflation **30-point rubric** (Structural Density &amp; Calm Rhythm, Typographic Lightness &amp; Print Scale, White-First Restraint &amp; `cbatten.gpl` Discipline, Alignment/Routing &amp; Sleek Connectors, Hairline Craft &amp; Visual Encoding, and Technical Faithfulness &amp; Cold-Read Clarity).
   - Enforces a Round-1 forced-defect discipline and wire-by-wire endpoint tracing so subtle geometry or restraint flaws are caught and fixed before delivery.

### Blind Benchmark Highlights (6 Figures: Course + Published Papers)

Across **6 strictly blind fresh-context reproductions** — 3 Cornell ECE 4750/5745 course &amp; RTL diagrams plus 3 published Prof. Batten academic paper figures (IEEE Micro '20, MICRO '14, MICRO '22) — `cb-draw` achieved:
- **6 / 6** Stage-1 passes with **`0 errors / 0 warnings`** and **`0 bloated leaf boxes`**
- **28%–52% smaller canvas area** and **+50%–65% larger print font scale (`fs/W`)** compared to our initial V1 baseline
- **29/30 – 30/30** independent Visual Judge scores across all six blind figures

Read the full quantitative breakdown in [docs/benchmarks.md](docs/benchmarks.md).

---

## Repository Structure

```text
cb-skills/
├── plugin.json                    # Antigravity plugin manifest
├── assets/
│   └── logo.svg                   # Package icon (schematic + plot motif)
├── resources/                     # Shared visual identity across all skills
│   ├── cbatten.gpl                # Authentic Cornell/BRG Inkscape palette
│   └── palette.json               # Semantic style tokens & hex definitions
├── skills/
│   ├── cb-draw/                   # Self-contained SVG diagram skill (v1.1 / V3)
│   │   ├── SKILL.md               # Agent workflow & compact print-scale rules
│   │   ├── references/            # 10 Principles, API recipes, Visual Judge rubric
│   │   ├── resources/             # Local palette copy for standalone installs
│   │   ├── scripts/               # batten_svg.py, render_svg.mjs, audit_svg.py
│   │   └── examples/              # 3 verified reference examples (py/svg/png)
│   ├── cb-plot/                   # Self-contained academic plotting skill (v1.0)
│   │   ├── SKILL.md               # Plot workflow, print-scale & color-priority rules
│   │   ├── references/            # 10 Plot Principles, API recipes, Plot Judge rubric
│   │   ├── resources/             # cbatten.gpl, palette.json, cbatten.mplstyle
│   │   ├── scripts/               # batten_plot.py, render_svg.mjs, audit_plot.py
│   │   └── examples/              # 3 verified reference plots (py/svg/png)
│   └── cb-style/                  # Self-contained coding-style skill (v1.0)
│       ├── SKILL.md               # Multi-language workflow & quick rules
│       ├── references/            # Shared principles, Python/PyMTL3 & Rust/PyO3 guides
│       ├── resources/             # Ready-to-use rustfmt.toml (tab_spaces=2, max_width=74)
│       ├── scripts/               # check_style.py, check_python_style.py, check_rust_style.py
│       └── examples/              # Verified 0-warning Python RTL & Rust reference examples
├── scripts/
│   ├── install.ps1                # Windows installer
│   └── install.sh                 # macOS / Linux installer
└── docs/
    ├── showcase/                  # Reproducible paper-grade showcase figures
    ├── benchmarks.md              # V2 6-benchmark blind eval report
    └── roadmap.md                 # Planned skills: cb-plot, cb-table, cb-slides
```

---

## Auditing Code with `cb-style`

`cb-style` requires **Python 3.8+ standard library only** (zero Node or third-party dependencies):

```bash
# Audit Python/PyMTL3 and Rust files in one command (or pass --git-diff main..HEAD --changed-only)
python3 skills/cb-style/scripts/check_style.py skills/cb-style/examples/

# Audit Rust in rustfmt-friendly mode (matching skills/cb-style/resources/rustfmt.toml)
python3 skills/cb-style/scripts/check_rust_style.py --mode rustfmt path/to/rust/
```

---

## Reproducing a Showcase Figure Locally

```bash
# 1. Install the SVG->PNG renderer once
cd skills/cb-draw/scripts && npm install && cd ../../..

# 2. Regenerate a diagram + high-DPI PNG + Stage-1 audit
python docs/showcase/pbqp_explained.py
python skills/cb-draw/scripts/audit_svg.py docs/showcase/pbqp_explained.svg --png docs/showcase/pbqp_explained.png

# 3. Or regenerate a scientific plot + Stage-1 plot audit
python skills/cb-plot/examples/ex3_pareto_roofline.py
python skills/cb-plot/scripts/audit_plot.py skills/cb-plot/examples/ex3_pareto_roofline.svg --png skills/cb-plot/examples/ex3_pareto_roofline.png
```

---

## Attribution &amp; License

- **Visual Style &amp; Palette Attribution**: The typographic proportions, spatial density principles, and `cbatten.gpl` palette are inspired by and attributed to **Prof. Christopher Batten** and the **Batten Research Group (BRG)** at Cornell University. This repository is an independent open-source agent skills project and is not officially affiliated with Cornell University or Prof. Batten.
- **License**: Released under the [MIT License](LICENSE).
