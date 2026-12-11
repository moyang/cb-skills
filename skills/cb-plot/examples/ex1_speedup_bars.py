#!/usr/bin/env python3
"""
ex1_speedup_bars.py — Double-column Batten-style grouped speedup bar chart
with grayscale-spread monotonic Green architecture progression, 1.0x reference
rule strictly behind bars, gmean divider, horizontal benchmark labels, and
clipped tall-bar (~) outlier break.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.join(os.path.dirname(HERE), "scripts")
sys.path.insert(0, SCRIPTS_DIR)

from batten_plot import BattenPlot, geom_mean


def build(out_svg: str) -> str:
    bms = ["fft", "gemm", "spmv", "bfs", "conv2d", "stencil", "radix", "histo", "dijk"]

    v_scalar = [1.00] * len(bms)
    v_simd   = [1.75, 2.55, 1.12, 1.04, 2.60, 2.05, 1.32, 1.48, 1.15]
    v_pref   = [2.15, 3.10, 1.88, 1.56, 2.95, 2.48, 1.72, 1.92, 1.62]
    v_prop   = [3.25, 6.40, 2.85, 2.38, 3.92, 3.45, 2.55, 2.98, 2.42]

    categories = bms + ["gmean"]
    # Evenly spread grayscale luminance across monotonic cbatten.gpl Green ramp:
    #   white (L=100%) -> green_b (L=89%) -> green_c (L=52%) -> green_d (L=26%)
    series = [
        {"label": "Scalar",    "values": v_scalar + [geom_mean(v_scalar)], "color": "white"},
        {"label": "+SIMD",     "values": v_simd   + [geom_mean(v_simd)],   "color": "green_b"},
        {"label": "+Prefetch", "values": v_pref   + [geom_mean(v_pref)],   "color": "green_c"},
        {"label": "+Proposed", "values": v_prop   + [geom_mean(v_prop)],   "color": "green_d"},
    ]
    gmean_prop = geom_mean(v_prop)

    fig = BattenPlot(
        width=680,
        height=198,
        font_mode="times",
        title="Grouped Speedup Bar Chart (Batten Style)",
    )
    ax = fig.subplots(
        1, 1,
        margin_left=42, margin_right=10, margin_top=36, margin_bottom=26,
        boxed=False, grid="y",
    )

    ax.grouped_bars(
        categories,
        series,
        y_min=0.0,
        y_max=4.4,
        group_width=0.76,
        gmean_index=-1,
        gmean_gap=0.45,
        gmean_divider=True,
        gmean_bold=True,
        baseline=1.0,
        baseline_ls="solid",
        baseline_color="gray_dark",
        clip_cap=True,
        clip_fmt="{:.1f}×",
        x_rotate=0,
    )
    ax.set_yticks([0, 1, 2, 3, 4], ["0", "1×", "2×", "3×", "4×"])
    ax.set_ylabel("Speedup over Scalar")

    # Direct gmean callout above the rightmost proposed bar (consistent 1-decimal precision)
    gmean_x = len(bms) + 0.45 + 0.285
    ax.annotate(
        f"{gmean_prop:.1f}×",
        xy=(gmean_x, gmean_prop + 0.05),
        xytext=(gmean_x, gmean_prop + 0.36),
        arrow=False,
        bold=True,
        fs=8.8,
        color="black",
        anchor="middle",
        mask=True,
    )

    # Extra clearance (-10px upward) so top legend sits cleanly above the 6.4x clipped-bar callout
    fig.legend(loc="top", ncol=4, gap_x=16, offset_y=-10.0)
    return fig.save(out_svg, auto_fit=True, pad=6)


if __name__ == "__main__":
    out = os.path.join(HERE, "ex1_speedup_bars.svg")
    build(out)
    print(f"Wrote {out}")
