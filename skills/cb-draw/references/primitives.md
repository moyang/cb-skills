# `batten_svg.py` V3 Primitives & Sleek Paper Layout Recipes

Import `batten_svg.py` from this skill's `scripts/` directory (`sys.path.insert(0, "<skill>/scripts")`).

## Canvas Width Budgets, Font Modes & V3 Sleek Defaults

**Golden Rule**: Draw at **true print scale** (`med_fs / W ≥ 2.1%` for 1-col, `≥ 1.40%` for 2-col), **white-first** (`≥ 50%` pure white/neutral-gray blocks, `1–2` focal hues), **regular-weight black text** (`≤ 30%` bold), **hairline strokes** (`sw=0.80–0.90 px` default), and **Inkscape feathered dart arrowheads** (`arrow_style="dart"` default).

| Target Form Factor | Working Width (px) | Box / Header / Wire Font (px) | Default `font_mode` |
| :--- | :---: | :---: | :--- |
| **Academic Paper — Single Column** (`~3.4 in`: XLOOPS, PyMTL3, HammerBlade) | **`340–460`** | `10.5–12` / `11.5–13` / `9–10` | `"times"` |
| **Academic Paper — Double Column** (`~7.0 in`: big.VLITTLE, UE-CGRA, 3-panel concept) | **`580–760`** | `10.5–12` / `11.5–13` / `9–10.5` | `"times"` or `"helvetica"` |
| **Compact SoC / Val-Rdy Block Diagram** (`tut09-proc-xcel`) | **`480–580`** | `11.5–13` / `12.5–13.5` / `10–11` | `"helvetica"` |
| **Vertical Toolflow / Pipeline Stack** (`T08-full-flow`) | **`360–450`** | `11–12.5` / `12–13.5` / `9.5–10.5` | `"times"` or `"helvetica"` |

```python
from batten_svg import BattenDiagram, PALETTE, est_text_width

# V3 default: font_mode="times", arrow_style="dart" (sleek Inkscape Arrow1Mend), hairline sw=0.85
d = BattenDiagram(width=680, height=260, font_mode="times", title="...", desc="...")
```

## White-First V3 Paper Styles & Color Priority Ladder

Use `paper` / `paper_gray` for **baseline structure** (Priority 0) and climb the **Batten Color Priority Ladder** strictly from calm to alert using `accent_tier(rank)` (all `paper_*` styles use crisp `#000000` hairlines!):
- **Priority 0 (Baseline)**: `"paper"` (white + black), `"paper_gray"` (`#f2f2f2` + black), `"paper_gray_dark"` (`#d9d9d9` + black)
- **Priority 1 — Green**: `accent_tier(1)` → `"paper_green"` (`Green A` + black, wire `green_c`, label `green_d`)
- **Priority 2 — Blue**: `accent_tier(2)` → `"paper_blue"` (`Blue A` + black, wire `ctrl_blue`, label `ctrl_blue`)
- **Priority 3 — Yellow**: `accent_tier(3)` → `"paper_yellow"` (`Yellow A` + black, wire `yellow_d`, label `yellow_d`)
- **Priority 4 — Orange**: `accent_tier(4)` → `"paper_orange"` (`Orange A` + black, wire `orange_c`, label `orange_d`)
- **Priority 5 — Red (Escalation ONLY)**: `accent_tier(5)` → `"paper_red"` (`Red A` + black, wire `red_c`, label `red_d`) — reserve strictly for hazards, bottlenecks, rollbacks, or proposed paper deltas!
- Legacy RTL datapath styles (`"reg"`, `"sram"`, `"control"`, `"tool"`, `"interface"`, `"highlight"`) remain fully supported.

## Node Anchor & Handle API (Zero Alignment Drift!)

Every block primitive returns a `Node` with exact anchors:
- Cardinal points: `n.n`, `n.s`, `n.e`, `n.w_pt`, `n.nw`, `n.ne`, `n.sw`, `n.se`, `n.cx`, `n.cy`, `n.right_x`, `n.bottom_y`
- Offset edges: `n.left(dy=0)`, `n.right(dy=0)`, `n.top(dx=0)`, `n.bottom(dx=0)`, `n.edge("top"|"bottom"|"left"|"right", frac=0.5)`
- Evenly distributed multi-ports: `n.port_left(i, total)`, `n.port_right(i, total)`, `n.port_top(i, total)`, `n.port_bottom(i, total)`
- Named primitive ports: `n.port("in0")`, `n.port("out")`, `n.port("sel_bot")`, `n.port("in_left")`, `n.port("in_right")`

## V3 Sleek Routing, Callouts, Math & Micro-Glyph Primitives

| Primitive | Call Signature | Authentic Role |
| :--- | :--- | :--- |
| **Handle Connector** | `d.connect(a.e, b.w_pt, route="auto"\|"hv"\|"vh"\|"hvh"\|"vhv"\|"scurve"\|"direct", mid=None, ...)` | Connects `Node` ports cleanly without manual jog arithmetic or 1–2 px alignment drift. |
| **Inkscape S-Curve** | `d.scurve(p1, p2, orient="h"\|"v", tension=0.5, sw=0.9, arrow_size="sm")` | Smooth cubic Bézier S-bend for tight bundle fan-outs (`XLOOPS` `GPP → LLFU`, `T08` designer fan-out). |
| **Organic Zoom Callout** | `d.callout_arrow(src, dst, c1=..., c2=..., dot_r=2.4, sw=1.35)` | Authentic **UE-CGRA Fig. 6** curved pointer (`●───➤`) from a highlighted block to its exploded detail panel. |
| **Publication Math** | `d.math_text(x, y, "y = Σ_{i=1..K} g_{i}(x)·E_{i}(x)", fs=10.5, italic_vars=True)` | Native SVG 1.1 math: italicized single-letter variables, upright operators (`min`, `softmax`, `Top`, `FFN`) & digits, clean `_{sub}`/`^{sup}`. |
| **Micro-ALU / Micro-RF** | `d.micro_alu(x, y, w=16, h=12)` / `d.micro_regfile(x, y, w=14, h=12, rows=4)` | Miniature compute & hatched regfile glyphs tucked inside cores (`HammerBlade` Fig. 2 style). |
| **Micro-Grid / Tokens** | `d.micro_grid(x, y, w, h, rows=4, cols=4, highlight_cells=...)` / `d.micro_tokens(x, y, n=4, highlights=...)` | Crisp embedded PE meshes (`UE-CGRA`), weight matrices, and ML token/vector strips. |
| **Hairline Metric Table** | `d.metric_table(x, y, headers, rows, col_widths, highlight_cells=...)` | Clean booktabs-style comparison table (bold header row only, crisp black top/mid/bottom rules, subtle light inner dividers). |

## Core Hardware, Framework & Toolflow Primitives

| Primitive | Call Signature | Authentic Role |
| :--- | :--- | :--- |
| **Auto-Hugging Box** | `d.auto_box(x, y, "Synthesis", pad_x=8, pad_y=5, style="paper")` | **Preferred leaf block!** Tightly hugs text with hairline `sw=0.85` so boxes never bloat. |
| **Fixed Box / Slim Bar** | `d.box(x, y, w, h, "Front End", style="paper", sw=0.85, fs=11.0, bold=False)` | Slim pipeline/crossbar bars (`h=18–26 px`) or aligned grid modules; supports `rotate_label=-90`, `dashed=True`. |
| **Tool / Process Step** | `d.tool_box(x, y, w, h, "Place & Route", verify=False, style="paper_yellow", rx=5)` | Soft `Yellow A` rounded tool box (crisp black hairline; dashed if `verify=True`). |
| **Entry-Ticked Array / RF** | `d.array_box(x, y, w, h, "Lane RF\n24 × 32b\n2r2w", ticks=4)` | XLOOPS-style RF / Inst Buf / LSQ block with inner side ticks. |
| **Compact Segmented Queue** | `d.mini_queue(x, y, w, h, cells=3, orient="v", open_top=True, label="IDQ", label_rotate=0)` | Ultra-compact `IDQ`, `UopQ`, `DataQ`, `SAQ` queues (`open_top`, `open_left`, `label_rotate=-90`). |
| **Dense Inline List Card** | `d.compact_list_box(x, y, w, "Analysis Passes", [("Linting", "linting report"), ...])` | PyMTL3 Fig. 1(b) style card with bold header + crisp inline `left → right` rows (`~~strike~~` supported). |
| **Register / SRAM / Stack** | `d.register(...)`, `d.sram(..., stack=2)`, `d.stacked_box(..., copies=2)` | Clock-triangled registers, memory arrays, and 3D offset replicated modules. |
| **Mux & ALU (H or V)** | `d.mux(...)` / `d.vertical_mux(...)`, `d.alu(...)` / `d.vertical_alu(...)` | Trapezoid muxes and notched ALUs for both horizontal and vertical pipelines. |
| **Bitstruct & Val/Rdy** | `d.bitstruct_bar(...)`, `d.val_rdy(p1, p2, pitch=4.5, label=..., lasso=True)` | Vertical message pack/unpack rails and 3-arrow Val/Rdy bundles + dashed oval lassos. |
| **Zoom & Sub-Caption** | `d.zoom_callout(...)`, `d.subpanel_caption(cx, y, "(a) System", bold=False)` | Straight zoom lines and regular-weight centered `(a)`/`(b)` serif subfigure captions. |
| **Wires, Control, Dots** | `d.wire(pts, sw=0.9, arrow_size="sm", bit_width="32b")`, `d.ctrl_wire(...)`, `d.dot(x, y)` | Rectilinear wires with V3 sleek feathered darts (`"xxs"`, `"xs"`, `"sm"`, `"md"`, `"lg"`). |
| **Borderless Glossary** | `d.glossary(x, y, [("BV", "Behavioral View"), ...], border=False)` | Compact abbreviation key tucked cleanly into a corner pocket. |

## V3 Rendering & Inspection Tools

```bash
# Full Stage-1 audit + 2x high-DPI PNG + 1x print-scale thumbnail
python <skill_dir>/scripts/audit_svg.py fig.svg --png fig.png --thumb fig_thumb.png

# 6x zoomed crop of a dense junction for micro-inspection (x0,y0,x1,y1 in SVG coords)
node <skill_dir>/scripts/render_svg.mjs fig.svg fig_zoom.png --crop 180,40,420,220 --scale 6

# Optional vector PDF export for LaTeX (uses Inkscape CLI if installed)
node <skill_dir>/scripts/render_svg.mjs fig.svg fig.png --pdf fig.pdf
```
