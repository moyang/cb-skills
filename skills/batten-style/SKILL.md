---
name: batten-style
description: >-
  Enforce and audit Prof. Christopher Batten's (Cornell / BRG) coding style conventions
  across Python / PyMTL3 (RTL, CL, FL, pytest) and Rust (including PyO3 native extensions).
  Enforces 2-space indentation, 74-column 4-tier comment banners, tabular vertical alignment
  (assignments, ports, struct fields, match arms, test tables), clean import ordering, and
  language-specific engineering idioms with stdlib-only deterministic checkers supporting
  --git-diff auditing. Use when authoring, refactoring, formatting, or reviewing Python,
  PyMTL3, or Rust code in Batten / BRG style, or when auditing a git diff for style compliance.
---

# Batten / Cornell BRG Coding Style Skill (`batten-style`)

Write, refactor, and audit **Python / PyMTL3** and **Rust** code in **Prof. Christopher Batten's** Cornell / BRG engineering style—compact 2-space indentation, 74-column 4-tier visual banners, scannable vertical alignment, and deterministic AST/lexical auditing with zero external dependencies.

## Quick Reference Map (Load Only What You Need)

| Purpose | File |
| :--- | :--- |
| Shared Batten / BRG Code Principles (4-Tier Banners, Alignment, Widths) | [references/principles.md](./references/principles.md) |
| Python &amp; PyMTL3 Style Guide (RTL, CL, FL, pytest) | [references/python_pymtl3.md](./references/python_pymtl3.md) |
| Rust &amp; PyO3 Style Guide (Classic &amp; `rustfmt`-Friendly Modes) | [references/rust.md](./references/rust.md) |
| Ready-to-Use `rustfmt.toml` (`rustfmt`-Friendly Mode B) | [resources/rustfmt.toml](./resources/rustfmt.toml) |
| Canonical Verified Examples (0 errors / 0 warnings) | [examples/ex1_arbiter_rtl.py](./examples/ex1_arbiter_rtl.py), [examples/ex2_bits_ops.rs](./examples/ex2_bits_ops.rs) |

---

## Core Rules at a Glance

- **Indentation &amp; line width**: **2-space** block indentation (never 4 spaces or tabs), Unix LF, single trailing newline, no trailing whitespace. Line length target **74 cols** (soft limit **79**, hard limit **88**).
- **4-tier col-74 comment hierarchy**:
  - **Tier 1 (File header)**: 74-column `===...` banner (`#===` / `"""` in Python, `//===` in Rust) with exact filename, col-74 description, and vertically aligned `Author :` / `  Date :` colons.
  - **Tier 2 (Major banners)**: Paired col-74 `---...` bars (`#---` / `//---`) at every indent level above types, functions, sections, and test groups; description lines directly below the closing bar + 1 blank line before code.
  - **Tier 3 (Block comments)**: Standalone logical-section comments inside functions have a blank line before (unless immediately after block opener or banner); blank line after is optional.
  - **Tier 4 (Inline comments)**: Vertically align consecutive end-of-line comments across parallel declarations/constants.
- **Vertical alignment**: Align consecutive cohesive assignment/connection operators (`//=`, `@=`, `<<=`, `=`), struct/bitstruct colons (`:`), `match` arrows (`=>`), parallel `if`/`elif`/`else` bodies, and test tables—without forcing alignment across blank lines, wildly disparate LHS lengths, or past 79/88 cols.
- **Python / PyMTL3 highlights** (see [references/python_pymtl3.md](./references/python_pymtl3.md)):
  - 1 space inside non-empty parens/brackets (`def construct( s, Type ):`, `InPort( Type )`), tight empty delimiters (`()`, `[]`, `{}`) and short bit literals (`Bits1(0)`, `b4(1)`).
  - Always `s` (never `self`) on `Component` methods; `@update` / `@update_ff` with bitwise `&`, `|`, `~` (never `and`, `or`, `not`) in translatable RTL; modern `pymtl3.stdlib.stream.*` imports; `cmdline_opts` fixture on RTL tests.
- **Rust &amp; PyO3 highlights** (see [references/rust.md](./references/rust.md)):
  - Respect `rustc` idioms: `self` keyword (use `slf` for PyO3 `Bound<'_, Self>`), no outer parens on `if`/`while`/`match`, tight generics `<T>`, standard `CamelCase` / `snake_case` / `SCREAMING_SNAKE_CASE`.
  - Choose **Classic mode** (`foo( a, b )` + pervasive alignment) or **`rustfmt`-friendly mode** ([resources/rustfmt.toml](./resources/rustfmt.toml) + `#[rustfmt::skip]` on aligned tables).
  - Zero warnings (`cargo clippy`), documented `// SAFETY:` on every `unsafe` block, no `.unwrap()` across FFI, compile-time layout assertions (`const _: () = assert!( ... );`), and self-aliasing-safe PyO3 mutators.

---

## Workflow

### 1. Run the Automated Style Checker

All checkers use **Python 3 standard library only** (zero external dependencies):

- **Unified multi-language audit (auto-routes `.py` and `.rs`)**:
  ```bash
  python3 <skill_dir>/scripts/check_style.py --repo /path/to/repo --git-diff main..HEAD --changed-only
  python3 <skill_dir>/scripts/check_style.py path/to/file.py path/to/file.rs src/
  ```
- **Python / PyMTL3 checker directly**:
  ```bash
  python3 <skill_dir>/scripts/check_python_style.py path/to/module.py
  python3 <skill_dir>/scripts/check_python_style.py --repo /path/to/repo --git-diff master..HEAD --changed-only
  ```
- **Rust checker directly** (supports `--mode classic` [default] or `--mode rustfmt`):
  ```bash
  python3 <skill_dir>/scripts/check_rust_style.py --mode classic rust/
  python3 <skill_dir>/scripts/check_rust_style.py --mode rustfmt --repo /path/to/repo --git-diff main..HEAD --changed-only
  ```
- Common flags across all scripts: `--severity error|warn|all`, `--strict` (exit 1 on warnings), `--ignore W002,W006`, `--format text|json`.

Exit status is `0` when no `ERROR` findings remain (and no `WARN` findings under `--strict`), and `1` otherwise.

### 2. Perform Manual Visual &amp; Semantic Polish

Automated checkers stay intentionally conservative to minimize false positives. After clearing automated findings, do a quick manual pass for:

1. **Tabular RHS alignment**: Symmetric parallel calls, slice bounds, multi-line boolean terms, `match` arm RHS sub-expressions, and test vector tables.
2. **Banner &amp; header accuracy**: Basename matches the Tier-1 banner, `Author :` / `  Date :` updated on modified files, col-74 prose wrapping, and zero stale commented-out debug code.
3. **Language-specific soundness**:
   - *PyMTL3*: explicit `if s.reset:` in control `@update_ff`, `line_trace( s )` present, `cmdline_opts` wired on RTL tests.
   - *Rust*: `cargo check` / `cargo clippy` zero warnings, zero `unwrap()` on Python/user inputs, `// SAFETY:` comments accurate, `#[rustfmt::skip]` only on intentional aligned tables in `rustfmt` mode.
4. **Re-run the checker** (and project tests) to confirm zero regressions.
