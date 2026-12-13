# `batten_plot.py` Primitives & Plot Recipes (`cb-plot`)

`scripts/batten_plot.py` is a zero-dependency pure Python 3.10+ SVG 1.1 plotting engine built specifically for Prof. Batten's academic publication aesthetic.

---

## 1. Quick Setup & Imports

```python
import os, sys
sys.path.insert(0, os.path.join("<skill_dir>", "scripts"))
from batten_plot import BattenPlot, PALETTE, PLOT_PALETTES, geom_mean
```

### Column-Width Constructors
```python
# Single-column paper plot (~3.4 in): 340-400 px wide
fig = BattenPlot(width=380, height=215, font_mode="times")

# Double-column paper plot (~7.0 in): 640-720 px wide
fig = BattenPlot(width=680, height=210, font_mode="times")

# Modern slide / handout plot: Helvetica/Arial
fig = BattenPlot(width=640, height=220, font_mode="helvetica")
```

### Subplots Grid
```python
# Single panel
ax = fig.subplots(1, 1, margin_left=40, margin_right=8, margin_top=24, margin_bottom=44)

# Two side-by-side panels with shared top legend space (open L-axes, no top/right boundary lines)
ax1, ax2 = fig.subplots(
    1, 2,
    margin_left=42, margin_right=10, margin_top=26, margin_bottom=42,
    wspace=48, width_ratios=[1.05, 1.0],
    boxed=False, grid="xy",
)
```

---

## 2. Built-In `cbatten.gpl` Plot Palettes

| Palette Name | Sequence (Exact `cbatten.gpl` Tokens) | Best For |
| :--- | :--- | :--- |
| `"priority"` *(default)* | `green_b`, `blue_b`, `yellow_b`, `orange_b`, `red_b`, `gray_mid` | Multi-hue comparative bars |
| `"priority_base"` | `gray_light`, `green_b`, `blue_b`, `yellow_b`, `orange_b`, `red_b` | Baseline + architectural variants |
| `"green_ramp"` | `white`, `green_a`, `green_b`, `green_c`, `green_d` | Incremental feature progression (*XLOOPS* style) |
| `"blue_ramp"` | `white`, `blue_a`, `blue_b`, `blue_c`, `blue_d` | Ordered blue progression |
| `"gray_green"` | `gray_light`, `green_a`, `green_b`, `green_c`, `blue_b`, `ctrl_blue` | Baseline + progressive + accent |
| `"breakdown"` | `green_b`, `blue_b`, `yellow_b`, `orange_b`, `red_b`, `gray_light`, `white` | Stacked time/energy/area breakdowns |
| `"lines"` | `green_c`, `ctrl_blue`, `yellow_d`, `orange_c`, `red_c`, `gray_dark` | Crisp dark-ink line & scatter series |

---

## 3. Core Archetype Recipes

### Recipe A — Grouped Speedup Bar Chart + `gmean` Divider + Clipped Outlier Break
```python
fig = BattenPlot(width=680, height=210, font_mode="times")
ax = fig.subplots(1, 1, margin_left=40, margin_right=8, margin_top=24, margin_bottom=46, grid="y")

bms = ["fft", "gemm", "spmv", "bfs", "conv2d", "stencil", "sort", "hist", "gmean"]
series = [
    {"label": "Scalar",       "values": [1.0]*9,                                        "color": "gray_light"},
    {"label": "+SIMD",        "values": [1.8, 2.4, 1.1, 1.0, 2.6, 2.1, 1.3, 1.5, 1.65], "color": "green_a"},
    {"label": "+Prefetch",    "values": [2.2, 2.7, 1.9, 1.6, 2.9, 2.5, 1.7, 1.9, 2.13], "color": "green_b"},
    {"label": "+Proposed",    "values": [3.4, 5.8, 2.9, 2.4, 4.1, 3.6, 2.5, 3.1, 3.35], "color": "green_c"},
]
ax.grouped_bars(
    bms, series,
    y_min=0.0, y_max=4.5,       # 5.8x gemm bar auto-clips with ~ wave break + "5.8" label!
    gmean_index=-1,             # adds dashed vertical separator + bold 'gmean' tick
    baseline=1.0,               # crisp 1.0x reference line
    clip_cap=True, clip_fmt="{:.1f}×",
    x_rotate=-35,
)
ax.set_ylabel("Speedup over Scalar (×)")
fig.legend(loc="top", ncol=4)
fig.save("speedup.svg", auto_fit=True, pad=6)
```

### Recipe B — Normalized Stacked Execution-Time Breakdown (Grayscale-Safe Hatches)
```python
fig = BattenPlot(width=380, height=225, font_mode="times")
ax = fig.subplots(1, 1, margin_left=40, margin_right=8, margin_top=36, margin_bottom=42, grid="y")

kernels = ["gemm", "spmv", "bfs", "fft", "conv", "sort", "gmean"]
segments = [
    {"label": "Compute",   "values": [62, 28, 19, 51, 58, 41, 43], "color": "green_b",  "hatch": ""},
    {"label": "Mem Stall", "values": [22, 46, 54, 24, 21, 32, 33], "color": "blue_b",   "hatch": "///"},
    {"label": "NoC",       "values": [ 8, 14, 15, 12, 11, 13, 12], "color": "yellow_b", "hatch": "..."},
    {"label": "Sync",      "values": [ 5,  8,  9,  8,  6,  9,  8], "color": "orange_b", "hatch": "\\\\\\"},
    {"label": "Idle",      "values": [ 3,  4,  3,  5,  4,  5,  4], "color": "red_b",    "hatch": "xxx"},
]
ax.stacked_bars(
    kernels, segments,
    normalize=True, normalize_scale=100.0,
    gmean_index=-1, x_rotate=-35,
    segment_labels=False,
)
ax.set_ylabel("Execution Time (%)")
fig.legend(loc="top", ncol=3, gap_x=10)
fig.save("breakdown.svg", auto_fit=True, pad=6)
```

### Recipe C — Multi-Panel Trade-Off (Iso-Power + Pareto) & Scaling Sweep + Shaded Region
```python
fig = BattenPlot(width=680, height=225, font_mode="times")
ax1, ax2 = fig.subplots(
    1, 2,
    margin_left=42, margin_right=10, margin_top=26, margin_bottom=46,
    wspace=48, boxed=False, grid="xy",
)

# Panel (a): Performance vs Energy Efficiency with Iso-Power lines & Pareto hull
ax1.iso_lines([1.0, 2.0, 4.0], mode="power", label_fmt="{:.0f}W")
ax1.scatter([0.8, 1.2, 1.8], [0.9, 1.1, 1.3], label="Baseline", color="gray_dark", marker="square")
ax1.scatter([1.6, 2.5, 3.4], [1.9, 2.4, 2.1], label="Proposed", color="green_c", marker="circle", pareto="max_max")
ax1.annotate("Pareto knee", xy=(2.5, 2.4), xytext=(1.5, 2.75), arrow=True)
ax1.set_xlim(0.5, 4.0).set_ylim(0.5, 3.0)
ax1.set_xlabel("Normalized Performance").set_ylabel("Energy Eff. (Norm.)")
ax1.set_title("(a) Perf. vs. Energy Efficiency", pos="bottom")

# Panel (b): Scaling curve with shaded target operating region
ax2.shade_x(16, 64, label="Target VLSI", fill="green_a", opacity=0.45)
ax2.line([4, 8, 16, 32, 64, 128], [1.45, 2.35, 3.65, 5.55, 7.15, 7.80], label="Proposed", color="green_c", marker="circle")
ax2.line([4, 8, 16, 32, 64, 128], [1.08, 1.72, 2.75, 3.95, 4.80, 5.10], label="Baseline", color="ctrl_blue", marker="square", ls="dashed")
ax2.span_arrow((64, 4.80), (64, 7.15), label="1.49×", bold=True, label_dx=4.5)  # crisp vertical double-headed delta!
ax2.set_xscale("log").set_xlim(4, 128).set_ylim(0, 7.5)
ax2.set_xlabel("Processing Elements").set_ylabel("Throughput (TOPS)")
ax2.set_title("(b) Core Count Scaling", pos="bottom")

fig.legend(loc="top", ncol=3)
fig.save("tradeoff.svg", auto_fit=True, pad=6)
```

### Recipe D — Roofline Model & Annotated Heatmap
```python
# Roofline on log-log axes
ax.set_xscale("log").set_yscale("log").set_xlim(0.25, 256).set_ylim(10, 4096)
ax.roofline(peak_compute=2048, peak_bw=128, label_compute="2.0 TFLOP/s", label_bw="128 GB/s")
ax.scatter([1.5, 8.0, 32.0], [165, 890, 1780], color="green_c", marker="diamond", point_labels=["SpMV", "Conv", "GEMM"])

# Annotated design-space heatmap
ax.heatmap(
    [[1.0, 1.4, 1.9, 2.3], [1.2, 1.8, 2.5, 3.1], [1.3, 2.0, 2.8, 3.4]],
    x_labels=["16B", "32B", "64B", "128B"],
    y_labels=["2-way", "4-way", "8-way"],
    cmap="green", fmt_spec="{:.1f}×",
)
```

---

## 4. Optional Matplotlib Drop-In Style (`resources/cbatten.mplstyle`)

If a user explicitly requests a Matplotlib script (e.g., to integrate into an existing Jupyter notebook), load the bundled stylesheet so typography, L-axes, ticks, and Batten's `Green → Blue → Yellow → Orange → Red` color cycle match `cb-plot`:

```python
import matplotlib.pyplot as plt
plt.style.use("<skill_dir>/resources/cbatten.mplstyle")
```
