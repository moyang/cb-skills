#!/usr/bin/env python3
"""
ex2_exec_breakdown.py — Single-column Batten-style normalized stacked execution-time
breakdown adhering to the cbatten.gpl Color Priority Ladder (Green -> Blue -> Yellow
-> Orange -> Red) with print-safe wide-pitch SVG <pattern> hatches, pure white Idle
for B&W luminance separation, and direct key percentage callouts.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.join(os.path.dirname(HERE), "scripts")
sys.path.insert(0, SCRIPTS_DIR)

from batten_plot import BattenPlot


def _mean(vals):
    return sum(vals) / len(vals)


def build(out_svg: str) -> str:
    kernels = ["gemm", "conv2d", "fft", "spmv", "bfs", "radix", "histo"]

    c_comp  = [64, 58, 49, 27, 21, 38, 44]
    c_mem   = [19, 21, 25, 45, 51, 32, 28]
    c_noc   = [ 7,  9, 11, 13, 14, 12, 11]
    c_sync  = [ 5,  6,  8,  8,  7, 10,  9]
    c_front = [ 3,  4,  4,  5,  5,  5,  5]
    c_idle  = [ 2,  2,  3,  2,  2,  3,  3]

    mean_comp = _mean(c_comp)
    categories = kernels + ["mean"]
    segments = [
        {"label": "Compute",   "values": c_comp  + [mean_comp],      "color": "green_b",  "hatch": ""},
        {"label": "Mem Stall", "values": c_mem   + [_mean(c_mem)],   "color": "blue_b",   "hatch": "///"},
        {"label": "NoC",       "values": c_noc   + [_mean(c_noc)],   "color": "yellow_b", "hatch": "..."},
        {"label": "Sync",      "values": c_sync  + [_mean(c_sync)],  "color": "orange_b", "hatch": "\\\\\\"},
        {"label": "Front-End", "values": c_front + [_mean(c_front)], "color": "red_b",    "hatch": "xxx"},
        {"label": "Idle",      "values": c_idle  + [_mean(c_idle)],  "color": "white",    "hatch": ""},
    ]

    fig = BattenPlot(
        width=380,
        height=230,
        font_mode="times",
        title="Normalized Execution-Time Breakdown (Batten Style)",
    )
    ax = fig.subplots(
        1, 1,
        margin_left=40, margin_right=8, margin_top=38, margin_bottom=44,
        boxed=False, grid="y",
    )

    ax.stacked_bars(
        categories,
        segments,
        normalize=True,
        normalize_scale=100.0,
        bar_width=0.62,
        gmean_index=-1,
        gmean_gap=0.45,
        gmean_divider=True,
        gmean_bold=True,
        x_rotate=-38,
    )
    ax.set_yticks([0, 20, 40, 60, 80, 100], ["0", "20", "40", "60", "80", "100"])
    ax.set_ylabel("Execution Time (%)")

    # Crisp direct quantitative callouts on the two headline numbers (mean Compute & peak bfs Mem Stall)
    mean_x = len(kernels) + 0.45
    ax.annotate(f"{mean_comp:.0f}%", xy=(mean_x, mean_comp / 2.0), arrow=False,
                fs=8.4, color="black", anchor="middle", mask=False)
    ax.annotate("51%", xy=(4.0, 21.0 + 51.0 / 2.0), arrow=False,
                fs=8.4, color="black", anchor="middle", mask=True, mask_color="blue_b")

    fig.legend(loc="top", ncol=3, gap_x=10, gap_y=4)
    return fig.save(out_svg, auto_fit=True, pad=6)


if __name__ == "__main__":
    out = os.path.join(HERE, "ex2_exec_breakdown.svg")
    build(out)
    print(f"Wrote {out}")
