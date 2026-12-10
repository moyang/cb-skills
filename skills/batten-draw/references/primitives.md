# `batten_svg.py` Primitives & Paper-Density Layout Recipes (V2)

Import `batten_svg.py` from this skill's `scripts/` directory (`sys.path.insert(0, "<skill>/scripts")`).

## Canvas Width Budgets, Font Modes & Print-Scale Sizing

**Golden Rule**: Draw at **true print scale** so `10.5–13 px` labels command the figure cleanly (`med_fs / W ≥ 2.1%` for single-col/portrait, `≥ 1.40%` for double-col). NEVER inflate a diagram to `900+ px` wide with tiny `8–9 px` text!

| Target Form Factor | Working Width (px) | Box / Header / Wire Font (px) | Default `font_mode` |
| :--- | :---: | :---: | :--- |
| **Academic Paper — Single Column** (`~3.4 in`: XLOOPS, PyMTL3 Fig. 1b, SimJIT, HammerBlade) | **`340–460`** | `11–12.5` / `12–13.5` / `9.5–10.5` | `"times"` (Times New Roman) |
| **Academic Paper — Double Column** (`~7.0 in`: big.VLITTLE, UE-CGRA, Cache Datapath) | **`580–760`** | `11–13` / `12–14` / `9.5–11` | `"times"` or `"helvetica"` |
| **Compact SoC / Val-Rdy Block Diagram** (`tut09-proc-xcel`) | **`480–580`** | `12–13.5` / `13–14` / `10.5–11.5` | `"helvetica"` (Helvetica/Arial) |
| **Vertical Toolflow / Pipeline Stack** (`T08-full-flow`) | **`360–450`** | `11.5–13` / `12.5–14` / `10–11` | `"times"` or `"helvetica"` |
| **16:9 Slide Figure** | **`640–780`** | `12–13.5` / `13–15` / `10–11.5` | `"helvetica"` |

```python
from batten_svg import BattenDiagram, PALETTE, est_text_width

# Default font_mode="times" (Times New Roman) for papers; font_mode="helvetica" for modern systems/SoCs/slides
d = BattenDiagram(width=420, height=480, font_mode="times", title="...", desc="...")
# ... draw tightly packed primitives ...
d.save("diagram.svg", auto_fit=True, pad=8)  # Crisp ~2% outer margins!
```

## Anchor Node API (Returned by Every Block Primitive)
- `n.left(dy=0)`, `n.right(dy=0)`, `n.top(dx=0)`, `n.bottom(dx=0)`, `n.cx`, `n.cy`, `n.right_x`, `n.bottom_y`
- Multi-port edges: `n.port_left(i, total)`, `n.port_right(i, total)`, `n.port_top(i, total)`, `n.port_bottom(i, total)`
- Named primitive ports: `n.port("in0")`, `n.port("out")`, `n.port("sel_bot")`, `n.port("in_left")`, `n.port("in_right")`, `n.port("addr_right")`

## Core & Paper-Grade Primitives

| Primitive | Call Signature | Authentic Role & Packing Benefit |
| :--- | :--- | :--- |
| **Auto-Hugging Box** | `d.auto_box(x, y, "Synthesis", pad_x=10, pad_y=5, rx=5, style="tool")` | **Preferred leaf block!** Auto-computes exact tight width & height around text so boxes NEVER bloat into hollow rectangles. |
| **Fixed Box / Slim Bar** | `d.box(x, y, w, h, "Front End", style="neutral", sw=1.0, fs=11.5)` | Slim pipeline/crossbar bars (`h=18–26 px`) or fixed-grid blocks; supports `rotate_label=-90`, `dashed=True`, `style="gray_tint"`. |
| **Tool / Process Step** | `d.tool_box(x, y, w, h, "Place & Route", verify=False, style="tool", rx=5)` | Soft `Yellow A` + `Yellow D` rounded box; `verify=True` sets dashed border for simulation/analysis steps. |
| **Entry-Ticked Array / RF** | `d.array_box(x, y, w, h, "Lane RF\n24 × 32b\n2r2w", ticks=4)` | Authentic XLOOPS-style RF / Inst Buf / LSQ block with crisp inner side entry tick marks. |
| **Compact Segmented Queue** | `d.mini_queue(x, y, w, h, cells=3, orient="v", open_top=True, label="IDQ", label_rotate=0)` | Ultra-compact `IDQ`, `UopQ`, `DataQ`, `SAQ` queues tucked right inside parent containers (`open_top`, `open_left`, `orient="h"\|"v"`, `label_rotate=-90` with clean fill mask). |
| **Dense Inline List Card** | `d.compact_list_box(x, y, w, "Analysis Passes", [("Linting", "linting report"), ...])` | PyMTL3 Fig. 1(b) style framework card with bold header + crisp `left → right` rows (supports `~~strikethrough~~` on right text!). |
| **Register (H or V)** | `d.register(x, y, w=14, h=42, clk_pos="bottom")` | Crisp clock triangle (`clk_pos="bottom"`, `"bottom-right"`, `"left"`, `"right"`). Horizontal pipeline regs use `w=22, h=10, clk_pos="right"`! |
| **SRAM / Cache Array** | `d.sram(x, y, w, h, '"Tag" Array\n(16x28b)', clk=True, stack=1)` | `Green A` + `Green D` memory array (`stack=2` draws 3D offset banks). |
| **3D Stacked Module** | `d.stacked_box(x, y, w, h, "Tag\nArray", copies=2, offset=3.5)` | Compact 3D offset silhouette (used in big.VLITTLE caches, multi-way arrays, multi-head blocks). |
| **Horizontal / Vertical Mux** | `d.mux(x, y, w=14, h=42, inputs=2)` / `d.vertical_mux(x, y, w=24, h=10, facing="down")` | Trapezoid multiplexers for left-to-right datapaths OR top-down microarchitectures (`XLOOPS`, `big.VLITTLE`). |
| **Horizontal / Vertical ALU** | `d.alu(x, y, w=34, h=68, label="alu")` / `d.vertical_alu(x, y, w=54, h=30, label="SLFU")` | Notched ALU/FU trapezoids (`facing="right"\|"left"` or `"down"\|"up"`). |
| **Bitstruct Bar** | `d.bitstruct_bar(x, y, w=22, h=140, fields=[("opaque",0.15),...], side_label="cachereq_msg")` | Compact `Orange A` + `Orange D` message pack/unpack rail. |
| **Compact Val/Rdy Bundle** | `d.val_rdy(p1, p2, pitch=4.5, label="imem.req.msg/val/rdy", lasso=True, label_xy=(x,y))` | Tight 3-arrow Val/Rdy bundle (2 fwd, 1 bwd) + dashed oval lasso & orthogonal leader. |
| **Zoom Callout & Sub-Caption** | `d.zoom_callout(s1, s2, d1, d2)` / `d.subpanel_caption(cx, y, "(a) System")` | Multi-zoom projection lines (`UE-CGRA`, `HammerBlade`) and centered `(a)`/`(b)` serif subfigure captions. |
| **Container / Band / Divider** | `d.container(...)`, `d.stage_band(..., band="gray")`, `d.stage_divider(...)` | Solid or dashed scope containers, light borderless tint bands (e.g., `VMU` in big.VLITTLE), dashed pipeline dividers. |
| **Wires, Control Wires, Dots** | `d.wire(pts, sw=1.0, arrow_size="xs", bit_width="32b")`, `d.ctrl_wire(pts, label="...")`, `d.dot(x, y, r=2.0)` | Crisp rectilinear data wires (black), control wires (`ctrl_blue`), and junction dots. Arrowhead sizes: `"xxs"` (3.8px ultra-tight paper ports), `"xs"` (4.8px), `"sm"` (5.8px), `"md"` (7.0px), `"lg"` (9.2px). |
| **Borderless Corner Glossary** | `d.glossary(x, y, [("BV", "Behavioral View"), ...], border=False)` | Compact abbreviation key tucked cleanly into an authentic top-left/corner pocket (borderless like `T08-full-flow`!). |

## High-Density Academic Paper Compaction Recipes

1. **Tight Hugging Leaf Boxes (`auto_box` First)**:
   Always let text dictate box size (`pad_x=6–10 px`, `pad_y=4–6 px`). A box holding `"Processor"` with 4 Val/Rdy bundles beneath it only needs to be wide enough to hold those 4 tight bundles (`~105–120 px`, NOT `220 px`!) and `~75–90 px` tall (NOT `125 px`!).
2. **Slim Spanning Interconnect / Stage Bars (`h = 18–26 px`)**:
   Bars like `VXU`, `VSU`, `VLU`, `Funnel/Router`, `Lane Management Unit`, `D$ Request/Response Crossbar`, `L1 I$ 16 KB` should be slim `18–26 px` ribbons—never chunky `45–60 px` blocks!
3. **Rotated Vertical Labels Inside Narrow Rails (`w = 16–24 px`)**:
   Save massive horizontal space by rotating `-90°` labels inside slim tall containers (`Big Core`, `Standard-Cell Library`, `UopQ`, `DataQ`, `SAQ`, `L1I`, `Cntrl`, `Dpath`, bitstruct fields).
4. **Inline Micro-Details Inside Framework & Hardware Blocks**:
   Instead of hollow high-level boxes, embed concrete specs (`24 × 32b / 2r2w`, `128×`, `16 KB`), inline arrow rows (`compact_list_box`), or compact API bullet lists directly beneath/inside the module!
5. **Restrained Delta Highlighting**:
   Keep baseline hardware white or soft `Blue A`/`Green A`; reserve `Red A + Red D` + `Red C` arrows (or shaded gray `gray_tint` in monochrome papers) strictly to spotlight proposed architectural deltas!
6. **Direct SVG Escape Hatch**:
   For custom curves (ring wrap-arounds, rounded-pill shapes, custom icons), call `d.add_raw('<path .../>', layer=..., bbox=(x0,y0,x1,y1))`.
