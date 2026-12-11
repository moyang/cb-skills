# Prof. Christopher Batten's 10 Diagram Principles & Anti-Patterns (V3 — Sleek Academic Paper Edition)

Empirically distilled from **125 authentic Inkscape SVGs** (Cornell ECE 4750/5745/6745, PyMTL, BRG), **12 published academic papers** (MICRO'14 XLOOPS & PyMTL, IEEE Micro'18 Celerity & '20 PyMTL3, HPCA'21 UE-CGRA & CAPE, MICRO'22 big.VLITTLE, ASPLOS'23 HammerBlade, HPCA'23 EVE, ISCA'24 HammerBlade, MICRO'25 GSI APU & SMX), and [cbatten.gpl](../resources/cbatten.gpl).

## The 10 Core Principles

1. **White-First Color Restraint (Color as Scalpel, Not Wallpaper)**
   Authentic Prof. Batten figures look effortlessly sleek because **60%–90% of all shapes are pure `#ffffff` white (or 1–2 light neutral grays)** with crisp black borders.
   - **Pure Monochrome / Grayscale Baseline**: Software frameworks (`PyMTL3` Fig. 1b), Val/Rdy SoC diagrams (`tut09-proc-xcel`), and delta-shaded microarchitectures (`big.VLITTLE` Fig. 1: white baseline cores + `#e6e6e6`/`#d9d9d9` added vector units) use **zero chromatic fill** and look ultra-clean!
   - **Focused 1–2 Hue Accents (3 Max)**: When using `cbatten.gpl`, keep baseline blocks pure white (`style="paper"`) or light gray (`style="paper_gray"`) and ration color to **1–2 focal concepts** (e.g., `paper_blue` + `paper_yellow` for two system tiers, or neutral white + `paper_red` *exclusively* to spotlight the paper's proposed hardware delta or active path). **NEVER paint 4–5 rainbow pastel families across one figure!**
   - **Prefer Hairline Black Borders on Soft Tints**: In `T08-full-flow`, `UE-CGRA`, and `HammerBlade`, even pale blue/yellow/green blocks use **crisp thin `#000000` hairlines** (`paper_blue`, `paper_yellow`, `paper_green`, `paper_orange`) rather than thick muddy brown/teal borders. Reserve dark chromatic borders (`Red D` `#800000`) strictly for focal `paper_red` highlights or dedicated RTL datapath registers (`reg`/`sram`).

   | Role | Style Key | Fill | Stroke | Authentic Paper & Course Usage |
   | :--- | :--- | :--- | :--- | :--- |
   | **Primary Baseline** | `paper` / `neutral` | `#ffffff` | `#000000` | **Default for 60–80% of all blocks**, combinational logic, baseline cores, artifacts |
   | **Secondary / Shaded** | `paper_gray` / `paper_gray_dark` | `#f2f2f2` / `#d9d9d9` | `#000000` | Secondary tiers, added hardware vs. white baseline (`big.VLITTLE`), inactive/idle blocks |
   | **Focal Delta / Critical** | `paper_red` / `highlight` | `Red A` `#fed9d9` | `Red D` `#800000` | **Primary emphasis**: proposed hardware additions (`XLOOPS` CIB/LSQ), active token/path (`Red C` `#c51717` wires) |
   | **Tier / Control / Rail** | `paper_blue` / `control` | `Blue A` `#e8f6ff` | `#000000` / `Blue D` | Control plane, library rail, compute tiles (`UE-CGRA` PEs), second active path (`ctrl_blue` `#1b75bc`) |
   | **Tool / Transform** | `paper_yellow` / `tool` | `Yellow A` `#fffbd7` | `#000000` / `Yellow D` | Toolflow steps (`rx=4–5`, dashed=verification), SRAM blocks (`UE-CGRA`) |
   | **State / Memory** | `paper_green` / `sram` / `reg` | `Green A/B` | `#000000` / `Green D` | SRAM/L1/L2 memory arrays, pipeline registers/FIFOs in RTL datapaths |
   | **Interface / I/O** | `paper_orange` / `interface` | `Orange A` `#ffedd7` | `#000000` / `Orange D` | Bitstruct pack/unpack rails, spotlighted interface/DUT |

2. **Typographic Lightness: Regular-Weight Black `Times New Roman` or `Helvetica`**
   - **`font_mode="times"` (`Times New Roman`)**: Default for academic papers, microarchitecture, algorithms, ML mechanisms, and formal toolflows.
   - **`font_mode="helvetica"` (`Helvetica / Arial`)**: Default for modern systems/SoCs, Val/Rdy block diagrams, course handouts, and slides.
   - **Regular weight by default (`bold=False`)**: In Prof. Batten's real papers (`XLOOPS`, `big.VLITTLE`, `PyMTL3`, `UE-CGRA`), **75%–95% of all text is regular-weight pure `#000000` black** — including leaf box labels (`Front End`, `Issue`, `SLFU`, `L1 I$ 16 KB`), equations, annotations, and `(a)`/`(b)`/`(c)` captions! Reserve `bold=True` strictly for top-level structural headers (`Lane 0`, `GPP`, `Analysis Passes`). Over-bolding (`>40%` bold) makes figures look cramped and amateurish!
   - **Crisp black ink on text**: Keep `≥ 80%` of text pure `#000000` black; use colored text only on tiny direct wire-label tags matching a colored signal wire (`Red C` or `ctrl_blue`).
   - **Print-scale font ratio**: Single-col (`W ≤ 520 px`): `med_fs / W ≥ 2.1%` (`10.5–12.5 px`); double-col (`W > 520 px`): `med_fs / W ≥ 1.40%` (`10.5–12.5 px`). Never shrink below `8.0 px` (error `< 7.5 px`).
   - **Publication Math**: Use `d.math_text(...)` for italicized single-letter variables (`x`, `y`, `g`, `E`), upright operators/digits (`min`, `softmax`, `Top-2`, `Σ`), and properly positioned `_{sub}` / `^{sup}`.

3. **Hairline Stroke Hierarchy & Sharp Architectural Geometry**
   - **`1.3–1.6 px`**: Outer chip/system enclosures, focal zoomed tiles (`PE(1,2)`), or bold highlight/delta paths (`Red C` / organic callout arrows).
   - **`0.8–0.95 px` (DEFAULT)**: Internal module rectangles, ALUs, muxes, and standard data wires — razor-crisp hairline look matching `UE-CGRA` and `big.VLITTLE`!
   - **`0.65–0.80 px`**: Sub-module ticks, micro-glyph internals, dashed Val/Rdy lassos, subtle table inner rules.
   - **Sharp `rx="0"` by default**: Almost all hardware, memory, matrix, and architectural boxes have sharp `90°` corners. Reserve `rx="4–5"` rounding strictly for software tools/processes (`T08` toolflow) or DSL input blocks (`PyMTL3`) — never generic rounded UI cards everywhere!

4. **Sleek Inkscape Arrowheads, Smooth S-Curves & Organic Callout Pointers**
   - **Feathered Inkscape Dart Arrowheads (`arrow_style="dart"`, V3 default)**: Concave-notched, narrow tapered darts (`Arrow1Mend` geometry) look dramatically sleeker than chunky flat-backed triangles.
   - **Orthogonal-first routing**: Keep structural data/control buses strictly `0°`/`90°` with uniform parallel track spacing and solid junction dots (`r=1.8–2.0 px`) *only* at electrical joins.
   - **Intentional Smooth Curves Where Batten Uses Them**:
     - `d.scurve(...)`: Smooth cubic Bézier S-curves for tight parallel bundle fan-outs (as in `XLOOPS` `GPP → LLFU` and `T08` designer fan-out).
     - `d.callout_arrow(...)`: Organic `●───➤` curved callout arrows anchored with a filled dot inside a zoomed sub-block or pointing to section callouts (as in `UE-CGRA` Fig. 6!).

5. **Visual Encoding & Micro-Glyphs Over Text Walls (Isomorphism Test)**
   Shape should reveal structure even if text were blurred:
   - Embed crisp vector micro-glyphs inside blocks instead of prose paragraphs: `d.micro_alu` + `d.micro_regfile` inside compute cores (`HammerBlade` Fig. 2), `d.micro_grid` for PE arrays/weight matrices (`UE-CGRA`), `d.micro_tokens` for ML token/slot strips, plus `d.mux`/`d.vertical_mux`, `d.alu`/`d.vertical_alu`, `d.register`, `d.array_box`, `d.mini_queue`, `d.stacked_box`, `d.val_rdy`, `d.compact_list_box`, and `d.metric_table`.

6. **Academic-Paper Density WITH Calm Breathing Rhythm (No Bloated Boxes, No Over-Stuffing)**
   - **Zero hollow leaf boxes**: Leaf boxes hug their text (`d.auto_box(pad_x=6..10, pad_y=4..6)`; slim bars `h=18–26 px`).
   - **Calm structured negative space**: Compact sibling gaps (`8–22 px`, `28–42 px` where multi-wire bundles live) with clear visual separation between panels — **never** stuff extra badges, mini-legends, or thick divider frames just to pump `structInk`! Target `structInk = 6.5%–14%`, `structDz ≤ 10%`, `bbox ≥ 85%`.

7. **True-to-Print Canvas Budgets & Tight Framing**
   - Single-column / vertical toolflow: **`340–460 px`**; compact SoC: **`480–580 px`**; double-column / 3-panel paper figure: **`580–760 px`**.
   - Outer padding **`pad=8`** (`1.5%–3.5%` margins, `auto_fit=True`).

8. **Subtraction Discipline & Minimal Prose (No Default Title Block)**
   - **Subtraction Rule**: Before drawing, delete every box, border, divider line, badge, and word that is not essential to the core mechanism.
   - **No default title/subtitle banner**: Unless the user explicitly asks for a standalone poster, omit boxed top title headers, italic subtitles, decorative outer frames around `(a)`/`(b)`/`(c)`, and prose footer blurbs. Let panels sit cleanly on open white paper with regular-weight `(a) ...` / `(b) ...` captions.

9. **Razor-Sharp Alignment & Zero Drift**
   - Build layouts from `Node` handles (`.n`, `.s`, `.e`, `.w_pt`, `.edge(...)`) and `d.connect(...)` so sibling edges snap to exact shared coordinates (zero `0.5–2.0 px` near-miss alignment drift!).

10. **Inkscape-Clean Vector Hygiene**
    Standard SVG 1.1 with semantic Inkscape `<g>` layers (`bg` → `containers` → `wires` → `blocks` → `annotations`), explicit `viewBox`, opaque `#ffffff` canvas rect, `markerUnits="userSpaceOnUse"`, escaped XML entities, zero `<foreignObject>`, zero `<filter>`, zero gradients, zero external URLs.

---

## Anti-Patterns (Automatic Stage-1 & Visual Judge Flags)

| Anti-Pattern | Why It Breaks Sleek Batten Style | V3 Fix |
| :--- | :--- | :--- |
| **Pastel rainbow fills (`≥ 4` hues, `< 30%` white/gray leaves)** | Looks busy, heavy, and "slide-template-ish" | Convert baseline blocks to `style="paper"` (white) / `paper_gray`; ration 1–2 hues strictly for focal concepts |
| **Over-bolding (`> 40%` bold text) or colored text clutter** | Shouts visually and destroys refined print typography | Keep `bold=False` and `color="black"` on ~80–90% of labels (including subpanel captions & equations) |
| **Heavy colored borders & rounded UI cards (`rx=4` everywhere)** | Looks like a SaaS diagram instead of a MICRO/HPCA figure | Use sharp `rx=0` boxes with crisp `0.8–0.9 px` `#000000` hairlines (`paper_*` styles) |
| **Chunky blunt triangle arrows & awkward stairstep detours** | Feels programmatic/coarse compared to Inkscape | Use V3 default feathered `dart` arrowheads, `d.scurve()`, and `d.callout_arrow()` (`●───➤`) |
| **Hollow oversized boxes or wide empty corridors** | Wastes column space (`structInk < 6%`, `bloated > 0`) | Size leaf boxes with `d.auto_box(pad_x=7, pad_y=4)` and compact gaps to `10–22 px` |
| **Unsolicited title banners, prose boxes, or near-miss alignment** | Clutters the figure and reads as unpolished | Omit banners unless poster requested; snap sibling edges via `Node` handles (`alignDrifts == 0`) |
