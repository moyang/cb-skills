<p align="center">
  <img src="assets/logo.svg" width="96" height="96" alt="CB Visual Skills Logo" />
</p>

<h1 align="center">cb-skills</h1>

<p align="center">
  <strong>Publication-grade academic visual &amp; coding-style skills for AI coding agents</strong><br/>
  Inspired by Prof. Christopher Batten's (Cornell / BRG) technical diagram &amp; engineering code aesthetic — featuring <code>batten-draw</code> and <code>batten-style</code>, and expanding to scientific plots, tables, and lecture visuals.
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
| [**`batten-draw`**](skills/batten-draw/SKILL.md) | **Ready (`v1.1` / V3)** | Sleek white-first hardware/architecture datapaths, SoCs, NoCs, ASIC/compiler toolflows, ML &amp; systems figures | Inkscape SVG 1.1 + High-DPI PNG (+ optional PDF) |
| [**`batten-style`**](skills/batten-style/SKILL.md) | **Ready (`v1.0`)** | Batten / Cornell BRG coding style enforcement &amp; auditing for **Python / PyMTL3** (RTL, CL, FL, pytest) and **Rust / PyO3** (Classic &amp; `rustfmt`-friendly modes) | Stdlib-only Python AST/lexical checkers (`--git-diff`) + `rustfmt.toml` |
| **`batten-plot`** | *Planned* | Publication-grade academic bar charts, stacked breakdowns, line/Pareto/roofline plots, and multi-panel experiment figures using `cbatten.gpl` | Vector SVG / PDF + High-DPI PNG |
| **`batten-table`** | *Planned* | Compact booktabs-style academic comparison tables &amp; architectural spec matrices | LaTeX / SVG + PNG |
| **`batten-slides`** | *Planned* | Dense 16:9 lecture &amp; conference talk figures with incremental overlay layers | Layered SVG + PNG |

See [docs/roadmap.md](docs/roadmap.md) for the detailed architecture of upcoming skills, and [CONTRIBUTING.md](CONTRIBUTING.md) if you want to build or propose a new skill.

---

## Showcase

All showcase figures below were produced with `batten-draw` using pure Python (`batten_svg.py`), passed Stage-1 structural-ink &amp; box-tightness checks with `0 errors / 0 warnings`, and scored `28–30 / 30` from an independent Visual Judge. Every script under [docs/showcase/](docs/showcase/) is self-contained and reproducible.

### Google TPU 8i "Boardfly" Network Topology
> Open-canvas 5-panel paper figure (`684×281 px`, Times New Roman, Visual Judge **29/30**): 4-chip `K₄` Building Block, 8-BB `K₈` Copper Group, 36-Group OCS Pod, 7-hop inter-group trace, and 3D Torus vs. Boardfly table.
> Sources: [tpu_v8i_boardfly.py](docs/showcase/tpu_v8i_boardfly.py) &bull; [tpu_v8i_boardfly.svg](docs/showcase/tpu_v8i_boardfly.svg)

<p align="center">
  <img src="docs/showcase/tpu_v8i_boardfly.png" alt="Google TPU 8i Boardfly Network Topology in Batten Style" width="760" />
</p>

### Mixture of Experts (MoE) Routing &amp; Expert Parallelism *(V3 Sleek White-First Style)*
> Open-canvas 3-panel paper figure (`672×256 px`, Times New Roman, **V3 Comparative Visual Judge 28/30**): white-first hairline blocks (`sw=0.85 px`, `bold=8.8%`), strict Batten color priority (Priority 1 Green `t₁`, Priority 2 Blue `t₂`, reserving Red for hazards/deltas), organic UE-CGRA curved zoom callout (`●───➤`), Inkscape feathered darts, single-crossing Top-2 routing, embedded micro-token slots, and `EP=2` All-to-All crossbars.
> Sources: [moe_explained.py](docs/showcase/moe_explained.py) &bull; [moe_explained.svg](docs/showcase/moe_explained.svg)

<p align="center">
  <img src="docs/showcase/moe_explained.png" alt="Mixture of Experts Architecture, Sparse Top-2 Routing, and Expert Parallelism" width="760" />
</p>

### Partitioned Boolean Quadratic Programming (PBQP)
> Open-canvas 3-panel algorithm figure (`689×271 px`, Times New Roman, Visual Judge **30/30**): PBQP objective &amp; concrete 3-node cost matrices, exact/heuristic reduction rules (`R0`, `R1`, `R2`, `RN`), and worked LIFO stack back-propagation.
> Sources: [pbqp_explained.py](docs/showcase/pbqp_explained.py) &bull; [pbqp_explained.svg](docs/showcase/pbqp_explained.svg)

<p align="center">
  <img src="docs/showcase/pbqp_explained.png" alt="Partitioned Boolean Quadratic Programming Explained" width="760" />
</p>

### Built-In Reference Examples (`skills/batten-draw/examples/`)

| Pipelined RTL MAC (`helvetica`) | LLM Serving Toolflow (`helvetica`) | Paper Microarchitecture (`times`) |
| :---: | :---: | :---: |
| <img src="skills/batten-draw/examples/ex1_pipelined_mac.png" width="250" alt="Pipelined MAC example" /> | <img src="skills/batten-draw/examples/ex2_llm_serving_flow.png" width="250" alt="LLM Serving Flow example" /> | <img src="skills/batten-draw/examples/ex3_paper_microarch.png" width="250" alt="Paper Microarchitecture example" /> |
| [ex1_pipelined_mac.py](skills/batten-draw/examples/ex1_pipelined_mac.py) | [ex2_llm_serving_flow.py](skills/batten-draw/examples/ex2_llm_serving_flow.py) | [ex3_paper_microarch.py](skills/batten-draw/examples/ex3_paper_microarch.py) |

---

## Installation

**Prerequisites**:
- **Python 3.10+** (standard library only — zero Python package dependencies!)
- **Node.js 18+** (for fast crisp PNG rendering via `@resvg/resvg-js`, or **Inkscape CLI** as a fallback)

### Option 1 — Antigravity Plugin (Recommended)

`cb-skills` ships a valid [`plugin.json`](plugin.json) so Antigravity discovers all included skills automatically — and picks up future skills like `batten-plot` on `git pull`.

**Clone directly into Antigravity's plugins folder:**

```bash
# macOS / Linux
git clone https://github.com/yo96/cb-skills.git ~/.gemini/config/plugins/cb-skills
cd ~/.gemini/config/plugins/cb-skills/skills/batten-draw/scripts && npm install
```

```powershell
# Windows (PowerShell)
git clone https://github.com/yo96/cb-skills.git "$env:USERPROFILE\.gemini\config\plugins\cb-skills"
cd "$env:USERPROFILE\.gemini\config\plugins\cb-skills\skills\batten-draw\scripts"; npm install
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

Every folder under `skills/<name>/` is **100% self-contained** (it carries its own `resources/cbatten.gpl` and `scripts/package.json`). Copy `skills/batten-draw/` into:
- Antigravity global skills: `~/.gemini/config/skills/batten-draw/`
- Claude Code global skills: `~/.claude/skills/batten-draw/`
- Project-local agents folder: `<your-repo>/.agents/skills/batten-draw/`

Then install the PNG renderer once:
```bash
cd <installed-path>/batten-draw/scripts
npm install
```

---

## How the Two-Stage Judge Works

Every `batten-draw` diagram goes through a closed verification loop before completion:

1. **Stage 1 — Deterministic Pastel-Proof &amp; Style-Restraint Auditor (`scripts/audit_svg.py` + `scripts/render_svg.mjs`)**:
   - Measures **dark structural ink** (`lum < 185` — preventing pale pastel fills from faking high visual density!), structural grid occupancy, interior dead-zone fraction, median font-to-width print scale (`fs/W`), hollow bloated leaf boxes, `cbatten.gpl` palette pairing, and SVG 1.1 compatibility.
   - **V3 Sleekness Linters**: flags over-bolding (`bold > 42%`), rainbow pastel bloat (`≥ 4` chromatic fill hues), low white/neutral baseline, heavy internal borders, and `0.5–2.0 px` sibling alignment drift — plus supports `--thumb` (1× print-scale thumbnail), `--crop x0,y0,x1,y1 --scale 6` zoomed micro-inspection, and `--pdf` vector export.
2. **Stage 2 — Independent Comparative Visual Judge Subagent (`references/judge_rubric.md`)**:
   - A fresh-context critic inspects both the high-DPI PNG and 1× print-scale thumbnail (plus zoomed crops on dense junctions) against a strict anti-inflation **30-point rubric** (Structural Density &amp; Calm Rhythm, Typographic Lightness &amp; Print Scale, White-First Restraint &amp; `cbatten.gpl` Discipline, Alignment/Routing &amp; Sleek Connectors, Hairline Craft &amp; Visual Encoding, and Technical Faithfulness &amp; Cold-Read Clarity).
   - Enforces a Round-1 forced-defect discipline and wire-by-wire endpoint tracing so subtle geometry or restraint flaws are caught and fixed before delivery.

### Blind Benchmark Highlights (6 Figures: Course + Published Papers)

Across **6 strictly blind fresh-context reproductions** — 3 Cornell ECE 4750/5745 course &amp; RTL diagrams plus 3 published Prof. Batten academic paper figures (IEEE Micro '20, MICRO '14, MICRO '22) — `batten-draw` achieved:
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
│   ├── batten-draw/               # Self-contained SVG diagram skill (v1.1 / V3)
│   │   ├── SKILL.md               # Agent workflow & compact print-scale rules
│   │   ├── references/            # 10 Principles, API recipes, Visual Judge rubric
│   │   ├── resources/             # Local palette copy for standalone installs
│   │   ├── scripts/               # batten_svg.py, render_svg.mjs, audit_svg.py
│   │   └── examples/              # 3 verified reference examples (py/svg/png)
│   └── batten-style/              # Self-contained coding-style skill (v1.0)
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
    └── roadmap.md                 # Planned skills: batten-plot, batten-table, batten-slides
```

---

## Auditing Code with `batten-style`

`batten-style` requires **Python 3.8+ standard library only** (zero Node or third-party dependencies):

```bash
# Audit Python/PyMTL3 and Rust files in one command (or pass --git-diff main..HEAD --changed-only)
python3 skills/batten-style/scripts/check_style.py skills/batten-style/examples/

# Audit Rust in rustfmt-friendly mode (matching skills/batten-style/resources/rustfmt.toml)
python3 skills/batten-style/scripts/check_rust_style.py --mode rustfmt path/to/rust/
```

---

## Reproducing a Showcase Figure Locally

```bash
# 1. Install the SVG->PNG renderer once
cd skills/batten-draw/scripts && npm install && cd ../../..

# 2. Regenerate SVG + high-DPI PNG + Stage-1 audit
python docs/showcase/pbqp_explained.py
python skills/batten-draw/scripts/audit_svg.py docs/showcase/pbqp_explained.svg --png docs/showcase/pbqp_explained.png
```

---

## Attribution &amp; License

- **Visual Style &amp; Palette Attribution**: The typographic proportions, spatial density principles, and `cbatten.gpl` palette are inspired by and attributed to **Prof. Christopher Batten** and the **Batten Research Group (BRG)** at Cornell University. This repository is an independent open-source agent skills project and is not officially affiliated with Cornell University or Prof. Batten.
- **License**: Released under the [MIT License](LICENSE).
