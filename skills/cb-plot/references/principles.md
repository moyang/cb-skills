# The 10 Prof. Christopher Batten Academic Plot Principles (`cb-plot`)

Empirically distilled from Prof. Christopher Batten's Cornell BRG published evaluation figures across MICRO '14 (*XLOOPS*, *PyMTL*), HPCA '21 (*UE-CGRA*), MICRO '22 (*big.VLITTLE*), ISCA '24 (*HammerBlade*), MICRO '25 (*SMX*), and `cornell-brg/processor-trends`.

---

## 1. True-to-Print Column Footprints & Compact Aspect Ratios
Design plots directly at their IEEE/ACM/NeurIPS column footprint so every tick, unit, and legend glyph prints at authentic body/caption scale — never generate a giant bloated square figure and scale it down by 3× in LaTeX!

| Paper Footprint | Canvas Width | Typical Height | Aspect Ratio | Classic Examples |
| :--- | :---: | :---: | :---: | :--- |
| **Single-column** (`~3.4 in`) | **`340–400 px`** | `175–230 px` | `1.5:1 – 2.1:1` | Single breakdown bar chart, 1-panel VLSI scatter/roofline |
| **Double-column** (`~7.0 in`) | **`640–720 px`** | `180–250 px` | `2.6:1 – 3.8:1` | 10–16 benchmark grouped bars + `gmean`, 2–3 panel sweeps/Pareto |
| **Multi-row small multiples** (`~7.0 in`) | **`660–720 px`** | `280–360 px` | `1.9:1 – 2.5:1` | 2×2 or 2×3 scaling grids, split 2-row benchmark suites |

## 2. Authentic Academic Typography & Calm Weight Restraint
- **Default paper font (`font_mode="times"`)**: **Times New Roman** (exact match to IEEE/ACM/MICRO/HPCA/ISCA paper text).
- **Modern / talk / handout font (`font_mode="helvetica"`)**: **Helvetica / Arial** (clean match to slides, course labs, and modern systems plots).
- **Print-scale font sizes**:
  - Tick labels: **`9.0–10.0 px`**
  - Axis labels & subpanel titles `(a)`/`(b)`: **`10.0–11.0 px`**
  - Legend labels: **`8.8–9.5 px`**
  - Direct annotations & bar cap callouts: **`8.2–9.0 px`** (strict absolute floor `≥ 7.5 px`)
- **Regular weight by default (`bold=False`)**: Keep ticks, axis labels, legends, and `(a)`/`(b)` captions in crisp regular `#000000` black (`bold ≤ 35%`). Reserve bold strictly for the **`gmean`** summary tick or a single focal callout.
- **Proper math formatting**: Use `10^{0}`, `10^{2}`, `μm^{2}`, `1.6×`, and true Unicode minus `−` (`U+2212`).

## 3. Data Truthfulness & Scale Integrity (Non-Negotiable)
- **Linear bar charts MUST start at `y = 0`**: Never truncate a linear bar chart's Y-axis to exaggerate small differences. Use a line/dot plot if magnifying a narrow band around a baseline.
- **Explicit units on every quantitative axis**: e.g., `Speedup (×)`, `Normalized Exec. Time`, `Energy Eff. (GOPS/W)`, `Throughput (GFLOP/s)`.
- **Explicit baseline reference rule**: On normalized speedup / execution-time charts, draw a crisp horizontal baseline at `y = 1.0` (`baseline=1.0`) so `>1×` gains vs. `<1×` slowdowns read instantaneously.
- **Honest outlier capping (`clip_cap=True`)**: When one extreme benchmark compresses all remaining bars into a tiny strip, cap the outlier at `y_max` with a crisp white wave break (`~`) across the bar top and print the exact value directly above the cap (classic *big.VLITTLE* & *SMX* idiom).

## 4. Authentic `cbatten.gpl` Color Priority Ladder
Climb chromatic color strictly from calm to alert — never reach for rainbow neon or casual Red on ordinary peer bars:

| Priority | Role | Bar Fill (Tier B + `#000` border) | Line / Marker Ink (Tier C/D) |
| :---: | :--- | :--- | :--- |
| **0 (Baseline)** | Control / Scalar / Baseline | `white` (`#ffffff`) or `gray_light` (`#e6e6e6`) | `gray_dark` (`#404040`) |
| **1 (Primary)** | First / Primary Series | **Green B** (`#ccf59f`) | **Green C** (`#5ca212`) |
| **2 (Peer)** | Second Series | **Blue B** (`#9be3f5`) | **Control Blue** (`#1b75bc`) |
| **3 (Tertiary)** | Third Series | **Yellow B** (`#fce94f`) | **Yellow D** (`#544300`) / **C** (`#dcc500`) |
| **4 (Boundary)** | Fourth Series | **Orange B** (`#f5cd9e`) | **Orange C** (`#df851b`) |
| **5 (Alert / Focal)** | Bottleneck / Stall / Proposed Delta | **Red B** (`#f6a79d`) | **Red C** (`#c51717`) |

- **Monotonic single-hue ramp option (`"green_ramp"` / `"blue_ramp"`)**: For ordered architectural progressions (e.g., *Scalar → +SIMD → +Prefetch → +XLOOPS*), use `white → Green A → Green B → Green C → Green D` (authentic *XLOOPS* Fig. 5 & 9!).

## 5. Grayscale & Print-Safe Redundant Encoding
Every plot must remain 100% legible when printed in monochrome or read by colorblind reviewers:
- **Bars**: Always draw a crisp **`0.6–0.7 px` `#000000` outline** around every bar and stacked segment. When `≥ 4` multi-hue categories appear (especially stacked breakdowns), combine color with native SVG `<pattern>` hatches (`""`, `"///"`, `"..."`, `"\\\\\\"`, `"xxx"`).
- **Lines & Scatter**: Assign every series a **distinct marker geometry** (`●`, `■`, `▲`, `◆`, `▼`, `×`, `★`) with crisp `#000000` marker outlines (`0.6 px`) and optional dash differentiation (`solid`, `dashed`, `dotted`).

## 6. High Data-Ink Ratio: Clean Open L-Axes & Subtle Background Grids
- **Open L-axes everywhere (`boxed=False`)**: Keep **only** crisp left and bottom spines (`0.85 px` `#000000`) — **never** draw upper or right boundary lines on bar charts, line sweeps, scatter/Pareto frontiers, or rooflines (matching Prof. Batten's *UE-CGRA* Fig. 7 and *PyMTL* Fig. 14).
- **Short outward hair-ticks (`3.2 px`, `0.7 px` stroke)** plus minor log ticks on `log10` axes.
- **Subtle dashed gridlines (`#cccccc`, `0.55 px`, dashed)** strictly **behind** data (`layer-grid`), never overpowering bars or curves.

## 7. Compact Frameless Top Legend & Zero Data Occlusion
- Prefer a **single-row (or compact 2-row) frameless horizontal legend centered directly above the plot** (`loc="top", framed=False`).
- **Never** place bulky boxed legends to the right of a plot (wasting 20–30% of horizontal width) and **never** allow an inset legend to overlap plotted bars, curves, or markers.
- When 2–3 subpanels share the same series, use **one shared top legend** above all panels!

## 8. Architecture Evaluation Idioms (`gmean`, Iso-Contours, Pareto, Roofline)
- **`gmean` / `mean` summary separation**: On benchmark bar charts, separate the rightmost `gmean` bar with extra spacing, a subtle vertical dashed divider (`#8c8c8c`), and a bold `gmean` tick label.
- **Iso-power / Iso-EDP / Roofline overlays**: On Energy Efficiency vs. Performance or Arithmetic Intensity plots, overlay subtle dashed `#b3b3b3` iso-contours with crisp inline labels (`2 W`, `5 W`, `10 W`) and dotted Pareto frontier hulls so trade-off optimality reads at a glance.
- **Shaded operating regions**: Highlight target regimes (e.g., `Realistic VLSI Region`) with soft Tier-A fills (`green_a`, `opacity=0.45`).

## 9. Direct Insight Annotations Over Caption Scavenger Hunts
- Use terse direct on-plot callouts (`1.8× gmean`, `Pareto-optimal`, `Ridge = 12.8 FLOP/B`) with sleek Inkscape feathered dart arrows (`ax.annotate(..., arrow=True)`) pointing straight to key knees, peaks, or bottlenecks.
- Never paste prose paragraphs or redundant big banner titles above the figure — the LaTeX `\caption{}` owns the title and narrative!

## 10. Tight Framing & Inkscape-Editable Vector Hygiene
- Always save with `fig.save(..., auto_fit=True, pad=6)` so outer margins stay tight (`bbox_area_ratio ≥ 0.80`) with zero clipped ticks or labels.
- Output clean SVG 1.1 with semantic Inkscape layers (`layer-bg`, `layer-grid`, `layer-data`, `layer-axes`, `layer-annotations`, `layer-legend`), live `<text>` elements, zero `<foreignObject>`, and zero `<filter>` effects.
