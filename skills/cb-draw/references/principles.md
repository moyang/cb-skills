# Prof. Christopher Batten's 10 Diagram Principles & Anti-Patterns (V4 — Authentic Empirical Color & Paper Edition)

Empirically distilled from **93 clean technical Inkscape SVGs** (Cornell ECE 4750/5745/6745, PyMTL, BRG), **110+ pages of ECE 4750/6745 lecture PDFs**, **12 published academic papers** (MICRO'14 XLOOPS & PyMTL, IEEE Micro'18 Celerity & '20 PyMTL3, HPCA'21 UE-CGRA & CAPE, MICRO'22 big.VLITTLE, ASPLOS'23 HammerBlade, HPCA'23 EVE, ISCA'24 HammerBlade, MICRO'25 GSI APU & SMX), and [cbatten.gpl](../resources/cbatten.gpl).

## The 10 Core Principles

1. **Authentic Prof. Batten Color Architecture (White Containers + `Tier A + Tier D` Normal Blocks + Muted Step-2 Nesting)**
   Empirical audit of Prof. Batten's real SVG and lecture corpus shows that **four of the five `cbatten.gpl` Tier-B fills (`Blue B #9be3f5`, `Yellow B #fce94f`, `Orange B #f5cd9e`, `Red B #f6a79d`) appear in `0 / 93` (0%) authentic technical SVGs**—they belong to bar charts/plots (`cb-plot`), not diagram blocks! Follow his true diagram coloring habits:
   - **Canvas & Structural Containers = Pure `#ffffff` White**: Keep the canvas and all outer module/stage/lane containers pure `#ffffff` white with crisp `#000000` or same-hue `Tier D` borders (`frame_blue`, `frame_yellow`, `frame_green`). **Never** tint a loose container darker than large white child cards inside it!
   - **Normal Semantically Grouped Blocks = `Tier A` Fill + Sturdy `1.05–1.30 px` Same-Hue `Tier D` Dark Border (`89.8%` of chromatic shapes!)**:
     - `green` (`#ecffd7` + `#2b5400`), `blue` (`#e8f6ff` + `#004455`), `yellow_warm` / `yellow` (`#f7f3cc` / `#fffbd7` + `#544300`), `orange` (`#ffedd7` + `#9e5500`), `red` (`#fed9d9` + `#800000` — delta/spotlight ONLY).
     - Pairing pale `Tier A` fills with sturdy dark same-hue `Tier D` borders on pure `#ffffff` white is the exact reason authentic Batten diagrams look crisp and rich without looking pale or garish!
   - **Sole Tier-B Workhorse = `Green B` (`#ccf59f`) / Sage (`#bee3a9`)**: Strictly for narrow clocked registers, pipeline flip-flops, FIFOs (`reg`), and small optimal highlight cells (`paper_green_b`).
   - **Yellow Means Warm Cream (`#f7f3cc` / `#fffbd7`) or Earthy Olive-Gold (`#decd87` / `#d5cd7c`) — NEVER Bright Canary `#fce94f`!**
   - **2-Level Same-Hue Nesting (Parent Lighter → Child Muted Darker)**: ONLY when a colored `Tier A` parent contains colored children of the same hue (like `background-phs.svg` or `batten-c2s2-2026`), step down to Prof. Batten's authentic **desaturated muted siblings** (`green_nest` `#bee3a9`, `blue_nest` `#b7cee9`, `yellow_nest` `#decd87`, `gray_tint` `#cccccc`), NEVER neon Tier B!
   - **Strict Batten Color Priority Ladder (Calm → Warm → Alert)**:
     1. **Priority 0 (Canvas, Containers, Combinational Logic & Neutral/Idle)**: Pure `#ffffff` White (`paper`) and calm light gray (`gray_cache` `#f2f2f2` + `#5c5c5c`, `paper_gray_dark` `#cccccc` for monochrome paper deltas).
     2. **Priority 1 — Green** (`green` `#ecffd7` + `#2b5400`; narrow regs `reg` `#ccf59f`; nested `green_nest` `#bee3a9`): Clocked state, SRAM/caches/regfiles, primary active path/token, optimal results.
     3. **Priority 2 — Blue** (`blue` `#e8f6ff` + `#004455`; nested `blue_nest` `#b7cee9`; RTL ctrl wire `#4588d6`): Control plane, compute tiles/PEs, peer active path/token, standard-cell/software flow.
     4. **Priority 3 — Yellow** (`yellow_warm` `#f7f3cc` or `yellow` `#fffbd7` + `#544300`; nested/stateful `yellow_nest` `#decd87`): Toolflow stages, compute experts/FFNs, SRAM/CP/LLFU/BB blocks, Input IO cells.
     5. **Priority 4 — Orange** (`orange` `#ffedd7` + `#9e5500`; nested `orange_nest` `#f0cca4`): Routers, All-to-All crossbars, bitstruct pack/unpack rails, off-chip/host/HLS boundaries.
     6. **Priority 5 — Red (Reserved Escalation Only!)** (`red` / `highlight` `#fed9d9` + `#800000`; wire `red_c` `#c51717`): **NEVER use as a casual categorical color!** Reserve Red strictly for proposed paper deltas (`XLOOPS` CIB/LSQ), exceptions (`ECE 4750`), critical routers/controllers (`UE-CGRA`, `HammerBlade`), or bottleneck/rollback callouts.

   | Priority | Role | Outer Container / Frame | Normal Leaf Block (`Tier A + Tier D`) | Step-2 Nested Child / Reg | Authentic Paper & Course Usage |
   | :---: | :--- | :--- | :--- | :--- | :--- |
   | **0** | **Canvas / Combinational** | `#ffffff` + `#000000` | `paper` `#ffffff` + `#000000` | `gray_cache` `#f2f2f2` → `#cccccc` | Canvas, outer frames, ALUs/muxes, baseline unmodified hardware |
   | **1** | **State / Mem / Primary** | `frame_green` (`#fff` + `#2b5400`) | `green` / `sram` `#ecffd7` + `#2b5400` | `reg` `#ccf59f` / `green_nest` `#bee3a9` | Regs (`Green B`), SRAM/caches (`Green A`), primary flow/token, optimal solution |
   | **2** | **Control / Compute / Peer** | `frame_blue` (`#fff` + `#004455`) | `blue` / `control` `#e8f6ff` + `#004455` | `blue_nest` `#b7cee9` + `#143255` | Control plane, PE/compute tiles, peer flow/token, Groups/OCS (`#4588d6` ctrl wires) |
   | **3** | **Tool / Expert / BB** | `frame_yellow` (`#fff` + `#544300`) | `yellow_warm` `#f7f3cc` / `#fffbd7` + `#544300` | `yellow_nest` `#decd87` + `#544300` | Toolflow steps, experts/FFNs, SRAM/CP/LLFU/BB blocks (`imul` = `#decd87`; **NO `#fce94f`!**) |
   | **4** | **Router / Interface** | `frame_orange` (`#fff` + `#9e5500`) | `orange` / `interface` `#ffedd7` + `#9e5500` | `orange_nest` `#f0cca4` + `#9e5500` | On-chip routers, All-to-All crossbars, bitstruct message rails, off-chip IO |
   | **5** | **Delta / Hazard / Alert** | `frame_red` (`#fff` + `#800000`) | `red` / `highlight` `#fed9d9` + `#800000` | `red_nest` `#eeb5b5` + `#800000` | **Escalation ONLY**: proposed deltas (`XLOOPS`), exceptions, rollback hazards, callouts (`#c51717`) |

2. **Typographic Lightness: Regular-Weight Black `Times New Roman` or `Helvetica`**
   - **`font_mode="times"` (`Times New Roman`)**: Default for academic papers, microarchitecture, algorithms, ML mechanisms, and formal toolflows.
   - **`font_mode="helvetica"` (`Helvetica / Arial`)**: Default for modern systems/SoCs, Val/Rdy block diagrams, course handouts, and slides.
   - **Regular weight by default (`bold=False`)**: In Prof. Batten's real papers (`XLOOPS`, `big.VLITTLE`, `PyMTL3`, `UE-CGRA`), **75%–95% of all text is regular-weight pure `#000000` black** — including leaf box labels (`Front End`, `Issue`, `SLFU`, `L1 I$ 16 KB`), equations, annotations, and `(a)`/`(b)`/`(c)` captions! Reserve `bold=True` strictly for top-level structural headers (`Lane 0`, `GPP`, `Analysis Passes`). Over-bolding (`>40%` bold) makes figures look cramped and amateurish!
   - **Crisp black ink on text**: Keep `≥ 80%` of text pure `#000000` black; use colored text only on tiny direct wire-label tags matching a colored signal wire (`Red C` or `ctrl_blue`).
   - **Print-scale font ratio**: Single-col (`W ≤ 520 px`): `med_fs / W ≥ 2.1%` (`10.5–12.5 px`); double-col (`W > 520 px`): `med_fs / W ≥ 1.40%` (`10.5–12.5 px`). Never shrink below `8.0 px` (error `< 7.5 px`).
   - **Publication Math**: Use `d.math_text(...)` for italicized single-letter variables (`x`, `y`, `g`, `E`), upright operators/digits (`min`, `softmax`, `Top-2`, `Σ`), and properly positioned `_{sub}` / `^{sup}`.

3. **Crisp Border Hierarchy (`Tier D` on Chromatic Blocks) & Sharp Architectural Geometry**
   - **`1.25–1.55 px`**: Outer chip/system enclosures, focal zoomed tiles (`PE(1,2)`, `Sparse MoE FFN`), or bold highlight/delta paths (`Red C` / organic callout arrows).
   - **`1.00–1.20 px` (DEFAULT for Chromatic Blocks)**: Matching dark `Tier D` borders (`#2b5400`, `#004455`, `#544300`, `#9e5500`, `#800000`) around `Tier A` fills (`89.8%` of Prof. Batten's chromatic shapes!) — gives pale tints rich chromatic pop on a white page!
   - **`0.80–0.95 px`**: White combinational gates (`ALU`, `mux`), standard data wires, table/matrix grids (`paper_*`), and dashed stage dividers.
   - **`0.65–0.80 px`**: Sub-module ticks, micro-glyph internals, dashed Val/Rdy lassos, subtle table inner rules.
   - **Sharp `rx="0"` by default**: Almost all hardware, memory, matrix, and architectural boxes have sharp `90°` corners. Reserve `rx="4–5"` rounding strictly for software tools/processes (`toolflow.svg`) or DSL input blocks (`PyMTL3`) — never generic rounded UI cards everywhere!

4. **Arrow & Wire Color Discipline, Sleek Inkscape Arrowheads & Smooth Curves**
   Empirical audit of **1,522 arrows across 125 authentic Prof. Batten SVGs** reveals a crystal-clear habit:
   - **Pure Black (`#000000`) Is the Universal Default for Dataflow & Inter-Block Arrows (`80.9%` of all arrows; `71.4%` of SVGs are 100% black arrows!)**: Even when blocks are richly color-grouped (`T08` Yellow/Blue, `UE-CGRA` Blue/Yellow, `XLOOPS` Blue/Green, `ECE 4750` Green/Yellow), **all primary dataflow and structural arrows connecting them are pure `#000000` black** with pure `#000000` labels! Color belongs on the *blocks* to group components—never paint all primary dataflow arrows in competing bright hues!
   - **Strict Narrow Roles for Colored Arrows (`19.1%` total — Orthogonal Planes or Single Focal Overlay ONLY)**:
     - **RTL Control Signals (`#4588d6` soft steel-blue — `14.2%` of corpus arrows)**: Exclusively for orthogonal control signals entering muxes, `reg_en`, and `val`/`rdy` handshakes in RTL datapaths while data buses stay pure `#000000` black (`ECE 4750`, `PyMTL3` caches).
     - **Single Proposed Delta / Network Overlay / Callout (`#c51717` Red C — `~1%`)**: Exclusively to spotlight one proposed architectural addition (`XLOOPS` CIB/LSQ/DBN), mesh router overlay (`HammerBlade`), or slide callout pointer over a black baseline.
     - **Auxiliary Non-Data Plane (`#5ca212` Green C / `#2b5400` Green D — `~0.6%`)**: Exclusively for clock distribution (`UE-CGRA` `clk` tree) or final evaluation metric outputs (`toolflow.svg` → `Cycle Count`, `Area`, `Energy`).
   - **Feathered Inkscape Dart Arrowheads (`arrow_style="dart"`, V3 default)**: Concave-notched, narrow tapered darts (`Arrow1Mend` geometry) whose fill always matches their stroke color.
   - **Orthogonal-first routing**: Keep structural data/control buses strictly `0°`/`90°` with uniform parallel track spacing and solid junction dots (`r=1.8–2.0 px`) *only* at electrical joins.
   - **Intentional Smooth Curves Where Batten Uses Them**:
     - `d.scurve(...)`: Smooth cubic Bézier S-curves for tight parallel bundle fan-outs (as in `XLOOPS` `GPP → LLFU` and `T08` designer fan-out).
     - `d.callout_arrow(...)`: Organic `●───➤` curved callout arrows anchored with a filled dot inside a zoomed sub-block or pointing to section callouts (as in `UE-CGRA` Fig. 6!).

5. **Visual Encoding & Terse Leaf Labels Over Text Walls (Isomorphism Test)**
   Shape should reveal structure even if text were blurred:
   - **Hard Leaf-Box Text Budget**: Keep every standard leaf block to **1–2 terse lines (`≤ 4–6 words`, `≤ ~38 chars`)**: Line 1 = short architectural name (`mul`, `Lane RF`, `FSM Outputs`), optional Line 2 = compact capacity/role (`16×16`, `32×32b`, `Pure Moore`).
   - **Never turn blocks into code-summary cards**: Do **not** pack 3–5 lines of prose, semicolons (`;`), verb clauses (`drives ...`, `mixes ...`, `unpack ... & pack ...`), `LOC` counts, or RTL operators (`<<=`, `@=`, `&=`) inside a rectangle. Put **signal names on wires**, **mechanism into hardware primitives**, and **code-level notes into the caption or surrounding text** (or a 2–3 word callout badge like `4 latches` or `val ← rdy`).
     - *Bad (verbose text card)*: `"up_datapath (forward)\ninputs_valid, next_idx,\nout[k].val = ~outk_acc\n(no .rdy dependency)"`
     - *Good (Batten block)*: `"Loop Datapath"` (or white `+` / `<` primitives + `"Forward\nControl"`, with `next_idx` and `out[k].val` labeled on the outgoing wires).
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
| **Saturated `Tier B` blocks (`#fce94f`, `#9be3f5`, `#f5cd9e`, `#f6a79d`) OR container darker than white cards** | Appears `0/93` in authentic Batten SVGs; canary yellow looks garish and tinted containers around white cards invert figure-ground contrast | Use **pure `#ffffff` containers** + **`Tier A` fills with sturdy `1.05–1.25 px` matching `Tier D` borders**; keep `Green B` (`#ccf59f`) strictly for narrow clocked regs and muted siblings (`#bee3a9`, `#b7cee9`, `#decd87`) for 2-level nesting |
| **Over-bolding (`> 40%` bold text) or colored text clutter** | Shouts visually and destroys refined print typography | Keep `bold=False` and `color="black"` on ~80–90% of labels (including subpanel captions & equations) |
| **Pale `Tier A` blocks with thin `0.75 px` black strokes OR rounded UI cards (`rx=4` everywhere)** | Thin black strokes make `Tier A` fills look washed out; rounded cards look like SaaS slides | Pair `Tier A` fills with **sturdy `1.05–1.25 px` matching `Tier D` dark borders** (`89.8%` of authentic Batten chromatic shapes!) and sharp `rx=0` corners |
| **Colored primary dataflow arrows everywhere** | Authentic Batten SVGs keep 81% of all arrows pure `#000000` black (`71%` of SVGs are 100% black); rainbow arrows add visual noise | Keep standard dataflow/inter-block arrows & edge labels pure `#000000` black; restrict colored arrows to orthogonal RTL control (`#4588d6`), single focal delta (`#c51717`), or clock/metric planes (`#5ca212`) |
| **Chunky blunt triangle arrows & awkward stairstep detours** | Feels programmatic/coarse compared to Inkscape | Use V3 default feathered `dart` arrowheads, `d.scurve()`, and `d.callout_arrow()` (`●───➤`) |
| **Hollow oversized boxes or wide empty corridors** | Wastes column space (`structInk < 6%`, `bloated > 0`) | Size leaf boxes with `d.auto_box(pad_x=7, pad_y=4)` and compact gaps to `10–22 px` |
| **Verbose 3–5 line text-card / code-summary blocks** | Turns a schematic into a crowded PowerPoint slide; forces small text and hides hardware structure behind prose (`verbose-leaf-boxes`, `prose-in-block`) | Cap leaf boxes at **1–2 terse lines (`≤ 4–6` words)**; put signal names on wires, draw primitives (`register`, `mux`, `alu`, `array_box`), and move `LOC`/code notes to captions |
| **Unsolicited title banners, prose boxes, or near-miss alignment** | Clutters the figure and reads as unpolished | Omit banners unless poster requested; snap sibling edges via `Node` handles (`alignDrifts == 0`) |
