<p align="center">
  <img src="assets/logo.svg" width="96" height="96" alt="CB Skills Logo" />
</p>

<h1 align="center">cb-skills</h1>

<p align="center">
  <strong>Publication-ready academic diagrams, scientific plots, and clean systems code — straight from your AI coding agent.</strong><br/>
  Inspired by Prof. Christopher Batten's (Cornell / BRG) computer architecture publication &amp; engineering aesthetic.
</p>

<p align="center">
  <a href="#whats-included">Skills</a> &bull;
  <a href="#showcase">Showcase</a> &bull;
  <a href="#installation">Installation</a> &bull;
  <a href="#example-prompts">Example Prompts</a>
</p>

---

## Why `cb-skills`?

AI-generated technical visuals often look like cluttered slide decks: oversized boxes, inconsistent colors, unreadable tiny fonts, and awkward arrows. **`cb-skills`** gives your coding agent a unified, publication-grade academic toolkit built for computer architecture, systems, VLSI, and ML research:

- **Paper-ready from the first draft**: Diagrams and plots are proportioned directly for single-column and double-column IEEE, ACM, and NeurIPS layouts with crisp **Times New Roman** or **Helvetica** typography.
- **Cohesive visual language**: One restrained Cornell/BRG academic color palette across figures and plots — pure white canvases, subtle grouped tints with crisp dark borders, clean open axes, and grayscale-safe print patterns.
- **Editable vector output**: Generates clean, layered **SVG** files ready for Inkscape or Illustrator, alongside high-DPI **PNG** (and optional **PDF**) exports.
- **Automatic quality checks**: Every figure and code review is verified automatically for legibility, spacing, alignment, and style consistency before delivery.

---

## What's Included

| Skill | What It Does | Outputs |
| :--- | :--- | :--- |
| [**`cb-draw`**](skills/cb-draw/SKILL.md) | Draws crisp, high-density technical diagrams — hardware datapaths, pipelines, caches, SoCs, NoCs, ASIC/compiler toolflows, ML architectures, and algorithm explainers | Editable SVG + High-DPI PNG *(+ PDF)* |
| [**`cb-plot`**](skills/cb-plot/SKILL.md) | Generates publication-grade scientific evaluation plots — grouped speedup bars with `gmean`, stacked breakdowns, scaling sweeps, Pareto &amp; iso-power frontiers, rooflines, and heatmaps | Editable SVG + High-DPI PNG *(+ `.mplstyle`)* |
| [**`cb-style`**](skills/cb-style/SKILL.md) | Enforces clean Cornell/BRG systems &amp; hardware coding conventions across **Python / PyMTL3** and **Rust / PyO3** (including git-diff auditing and `rustfmt.toml`) | Automated style checks &amp; formatting |

---

## Showcase

Every figure below was generated directly by `cb-skills` and is reproducible from its linked source script.

### Technical &amp; Architecture Diagrams (`cb-draw`)

**Google TPU 8i "Boardfly" Network Topology** — Multi-scale zoom from a 4-chip Building Block to an 8-BB copper group, 36-group optical pod, 7-hop critical path, and topology comparison table. ([SVG](docs/showcase/tpu_v8i_boardfly.svg) &bull; [Script](docs/showcase/tpu_v8i_boardfly.py))

<p align="center">
  <img src="docs/showcase/tpu_v8i_boardfly.png" alt="Google TPU 8i Boardfly Network Topology" width="760" />
</p>

**Mixture of Experts (MoE) Routing &amp; Expert Parallelism** — Three-panel walkthrough linking a Transformer MoE layer, sparse Top-2 token routing, and distributed All-to-All execution across devices. ([SVG](docs/showcase/moe_explained.svg) &bull; [Script](docs/showcase/moe_explained.py))

<p align="center">
  <img src="docs/showcase/moe_explained.png" alt="Mixture of Experts Architecture, Sparse Top-2 Routing, and Expert Parallelism" width="760" />
</p>

**Partitioned Boolean Quadratic Programming (PBQP)** — Formulation, cost matrices, exact graph reduction rules, and a worked LIFO back-propagation trace in one compact two-column figure. ([SVG](docs/showcase/pbqp_explained.svg) &bull; [Script](docs/showcase/pbqp_explained.py))

<p align="center">
  <img src="docs/showcase/pbqp_explained.png" alt="Partitioned Boolean Quadratic Programming Explained" width="760" />
</p>

**More Diagram Styles (`cb-draw`)**

| Pipelined RTL Datapath | Systems &amp; Serving Toolflow | Single-Column Microarchitecture |
| :---: | :---: | :---: |
| <img src="skills/cb-draw/examples/ex1_pipelined_mac.png" width="250" alt="Pipelined MAC Datapath" /> | <img src="skills/cb-draw/examples/ex2_llm_serving_flow.png" width="250" alt="LLM Serving Flow" /> | <img src="skills/cb-draw/examples/ex3_paper_microarch.png" width="250" alt="Dual-Lane Microarchitecture" /> |
| [SVG](skills/cb-draw/examples/ex1_pipelined_mac.svg) &bull; [Script](skills/cb-draw/examples/ex1_pipelined_mac.py) | [SVG](skills/cb-draw/examples/ex2_llm_serving_flow.svg) &bull; [Script](skills/cb-draw/examples/ex2_llm_serving_flow.py) | [SVG](skills/cb-draw/examples/ex3_paper_microarch.svg) &bull; [Script](skills/cb-draw/examples/ex3_paper_microarch.py) |

---

### Scientific Evaluation Plots (`cb-plot`)

**Grouped Speedup Bar Chart** — Normalized speedups across 9 benchmarks with a `1×` reference line, clipped outlier break, and separated `gmean` summary. ([SVG](skills/cb-plot/examples/ex1_speedup_bars.svg) &bull; [Script](skills/cb-plot/examples/ex1_speedup_bars.py))

<p align="center">
  <img src="skills/cb-plot/examples/ex1_speedup_bars.png" alt="Grouped Speedup Bar Chart" width="720" />
</p>

**Performance–Efficiency Pareto Frontier &amp; Scaling Sweep** — Two-panel evaluation combining iso-power contours and a Pareto frontier with a log-scale PE sweep and highlighted VLSI operating band. ([SVG](skills/cb-plot/examples/ex3_pareto_roofline.svg) &bull; [Script](skills/cb-plot/examples/ex3_pareto_roofline.py))

<p align="center">
  <img src="skills/cb-plot/examples/ex3_pareto_roofline.png" alt="Performance vs. Energy Efficiency Pareto Frontier and Scaling Sweep" width="720" />
</p>

**Normalized Execution-Time Breakdown** — Single-column stacked breakdown with grayscale-safe hatching and direct headline callouts. ([SVG](skills/cb-plot/examples/ex2_exec_breakdown.svg) &bull; [Script](skills/cb-plot/examples/ex2_exec_breakdown.py))

<p align="center">
  <img src="skills/cb-plot/examples/ex2_exec_breakdown.png" alt="Normalized Execution-Time Breakdown" width="420" />
</p>

---

### Clean Hardware &amp; Systems Code (`cb-style`)

`cb-style` brings Cornell/BRG readability conventions — 2-space indentation, 74-column section banners, vertically aligned declarations, clean PyMTL3 RTL idioms, and Rust/PyO3 best practices (with a bundled [`rustfmt.toml`](skills/cb-style/resources/rustfmt.toml)) — directly into your coding agent or CI checks:

```bash
python3 skills/cb-style/scripts/check_style.py path/to/your/code/
```

---

## Example Prompts

Once installed, simply describe what you need:

- **Diagrams (`cb-draw`)**: *"Draw a two-column paper figure explaining our 4-lane vector accelerator microarchitecture, highlighting the newly added cross-lane forwarding buffer."*
- **Plots (`cb-plot`)**: *"Plot normalized speedup over scalar for these 10 benchmarks with a gmean summary bar and a clipped outlier cap at 4×."*
- **Code Style (`cb-style`)**: *"Review my git diff in Python/PyMTL3 and Rust against Cornell BRG coding conventions."*

---

## Installation

**Prerequisites**: Python 3.10+ (standard library only) and Node.js 18+ (for PNG rendering; Inkscape CLI is also supported).

### Option 1 — Antigravity Plugin (Recommended)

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

### Option 2 — Automated Installer (Antigravity, Claude Code, or Project Workspace)

```bash
# macOS / Linux
git clone https://github.com/yo96/cb-skills.git && cd cb-skills
./scripts/install.sh --target antigravity-plugin   # or: antigravity-skills | claude | workspace
```

```powershell
# Windows (PowerShell)
git clone https://github.com/yo96/cb-skills.git; cd cb-skills
.\scripts\install.ps1 -Target antigravity-plugin   # or: antigravity-skills | claude | workspace
```

### Option 3 — Standalone Skill Copy

Each folder under `skills/` (`cb-draw`, `cb-plot`, `cb-style`) is self-contained and can be copied directly into `~/.gemini/config/skills/`, `~/.claude/skills/`, or `<your-repo>/.agents/skills/`. Run `npm install` once inside `cb-draw/scripts` or `cb-plot/scripts` to enable fast PNG rendering.

---

## Attribution &amp; License

- **Visual &amp; Style Attribution**: Inspired by the publication figures, course materials, color palette (`cbatten.gpl`), and coding conventions of **Prof. Christopher Batten** and the **Batten Research Group (BRG)** at Cornell University. This is an independent open-source project and is not officially affiliated with Cornell University or Prof. Batten.
- **License**: Released under the [MIT License](LICENSE). See [CONTRIBUTING.md](CONTRIBUTING.md) if you would like to contribute.
