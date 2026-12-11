# Shared Christopher Batten (cbatten) / Cornell BRG Coding Principles

Across Python/PyMTL3, Rust, SystemVerilog, and C/C++, Christopher Batten's
Cornell / BRG codebase shares one unmistakable engineering aesthetic:
**code should read like a crisp, tabular hardware specification.**

---

## 1. Compact Horizontal Footprint

- **2-space block indentation** everywhere—never 4 spaces, never tabs.
  Hardware hierarchies, nested `match`/`if` control trees, and RTL
  construction blocks go deep; 2-space indentation keeps structure legible
  without drifting off the right edge.
- **74-column visual anchor**:
  - Target line width: **74 columns** (exact width of all Tier-1 and Tier-2
    comment banners and wrapped comment prose).
  - Soft warning limit: **79 columns**.
  - Hard warning limit: **88 columns** (pragmatic exceptions only for URLs,
    long diagnostic strings, and wide tabular test vectors).
- **Clean file hygiene**: Unix LF (`\n`), single trailing newline at EOF,
  zero trailing whitespace.

---

## 2. The 4-Tier Visual Comment Hierarchy

Every file is partitioned into four visually distinct comment tiers, all
anchored cleanly to **column 74**:

| Tier | Python Syntax | Rust / C++ / SV Syntax | Purpose |
| :--- | :--- | :--- | :--- |
| **Tier 1** | `#===...` or `"""` + 74 `=` | `//===...` (74 cols) | File header: exact basename, description, aligned `Author :` / `  Date :` |
| **Tier 2** | `#---...` (ends col 74) | `//---...` (ends col 74) | Major sections, classes/structs, `impl` blocks, functions, test groups |
| **Tier 3** | `# Logical step` | `// Logical step` | In-function block headers (1 blank line before; blank line after optional) |
| **Tier 4** | `...  # Aligned note` | `...  // Aligned note` | Vertically aligned inline notes on parallel signals, constants, or fields |

### Universal Comment Rules

1. **Column-74 termination at every indent level**: A Tier-2 divider at
   indent `k` has total length `74` (so `74 - k - len(prefix)` dashes).
2. **Description below the closing bar**: Place optional description lines
   directly beneath the closing `---` bar (wrapped at col 74), followed by
   1 blank line before the class, struct, or function declaration.
3. **No stray decorative bars**: Never use `***`, `~~~`, or `+++` dividers.
4. **Single space after comment marker**: `# Text` / `// Text`, never
   `#Text` / `//Text` (except dividers, shebangs, and Rust `///` / `//!`).
5. **Update headers on edit**: When modifying an existing file, append any
   unlisted modifier to `Author :` and append `; <Mon D, YYYY>` to `Date :`
   while preserving colon alignment and the 74-column limit.
6. **Zero dead commented-out code**: Delete obsolete debug statements and
   abandoned implementations rather than leaving them commented out.

---

## 3. Tabular Vertical Alignment

Aligning parallel syntactic anchors (`=`, `:`, `//=`, `@=`, `<<=`, `=>`,
inline comments, symmetric call parens, and test-case columns) turns
repetitive declarations and control logic into scannable tables where
typos, width mismatches, and missing cases stand out immediately.

### Pragmatic Alignment Boundaries

Alignment serves readability—never push it past diminishing returns:

- **Blank lines and comments reset alignment groups**: Unrelated groups do
  not share an operator column.
- **Do not bridge wildly disparate LHS lengths**: If a 2-char variable sits
  above a 30-char indexed expression, separate them with a blank line
  rather than padding 28 spaces.
- **Never violate the 79/88-column limit just to align one outlier**: Wrap
  or separate the long line instead.

---

## 4. Language Fidelity Over Blind Uniformity

Each language has compiler-enforced idioms that must be respected while
preserving the visual DNA above:

- **Python / PyMTL3** ([python_pymtl3.md](./python_pymtl3.md)): `s` instead
  of `self`, inner paren spaces `Func( arg )`, `@update` / `@update_ff`
  bitwise RTL hygiene, modern `pymtl3.stdlib.stream.*` APIs.
- **Rust** ([rust.md](./rust.md)): `self` keyword (`slf` for PyO3
  `Bound<'_, Self>`), no outer parens on `if`/`while`/`match`, tight
  generics `<T>`, `rustc` casing rules, documented `// SAFETY:` invariants,
  and an explicit choice between Classic cbatten spacing and
  `rustfmt`-managed formatting ([../resources/rustfmt.toml](../resources/rustfmt.toml)).
- **Planned future guides**: SystemVerilog (`systemverilog.md`) and C/C++
  (`cpp.md`) share the exact same 4-tier `//===` / `//---` col-74 structure
  and 2-space indentation.
