# Prof. Christopher Batten's 10 Diagram Principles & Anti-Patterns (V2 — Academic Paper & Course Calibrated)

Empirically distilled from **125 authentic Inkscape SVGs** (Cornell ECE 4750/5745/6745, PyMTL, BRG), **12 published academic papers** (MICRO'14 XLOOPS & PyMTL, IEEE Micro'18 Celerity & '20 PyMTL3, HPCA'21 UE-CGRA & CAPE, MICRO'22 big.VLITTLE, ASPLOS'23 HammerBlade, HPCA'23 EVE, ISCA'24 HammerBlade, MICRO'25 GSI APU & SMX), and [cbatten.gpl](../resources/cbatten.gpl).

## The 10 Core Principles

1. **Academic-Paper Information Density (No Hollow Boxes, No Empty Corridors)**
   Published Batten figures (XLOOPS, big.VLITTLE, PyMTL3, UE-CGRA, HammerBlade) achieve **7.5%–16.3% dark structural ink**, **64%–99% structural tile occupancy**, and **0.2%–5.2% structural dead zone**. Every square centimeter carries real architectural substance—signal names, bit widths, port names, SRAM capacities (`24 × 32b 2r2w`, `128×`, `16 KB`), pass lists, concrete protocols.
   - **Zero hollow leaf boxes**: Leaf boxes MUST tightly hug their labels (`pad_x = 5–12 px`, `pad_y = 3–8 px`; 1-line slim bars like `Front End`, `Issue`, `Back End`, `Funnel/Router`, `L1 I$ 16 KB` are **`18–26 px` tall**!). Never draw a `220×120 px` box around one tiny word unless it is a container enclosing sub-blocks or routing dense internal ports.
   - **Tight inter-block gaps**: Sibling blocks sit **`8–24 px`** apart (expanding to `30–46 px` ONLY where multi-wire bundles, Val/Rdy lassos, or dense buses physically require the room).
   - **Never mask empty space with giant pastel fills or unsolicited filler legend boxes**: Stage-1 measures *structural ink* (`lum < 185`, dark strokes & glyphs ONLY), so bloated pastel boxes still fail!

2. **True-to-Print Canvas Budgets & Tight Framing**
   - **Single-column IEEE/ACM paper or vertical toolflow (`~3.3–3.5 in`)**: **`340–460 px` wide**.
   - **Double-column IEEE/ACM paper or complex datapath (`~6.5–7.0 in`)**: **`580–760 px` wide**.
   - **Compact SoC / Val-Rdy / block diagram**: **`460–600 px` wide**.
   - **16:9 Slide figure**: **`640–800 px` wide**.
   - **Outer margins**: **`1.5%–3.5%`** of canvas (`auto_fit=True, pad=8..10`; `bbox_area_ratio ≥ 0.85`; authentic Batten median is **90%**).
   - **Never inflate the canvas to `850–1000+ px` with tiny `8–9 px` text!** Compact canvases make `10.5–13 px` labels read bold, crisp, and authoritative at IEEE print scale.

3. **Authentic Typography: `Times New Roman` or `Helvetica` + Print-Scale Ratio**
   Prof. Batten's diagrams use two crisp canonical typefaces—NEVER spindly condensed fallbacks or trendy web fonts:
   - **`font_mode="times"` (`'Times New Roman', Times, serif`) — Default for academic papers, microarchitecture, compiler/framework pipelines, and formal toolflows** (used in XLOOPS, big.VLITTLE, PyMTL/PyMTL3, UE-CGRA, HammerBlade ASPLOS'23, EVE).
   - **`font_mode="helvetica"` (`Helvetica, 'Helvetica Neue', Arial, sans-serif`) — Default for clean modern systems/SoCs, Val/Rdy block diagrams, course handouts, and slides** (used in `tut09-proc-xcel`, Celerity, GSI APU, SMX, HammerBlade ISCA'24).
   - **`mono` (`Consolas, 'Courier New', monospace`)** — Reserved for inline code/CLI/bitfield literals only.
   - **Print-scale font ratio (CRITICAL!)**:
     - Single-col / portrait (`W ≤ 520 px`): box labels **`11–13 px`**, headers **`12–14 px`**, port/wire labels **`9.5–11 px`** → **`med_fs / W ≥ 2.1%`** (`~6–8 pt` when printed at `3.5"`!).
     - Double-col / wide (`W > 520 px`): box labels **`11–13 px`**, headers **`12–14 px`**, port/wire labels **`9.5–11 px`** → **`med_fs / W ≥ 1.40%`** (`~7–9 pt` when printed at `7.0"`!).
     - Absolute floor: **≥ 8.0 px** (hard error `< 7.5 px`). Never shrink fonts to squeeze a bad layout—compact empty corridors instead!

4. **Restrained, Purposeful `cbatten.gpl` Semantic Coloring**
   Published Batten papers practice **disciplined color restraint**—never painting every single box a different loud rainbow pastel!
   - **Monochrome / Grayscale baseline**: For pure software frameworks (`PyMTL3` Fig. 1b), monochrome Val/Rdy block diagrams (`tut09-proc-xcel`), or delta-shaded microarchitectures (`big.VLITTLE` Fig. 1: white baseline scalar cores + `#d9d9d9`/`#e6e6e6` shaded vector additions), crisp black-and-white + grayscale is 100% authentic and ultra-legible!
   - **Focused `cbatten.gpl` semantic accents**: When color encodes hardware/system roles, apply **1–3 purposeful `cbatten.gpl` families** strictly pairing **Tier A/B fill + Tier D stroke from the SAME hue family** (with crisp black text):

   | Role | Fill | Stroke | Authentic Paper & Course Usage |
   | :--- | :--- | :--- | :--- |
   | **Neutral / Baseline** (`neutral`) | `#ffffff` | `#000000` | Combinational logic (ALUs, muxes), baseline cores, artifacts, primary data wires |
   | **Shaded Delta / Secondary** (`gray` / `gray_tint`) | `#e6e6e6` / `#d9d9d9` | `#000000` | Added/vectorized units vs. white baseline (big.VLITTLE Fig. 1), secondary blocks |
   | **State / Registers** (`reg`) | `Green B` `#ccf59f` | `Green D` `#2b5400` | Registers, pipeline regs, FIFOs/queues |
   | **Memory / Storage** (`sram`) | `Green A` `#ecffd7` | `Green D` `#2b5400` | SRAM/cache arrays, regfiles, L1/L2 caches (XLOOPS, ECE 4750) |
   | **Control / Infra** (`control`) | `Blue A` `#e8f6ff` | `Blue D` `#004455` | Control plane, LMU/lanes/crossbar containers (XLOOPS), Standard-Cell Library rail |
   | **Control Wires** (`ctrl_blue`) | — | `#1b75bc` | Control/select/enable/status wires & labels in RTL datapaths |
   | **Tools / Compute** (`tool`) | `Yellow A` `#fffbd7` | `Yellow D` `#544300` | Toolflow steps (`rx=5`, solid=synthesis/P&R, dashed=verification/sim) — avoid loud `Yellow B` unless specifically spotlighted! |
   | **Interfaces / I/O** (`interface`) | `Orange A` `#ffedd7` | `Orange D` `#9e5500` | Vertical bitstruct pack/unpack bars, external I/O, spotlighted DUT |
   | **Paper Delta / Highlight** (`highlight`) | `Red A` `#fed9d9` | `Red D` `#800000` | Proposed hardware additions (`CIB 8×`, `LSQ 16×` in XLOOPS), hazards, critical paths (`Red C` `#c51717` arrows) |

5. **Crisp Paper-Grade Stroke Hierarchy (Thin, Not Cartoony)**
   Published Batten figures look sharp because their line weights are refined and disciplined:
   - **`1.3–1.6 px`**: Outer chip/system frames or bold highlight/delta paths (`Red C` proposed interconnects).
   - **`0.95–1.1 px`**: Standard module borders, ALUs, muxes, and primary data wires.
   - **`0.8–0.95 px`**: Internal sub-blocks, control wires, array ticks, mini queues, and zoom callout lines.
   - **`0.7–0.85 px`**: Gray dashed stage dividers, Val/Rdy oval lassos, and dashed leader lines.
   - **Shape encodes role**: Sharp `rx="0"` rectangles for hardware modules, storage, and pass cards; subtle `rx="4–6"` rounded rectangles *specifically* for tools/processes/DSL stages; dashed borders for verification steps or logical scopes.

6. **Grid-Snapped Rectilinear Precision**
   - Align sibling module edges, baselines, and parallel wire tracks cleanly on a **5 px / 10 px grid** (2.5 px fine step allowed for dense single-col microarchitecture).
   - **Orthogonal-first routing**: Keep wires strictly horizontal/vertical (`0°`/`90°`). Reserve diagonals strictly for mux/ALU trapezoids, zoom-callout lines, or direct fan-in arrows (as in `PyMTL3` Fig. 1b).
   - Place solid junction dots (`r ≈ 2.0 px`) *only* where wires electrically join (never on crossings).

7. **Domain-True Iconography (Isomorphism Test)**
   Shape should carry meaning even if text were hidden:
   - Horizontal & vertical mux trapezoids (`d.mux`, `d.vertical_mux`), horizontal & vertical notched ALUs (`d.alu`, `d.vertical_alu`), clock-triangled registers (`d.register`), entry-ticked RF/buffer arrays (`d.array_box`), open/closed segmented mini-queues (`d.mini_queue`), 3D offset stacks (`d.stacked_box`, `d.sram(..., stack=2)`), orange bitstruct rails (`d.bitstruct_bar`), compact 3-arrow Val/Rdy bundles + dashed oval lassos (`d.val_rdy`), dense inline-arrow list cards (`d.compact_list_box`), and multi-zoom projection callouts (`d.zoom_callout`).

8. **Unambiguous Directional Flow & Multi-Panel Cohesion**
   - Left-to-right for datapaths, pipelines, and frameworks; top-to-bottom for toolflows, vertical lanes (XLOOPS), and memory hierarchies (big.VLITTLE).
   - Route feedback/bypass/coherence paths along dedicated thin horizontal/vertical bus tracks (`10–18 px` pitch) so arrows never slice across boxes.
   - Align `(a)` and `(b)` panels cleanly along shared top/bottom baselines with `12–18 px` gutters and centered `(a) ...` / `(b) ...` captions.

9. **Concrete Technical Specificity & Minimal Prose (No Default Title Block)**
   - **No default title/subtitle banner**: Unless the user explicitly asks for a standalone poster or self-contained sheet, **do NOT put a boxed title header or explanatory italic subtitle inside the figure**—in academic papers and docs, the surrounding caption owns the title and prose.
   - **Terse technical tokens, not sentences**: Pack real capacities, port counts, signal names, bit-widths, and formulas (`Lane RF / 24 × 32b / 2r2w`, `19.2 Tb/s`, `384 MB`, `32b /`, `argmin`, `C₁₂`) directly on the geometry—avoid full-sentence descriptions, "Key Takeaway / Why X Beats Y" prose boxes, or multi-line footer blurbs inside the SVG.
   - **Borders mean real scope**: Unless a poster layout is explicitly requested, let subpanels `(a)`, `(b)`, `(c)` sit directly on clean white paper (as in `UE-CGRA Fig. 6` and `PyMTL3 Fig. 1`) rather than wrapping every panel in a decorative black outer frame.

10. **Inkscape-Clean Vector Hygiene**
    Standard SVG 1.1 with semantic Inkscape `<g>` layers (`bg` → `containers` → `wires` → `blocks` → `annotations`), explicit `viewBox`, opaque `#ffffff` canvas rect, `markerUnits="userSpaceOnUse"` on crisp triangular arrowheads, escaped XML entities (`&amp;`, `&lt;`, `&gt;`), zero `<foreignObject>`, zero `<filter>`, zero gradients, zero external URLs.

---

## Anti-Patterns (Automatic Judge Flags)

| Anti-Pattern | Why It Fails Batten Standards | Fix |
| :--- | :--- | :--- |
| **Hollow oversized boxes (`200×120 px` holding 1 word)** | Destroys information density even when filled with pastel color! | Use `d.auto_box(pad_x=8, pad_y=5)` or pack internal sub-blocks/ports inside the box |
| **Tiny spindly text on an oversized canvas (`W > 820 px`, `fs/W < 1.3%`)** | Unreadable when printed in an IEEE/ACM paper column | Shrink canvas width to `340–460 px` (1-col) or `580–760 px` (2-col) and use `10.5–13 px` Times/Helvetica labels |
| **Wide empty wire corridors or unused interior holes** | Wasted paper real estate (`struct_ink < 6%`, `struct_dz > 14%`) | Tighten inter-block spacing to `10–26 px`, tuck annotations/glossaries cleanly into corner pockets |
| **Gratuitous rainbow pastels or loud bright fills (`Yellow B` everywhere)** | Looks like PowerPoint clip-art instead of a MICRO/HPCA paper | Keep baseline neutral white/gray; use soft Tier A fills + Tier D strokes purposefully for 1–3 semantic roles |
| **Unsolicited title/subtitle banners, prose takeaway boxes, or filler legends** | Turns an academic paper figure into a wordy poster and clutters the graphic with prose that belongs in the caption | Omit top title banners unless a poster/standalone sheet is requested; replace prose boxes with terse inline labels on the geometry itself |
| **Chunky `1.8–2.5 px` strokes on internal boxes/wires** | Looks coarse and crowds dense microarchitecture | Use refined `0.9–1.05 px` internal borders/wires, reserving `1.3–1.6 px` for outer frames or delta highlights |
| **Wires slicing through boxes/text or missing arrowheads/junction dots** | Breaks technical readability | Route strictly rectilinearly, mask inline labels cleanly, verify every arrowhead touches its target edge |
