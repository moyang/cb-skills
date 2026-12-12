# Prof. Christopher Batten's 10 Diagram Principles & Anti-Patterns (V3 — Sleek Academic Paper Edition)

Empirically distilled from **125 authentic Inkscape SVGs** (Cornell ECE 4750/5745/6745, PyMTL, BRG), **12 published academic papers** (MICRO'14 XLOOPS & PyMTL, IEEE Micro'18 Celerity & '20 PyMTL3, HPCA'21 UE-CGRA & CAPE, MICRO'22 big.VLITTLE, ASPLOS'23 HammerBlade, HPCA'23 EVE, ISCA'24 HammerBlade, MICRO'25 GSI APU & SMX), and [cbatten.gpl](../resources/cbatten.gpl).

## The 10 Core Principles

1. **Semantic Color Grouping with 4-Step `cbatten.gpl` Richness (Never Pale/Washed-Out!)**
   Authentic Prof. Batten figures balance crisp legibility with clear, non-pale chromatic hierarchy:
   - **Step 0 (Canvas)**: Pure `#ffffff` white.
   - **Step 1 (Outer Containers & Stage Bands = Authentic `cbatten.gpl` Tier A)**: Keep outer enclosures and pipeline stage bands pure `#ffffff` white OR authentic `cbatten.gpl` **Tier A** (`#e8f6ff` Blue A, `#ecffd7` Green A, `#fffbd7` Yellow A, `#ffedd7` Orange A, `#f0f0f0` soft gray — `L=92–95%`). Avoid ultra-faint 98%-white ghosts that disappear on screen/print.
   - **Step 2 (Foreground Semantic Blocks = Calibrated `cbatten.gpl` Mid-Tier `M` + Matching `Tier D` Borders)**: Pure Tier A (`L=92–95.5%`) looks washed-out on foreground leaf boxes! Paint related functional blocks with the calibrated **`cbatten.gpl` Mid-Tier `M`** (`green_m` `#dbf8bc`, `blue_m` `#c2ecfa`, `yellow_m` `#fef3a0`, `orange_m` `#fadbb8`, `red_m` `#fac0bb` — exact `~50% A↔B` midpoint, `L=81–87%`, `13.5–18.5:1` contrast with `#000000` ink!) paired with authentic **`Tier D` dark hue hairlines** (`green`, `blue`, `yellow`, `orange`, `red`, `highlight`, `0.85–1.0 px`) on standalone blocks (matching Prof. Batten's `XLOOPS`, `PolyHS`, `ECE 4750`, and `toolflow.svg`), OR crisp `#000000` hairlines (`paper_green`, `paper_blue`, `paper_yellow`, `paper_orange`, `paper_red`) inside tables and matrix grids!
   - **Step 3 (Focal Highlights, Registers & Embedded Micro-Tokens = Authentic `cbatten.gpl` Tier B)**: Use verbatim `cbatten.gpl` **Tier B** (`green_b` `#ccf59f`, `blue_b` `#9be3f5`, `yellow_b` `#fce94f`, `orange_b` `#f5cd9e`, `red_b` `#f6a79d` — `L=65–79%`) for clocked registers (`reg`), nested memory/token badges (`HBM`, `t₁`, `t₂`), and focal zoomed tiles (`BB₀`, `G₀`) so they step cleanly above `M`-tier blocks.
   - **Strict Batten Color Priority Ladder (Calm → Warm → Alert)**:
     Never pick hues randomly or jump to Red for ordinary peer categories! Assign semantic groups strictly in this priority order (matching empirical frequencies in Prof. Batten's 125-SVG corpus):
     1. **Priority 0 (Canvas, Neutral Logic & Idle)**: Pure `#ffffff` White (canvas, outer frames, simple combinational primitives) and calm neutral grays (`paper_gray` `#efefef`, `paper_gray_dark` `#e4e4e4`) for supporting/baseline/idle blocks.
     2. **Priority 1 — Green** (`green` / `paper_green`, fill `green_m` `#dbf8bc`, focal/reg `green_b` `#ccf59f`, border `green_d` `#2b5400`): First chromatic group — primary active path/token, stateful hardware, registers/SRAM/memory.
     3. **Priority 2 — Blue** (`blue` / `paper_blue`, fill `blue_m` `#c2ecfa`, focal `blue_b` `#9be3f5`, border `blue_d` `#004455`, RTL ctrl wire `#4588d6`): Second chromatic group — peer active path/token, control plane, shared library rail, compute tiles.
     4. **Priority 3 — Yellow** (`yellow` / `paper_yellow`, fill `yellow_m` `#fef3a0`, focal `yellow_b` `#fce94f`, border `yellow_d` `#544300`): Third semantic group — compute experts/FFNs, tools, compilers, transforms, SRAM sub-arrays.
     5. **Priority 4 — Orange** (`orange` / `paper_orange`, fill `orange_m` `#fadbb8`, focal `orange_b` `#f5cd9e`, border `orange_d` `#9e5500`): Fourth semantic group — routers, interconnects, All-to-All crossbars, bitstruct pack/unpack rails, external I/O.
     6. **Priority 5 — Red (Reserved Escalation Only!)** (`red` / `highlight`, fill `red_m` `#fac0bb`, focal `red_b` `#f6a79d`, border `red_d` `#800000`, wire `red_c` `#c51717`): **NEVER use as a casual categorical color!** Reserve Red strictly for errors, hazards, exceptions, bottlenecks, critical-path alerts, or explicit proposed hardware deltas vs. a neutral baseline (`XLOOPS` CIB/LSQ).
   - **Purposeful 2–4 Coherent Groups (Never Random Rainbow!)**: Every chromatic fill must map to a clear semantic role shared across related blocks (2–4 families max, zero unmotivated Red).

   | Priority | Role | Style Key | Fill (`M` / `B`) | Border (`D` / `#000`) | Authentic Paper & Course Usage |
   | :---: | :--- | :--- | :--- | :--- | :--- |
   | **0** | **Canvas / Neutral** | `paper` / `neutral` | `#ffffff` | `#000000` | Canvas, outer frames, zoomed interiors, combinational logic |
   | **0** | **Supporting / Idle** | `paper_gray` / `paper_gray_dark` | `#efefef` / `#e4e4e4` | `#000000` | Supporting dense ops (`RMSNorm`/`Attn`), lane bands, idle blocks |
   | **1** | **Primary Group / State** | `green` / `reg` / `paper_green` | `#dbf8bc` / `#ccf59f` | `#2b5400` / `#000000` | **1st semantic group**: primary flow/token, memory arrays, pipeline registers |
   | **2** | **Peer Group / Control** | `blue` / `control` / `paper_blue` | `#c2ecfa` / `#9be3f5` | `#004455` / `#000000` | **2nd semantic group**: peer flow/token, control plane, library rail, compute tiles |
   | **3** | **Compute / Tool Group** | `yellow` / `tool` / `paper_yellow` | `#fef3a0` / `#fce94f` | `#544300` / `#000000` | **3rd semantic group**: MoE experts/FFNs, toolflow stages, compilers, BBs |
   | **4** | **Routing / Interface** | `orange` / `interface` / `paper_orange` | `#fadbb8` / `#f5cd9e` | `#9e5500` / `#000000` | **4th semantic group**: routers, All-to-All crossbars, bitstruct/IO boundaries |
   | **5** | **Delta / Hazard / Alert** | `red` / `highlight` / `paper_red` | `#fac0bb` / `#f6a79d` | `#800000` / `#000000` | **Escalation ONLY**: proposed deltas (`XLOOPS`), bottlenecks, exceptions, hazards |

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
| **Sterile all-white blocks OR random 5-hue rainbow clutter** | All-white blocks hide cross-panel connections; arbitrary rainbows look noisy | Keep backgrounds pure white/lightest tint, and group related blocks with 2–4 coherent Tier-A/B `cbatten.gpl` fills (`Green → Blue → Yellow → Orange`, Red alert-only) |
| **Over-bolding (`> 40%` bold text) or colored text clutter** | Shouts visually and destroys refined print typography | Keep `bold=False` and `color="black"` on ~80–90% of labels (including subpanel captions & equations) |
| **Heavy colored borders & rounded UI cards (`rx=4` everywhere)** | Looks like a SaaS diagram instead of a MICRO/HPCA figure | Use sharp `rx=0` boxes with crisp `0.8–0.9 px` `#000000` hairlines (`paper_*` styles) |
| **Colored primary dataflow arrows everywhere** | Authentic Batten SVGs keep 81% of all arrows pure `#000000` black (`71%` of SVGs are 100% black); rainbow arrows add visual noise | Keep standard dataflow/inter-block arrows & edge labels pure `#000000` black; restrict colored arrows to orthogonal RTL control (`#4588d6`), single focal delta (`#c51717`), or clock/metric planes (`#5ca212`) |
| **Chunky blunt triangle arrows & awkward stairstep detours** | Feels programmatic/coarse compared to Inkscape | Use V3 default feathered `dart` arrowheads, `d.scurve()`, and `d.callout_arrow()` (`●───➤`) |
| **Hollow oversized boxes or wide empty corridors** | Wastes column space (`structInk < 6%`, `bloated > 0`) | Size leaf boxes with `d.auto_box(pad_x=7, pad_y=4)` and compact gaps to `10–22 px` |
| **Unsolicited title banners, prose boxes, or near-miss alignment** | Clutters the figure and reads as unpolished | Omit banners unless poster requested; snap sibling edges via `Node` handles (`alignDrifts == 0`) |
