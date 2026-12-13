#!/usr/bin/env python3
"""
ex3_pareto_roofline.py — Double-column 2-panel Batten-style evaluation figure:
  (a) Throughput (TOPS) vs. Energy Efficiency (TOPS/W) with physically exact
      iso-power contours (1 W, 2 W, 4 W) & Pareto frontier
  (b) Core-Count Scaling Sweep with clean vertical-bounded Realistic VLSI band,
      distinct grayscale-safe markers, and direct 1.49x double-headed delta span
Sharing one compact frameless top horizontal legend.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.join(os.path.dirname(HERE), "scripts")
sys.path.insert(0, SCRIPTS_DIR)

from batten_plot import BattenPlot


def build(out_svg: str) -> str:
    fig = BattenPlot(
        width=680,
        height=235,
        font_mode="times",
        title="Multi-Panel Performance-Efficiency Pareto & Scaling Sweep",
    )
    ax1, ax2 = fig.subplots(
        1, 2,
        margin_left=44, margin_right=10, margin_top=28, margin_bottom=50,
        wspace=48, width_ratios=[1.0, 1.05],
    )

    # --- Panel (a): Physical Throughput (TOPS) vs. Energy Efficiency (TOPS/W) ---
    # Dimensionally exact: Power (W) = Throughput (TOPS) / Energy Eff. (TOPS/W)
    ax1.boxed = False
    ax1.grid = "xy"
    ax1.iso_lines([1.0, 2.0, 4.0], mode="power", label_fmt="{:.0f} W",
                  color="gray_mid", text_color="gray_dark")

    # Strict Batten Color Priority: Proposed (Green) -> CGRA-Base (Blue) -> Vector (Yellow) -> Scalar (Gray)
    ax1.scatter(
        [1.9, 2.7, 3.6, 4.4, 2.4, 3.2],
        [2.35, 2.68, 2.45, 1.95, 1.85, 2.05],
        label="Proposed",
        color="green_c",
        marker="circle",
        size=3.2,
        pareto="max_max",
        pareto_color="green_d",
        pareto_ls="dotted",
        pareto_lw=1.15,
    )
    ax1.scatter(
        [1.3, 2.0, 2.8, 3.3],
        [1.42, 1.65, 1.52, 1.25],
        label="CGRA-Base",
        color="ctrl_blue",
        marker="square",
        size=3.0,
    )
    ax1.scatter(
        [1.1, 1.6, 2.2],
        [1.05, 1.18, 1.02],
        label="Vector",
        color="yellow_c",
        marker="triangle",
        size=3.2,
    )
    ax1.scatter(
        [0.7, 1.0],
        [0.82, 0.96],
        label="Scalar",
        color="gray_dark",
        marker="diamond",
        size=3.0,
    )

    ax1.annotate(
        "Pareto knee",
        xy=(2.7, 2.68),
        xytext=(1.78, 2.76),
        arrow=True,
        color="black",
        arrow_color="green_d",
        fs=8.5,
        anchor="end",
    )
    ax1.set_xlim(0.4, 4.8).set_ylim(0.4, 3.1)
    ax1.set_xticks([1, 2, 3, 4], ["1", "2", "3", "4"])
    ax1.set_yticks([0.5, 1.0, 1.5, 2.0, 2.5, 3.0], ["0.5", "1.0", "1.5", "2.0", "2.5", "3.0"])
    ax1.set_xlabel("Throughput (TOPS)")
    ax1.set_ylabel("Energy Eff. (TOPS/W)")
    ax1.set_title("(a) Perf. vs. Energy Efficiency", pos="bottom", pad=6)

    # --- Panel (b): Core Count Scaling with Open Vertical-Bounded Realistic VLSI Band ---
    ax2.boxed = False
    ax2.grid = "y"
    ax2.set_xscale("log")
    ax2.shade_x(16, 64, label="Realistic VLSI", fill="green_a", opacity=0.52,
                border="green_c", label_y_frac=0.92, fs=8.4, text_color="black")

    pes = [4, 8, 16, 32, 64, 128]
    # Well-separated 4-PE markers (marker_size=2.7) so all 4 shapes remain legible at 1x print scale
    ax2.line(pes, [1.45, 2.35, 3.65, 5.55, 7.15, 7.80], label="Proposed",  color="green_c",
             marker="circle",   marker_size=2.7, ls="solid")
    ax2.line(pes, [1.08, 1.72, 2.75, 3.95, 4.80, 5.10], label="CGRA-Base", color="ctrl_blue",
             marker="square",   marker_size=2.6, ls="dashed")
    ax2.line(pes, [0.74, 1.25, 2.05, 2.90, 3.45, 3.60], label="Vector",    color="yellow_d",
             marker="triangle", marker_size=2.7, marker_fill="yellow_c", ls="dashdot")
    ax2.line(pes, [0.38, 0.72, 1.12, 1.48, 1.65, 1.72], label="Scalar",    color="gray_dark",
             marker="diamond",  marker_size=2.7, ls="dotted")

    # Unambiguous double-headed vertical delta arrow directly spanning CGRA-Base (4.80) -> Proposed (7.15) at 64 PE
    ax2.span_arrow(
        (64, 4.80), (64, 7.15),
        label="1.49×",
        color="black",
        lw=0.85,
        fs=8.6,
        bold=True,
        label_dx=4.5,
        anchor="start",
    )

    ax2.set_xlim(3.5, 150).set_ylim(0.0, 8.8)
    ax2.set_xticks(pes, ["4", "8", "16", "32", "64", "128"])
    ax2.set_yticks([0, 2, 4, 6, 8])
    ax2.set_xlabel("Processing Elements (PEs)")
    ax2.set_ylabel("Throughput (TOPS)")
    ax2.set_title("(b) Array Scaling Sweep", pos="bottom", pad=6)

    # Shared compact frameless top legend across both panels
    fig.legend(loc="top", ncol=4, gap_x=16)
    return fig.save(out_svg, auto_fit=True, pad=6)


if __name__ == "__main__":
    out = os.path.join(HERE, "ex3_pareto_roofline.svg")
    build(out)
    print(f"Wrote {out}")
