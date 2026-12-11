# Christopher Batten (cbatten) / Cornell BRG Rust Style Guide

A Rust coding style guide derived from Christopher Batten's empirical
conventions across PyMTL3 (Python), SystemVerilog (`vc_Trace`), and C/C++
(Verilator wrappers / Cornell BRG projects), adapted thoughtfully for
idiomatic Rust and PyO3 (`pymtl3/rust/`).

---

## Design Philosophy

cbatten's style across languages optimizes for **visual scannability** and
**structural discipline**—code should read like a clean engineering
specification or hardware schematic:

1. **Compact horizontal footprint**: 2-space indentation and 74-column
   visual anchors fit side-by-side windows, diffs, and terminal views.
2. **4-tier visual hierarchy**: Files, sections, logical blocks, and
   parallel inline annotations are visually unmistakable at a glance.
3. **Tabular vertical alignment**: Repetitive declarations, `match` arms,
   and field tables align into columns so subtle bugs jump out immediately.
4. **Respect hard language idioms**: Never fight `rustc` or `clippy` lints
   (`self` keyword, parens on `if`, `snake_case`/`CamelCase` rules).

---

## 1. Indentation, Whitespace, and Line Length

- **2-space indentation** for all blocks (`fn`, `struct`, `enum`, `impl`,
  `match`, `if`, `for`, `while`, `mod`). Never use 4-space indentation or
  tabs.
- **No trailing whitespace** on any line.
- **Unix LF (`\n`)** line endings and a **single trailing newline** at EOF.
- **Line length**:
  - Target: **74 columns** (matches `//===` and `//---` bars).
  - Soft limit: **79 columns**.
  - Hard limit: **88 columns**.
  - Pragmatic exceptions: URLs, long user-facing error format strings, and
    wide tabular test vectors where wrapping destroys column readability.

```rust
// Good (2-space indent, <= 74 cols)
impl Bits {
  #[inline(always)]
  pub fn from_u64_unchecked( nbits: u16, val: u64 ) -> Self {
    debug_assert!( nbits >= 1 && nbits <= 64 );
    Bits {
      inner: BitsInner::Narrow {
        nbits,
        val  : val & mask64( nbits ),
        next : 0,
      },
    }
  }
}

// Bad (4-space indent, jagged fields)
impl Bits {
    pub fn from_u64_unchecked(nbits: u16, val: u64) -> Self {
        Bits {
            inner: BitsInner::Narrow { nbits, val: val & mask64(nbits), next: 0 },
        }
    }
}
```

---

## 2. Comments, File Headers, and the 4-Tier Hierarchy

Mirror cbatten's exact **4-tier col-74 comment hierarchy** from Python and
C/C++/Verilog using Rust `//` comments (prefer `//` over `/* ... */`
blocks).

### 2.1 Tier 1 — File Header Banner (Column 74)

Every `.rs` file starts with a **74-column** `//===...` banner (`//` + 72
`=` = 74 chars) containing:

- The **exact filename** matching the file's basename (e.g. `bits.rs`),
- A concise module description wrapped at **column 74**, and
- Vertically aligned `Author :` and `  Date :` colons.
- When modifying an existing file, append the modifier's name to `Author :`
  if unlisted and append `; <Mon D, YYYY>` to `Date :` (staying `<= 74`
  cols).

```rust
//========================================================================
// bits.rs
//========================================================================
// Fixed-bitwidth `Bits` data type (1..1023 bits), multi-limb arithmetic,
// and PyMTL3 helper functions exposed via PyO3 (`pymtl3._rust`).
//
// Author : Yanghui Ou
//   Date : Dec 10, 2026
```

### 2.2 Tier 2 — Major Section, Type, and Function Banners (Column 74)

Use paired `//---...` divider bars terminating at **column 74** regardless
of indentation level above major sections, structs/enums, `impl` blocks,
and major functions:

- Column 0 (`0` spaces): `//` + 72 `-` = 74 chars
- Indent 2 (`2` spaces): `  //` + 70 `-` = 74 chars
- Indent 4 (`4` spaces): `    //` + 68 `-` = 74 chars

Place optional `//` description lines **directly below the closing `//---`
bar** (wrapped at column 74), followed by **1 blank line** before the item.
For public Rust items that benefit from `cargo doc`, place `///` doc lines
immediately before the item (after the blank line, or directly below the
banner). Never use non-standard bars (`//***`, `//~~~`, `//+++`).

```rust
//------------------------------------------------------------------------
// wide_div_rem
//------------------------------------------------------------------------
// Unsigned multi-limb division and remainder using single-limb u128 fast
// path and base-2^32 Knuth Algorithm D for multi-limb divisors. Returns
// `None` on division by zero.

fn wide_div_rem( a: &[u64], b: &[u64] ) -> Option<( Box<[u64]>, Box<[u64]> )> {
  ...
}
```

Inside an `impl` block (2-space indented, still ending at column 74):

```rust
#[pymethods]
impl Bits {

  //----------------------------------------------------------------------
  // Simulation operators (@=, <<=, _flip)
  //----------------------------------------------------------------------

  fn __imatmul__( slf: &Bound<'_, Self>, v: &Bound<'_, PyAny> ) -> PyResult<()> {
    ...
  }
}
```

### 2.3 Tier 3 — Logical Block Comments Inside Functions

Standalone `// ...` comments introducing logical phases inside a function
(e.g., `// Fast path: single-limb divisor`, `// Normalize divisor`,
`// Clear [start .. end) in dst`):

- **1 blank line before** (required, unless directly after `{` or a
  `//---` / `//===` banner).
- **Blank line after is optional**: compact style (comment directly above
  the statements) works well for 1-line headers; add a blank line after
  multi-line explanatory paragraphs.

```rust
  // Fast path: divisor fits in a single u64 limb
  if b_top == 1 {
    let d = b[0] as u128;
    ...
  }

  // General path: Knuth Algorithm D in base 2^32. All working buffers
  // live on the stack (max 32 u32 digits for 1023 bits) to avoid heap
  // allocation inside the loop.

  let mut u = [0u32; MAX_LIMBS * 2 + 1];
  let mut v = [0u32; MAX_LIMBS * 2];
```

### 2.4 Tier 4 — Inline End-of-Line Comments

Align consecutive inline `//` comments vertically when annotating parallel
struct fields, constants, enum variants, or lookup tables (within the
79-column soft limit):

```rust
pub const MAX_NBITS : u16   = 1023;  // PyMTL3 upper bound (< 1024)
const     MAX_LIMBS : usize = 16;    // ceil( 1023 / 64 ) == 16
```

### 2.5 General Comment Rules

- Single space after `//` (`// Note`, never `//Note`), except dividers
  (`//===`, `//---`) and `///` / `//!` doc comments.
- Wrap standalone prose comments at **column 74**.
- No stale commented-out dead code.

---

## 3. Delimiters, Braces, and Operator Spacing

### 3.1 Braces & Control Flow (Idiomatic Rust + cbatten)

- **Opening `{` on the same line** with one preceding space (`fn foo() {`,
  `if cond {`, `match x {`, `struct Foo {`).
- **`} else {` and `} else if ... {`** on the same line (standard Rust;
  avoids fighting `rustfmt` and Rust conventions).
- **No outer parens on `if` / `while` / `match`**—`rustc` warns
  (`unused_parens`) if you write `if ( x > 0 )`. Write `if x > 0 {`.
- **Single-line expressions / arms** are encouraged when symmetric and
  compact (see §4.2).

### 3.2 Parentheses, Brackets, and Generics

> [!IMPORTANT]
> **Tooling Decision (`rustfmt` vs. Classic cbatten Paren Spacing)**:
> `rustfmt` has no setting to preserve inner spaces inside `(` `)` (it
> always rewrites `foo( a, b )` to `foo(a, b)`). Pick **one** mode per
> crate—see §8 below.

In **Classic cbatten mode**:
- **1 space inside non-empty `(` `)`** for function definitions, calls,
  tuples, and macro invocations:
  - `fn wide_add( a: &[u64], b: &[u64], nbits: u16 ) -> Box<[u64]>`
  - `mask_wide( &mut out, nbits );`
  - `debug_assert!( nbits >= 1 && nbits <= 64 );`
- **Tight delimiters (no inner space)** for:
  - **Empty delimiters**: `()`, `[]`, `{}` — NEVER `( )` or `[ ]`.
  - **Generics & lifetimes**: `Vec<u64>`, `Bound<'_, PyAny>`, `PyResult<()>`
    (always tight `<...>`—spacing inside `< >` looks like comparisons in
    Rust!).
  - **Attributes**: `#[inline(always)]`, `#[pymethods]`, `#[getter]` (tight).
  - **Simple array/slice indexing & repeat literals**: `limbs[i]`,
    `a[..k]`, `[0u64; 16]`, `[0u8; 128]`.
  - **Short single-literal wrappers**: `Ok(0)`, `Some(x)`, `Err(e)` (or
    spaced consistently when paired with longer parallel arms).
  - **Tight unary & cast / tight index arithmetic**: `!a`, `&data.val`,
    `*nbits`, `2*i+1`, `k-1` inside index expressions.

In **`rustfmt`-managed mode**:
- Use standard tight Rust parens `foo(a, b)` enforced by `rustfmt.toml`
  (`tab_spaces = 2`, `max_width = 74`), while keeping all 4-tier col-74
  banners, 2-space indentation, import grouping, and `#[rustfmt::skip]`
  for aligned tables and `match` blocks.

---

## 4. Vertical Alignment

Vertical alignment is the most recognizable visual trait of cbatten code,
and it shines particularly well on Rust's `match` expressions, `struct`
fields, `let` blocks, and `const` definitions.

### 4.1 `struct`, `enum`, `const`, and `let` Blocks

Align colons (`:`) in structs/consts and `=` in consecutive cohesive `let`
or assignment blocks:

```rust
// Good: aligned struct fields & enum payloads
struct WideData {
  val  : Box<[u64]>,
  next : Box<[u64]>,
}

enum BitsInner {
  Narrow { nbits: u16, val: u64, next: u64 },
  Wide   { nbits: u16, data: Box<WideData> },
}

// Good: aligned consecutive `let` bindings
let word_off = start / 64;
let bit_off  = start % 64;
let first_w  = start / 64;
let last_w   = ( end - 1 ) / 64;

// Good: aligned assignments inside loops / state updates
q[i] = ( q32[2*i] as u64 ) | ( ( q32[2*i+1] as u64 ) << 32 );
r[i] = ( r32[2*i] as u64 ) | ( ( r32[2*i+1] as u64 ) << 32 );
```

### 4.2 `match` Arms (Rust Equivalent of cbatten `if`/`elif` Tables)

Align `=>` arrows across parallel `match` arms—and align parallel
sub-expressions on the RHS when symmetric:

```rust
// Good: aligned match arms
let op_name = match op {
  CompareOp::Eq => "==",
  CompareOp::Ne => "!=",
  CompareOp::Lt => "<",
  CompareOp::Le => "<=",
  CompareOp::Gt => ">",
  CompareOp::Ge => ">=",
};

let res = match op {
  CompareOp::Eq => ord.is_eq(),
  CompareOp::Ne => ord.is_ne(),
  CompareOp::Lt => ord.is_lt(),
  CompareOp::Le => ord.is_le(),
  CompareOp::Gt => ord.is_gt(),
  CompareOp::Ge => ord.is_ge(),
};

// Good: aligned PyO3 module registration
m.add_class::<bits::Bits>()?;
m.add_function( wrap_pyfunction!( bits::concat,               m )? )?;
m.add_function( wrap_pyfunction!( bits::zext,                 m )? )?;
m.add_function( wrap_pyfunction!( bits::sext,                 m )? )?;
m.add_function( wrap_pyfunction!( bits::trunc,                m )? )?;
m.add_function( wrap_pyfunction!( bits::reduce_and,           m )? )?;
m.add_function( wrap_pyfunction!( bits::reduce_or,            m )? )?;
m.add_function( wrap_pyfunction!( bits::reduce_xor,           m )? )?;
m.add_function( wrap_pyfunction!( bits::read_bytearray_bits,  m )? )?;
m.add_function( wrap_pyfunction!( bits::write_bytearray_bits, m )? )?;
```

### 4.3 Multiline Function Signatures

Both canonical forms match cbatten's Python/Verilog habits:

```rust
// Form A: aligned continuation
fn wide_format_bin( limbs: &[u64], nbits: u16,
                    prefix: &str, suffix: &str ) -> String {

// Form B: 2-space indented parameter block with aligned ':'
fn py_int_to_u64_checked(
  pi             : &Bound<'_, PyInt>,
  nbits          : u16,
  allow_negative : bool,
  trunc_int      : bool,
  op_ctx         : &str,
) -> PyResult<u64> {
```

### 4.4 Pragmatic Alignment Boundaries

- Do **not** align across blank lines or comments (they start a new group).
- Do **not** pad across wildly disparate lengths (e.g. a 1-char variable
  above a 32-char expression); split into separate groups with a blank line.
- Do **not** push lines past the 79/88-column limit just to align one
  outlier.

---

## 5. Naming Conventions & `self`

Rust's compiler enforces standard casing via built-in lints—always follow
them (never silence `non_snake_case` or `non_camel_case_types`):

| Construct | Convention | Examples |
| :--- | :--- | :--- |
| Types, structs, enums, traits | `CamelCase` | `Bits`, `WideData`, `BitsInner`, `RustSimEngine` |
| Functions, methods, locals, modules | `snake_case` | `wide_div_rem`, `mask64`, `bits`, `scheduler` |
| Constants, statics | `SCREAMING_SNAKE_CASE` | `MAX_NBITS`, `MAX_LIMBS`, `HEX_DIGITS` |
| Method receiver | `self` (keyword) | `&self`, `&mut self` (never rename in Rust!) |
| PyO3 `Bound<Self>` receiver | `slf` | `fn __imatmul__( slf: &Bound<'_, Self>, ... )` |
| PyMTL3 Python dunder methods | Exact Python name | `__add__`, `__imatmul__`, `_flip`, `_uint` |

*(Note: unlike Python where cbatten uses `s` instead of `self`, `self` is a
reserved keyword in Rust method receivers—always use `self`, and use `slf`
only where PyO3 requires an explicit `Bound<'_, Self>` parameter.)*

---

## 6. Module & Import (`use`) Ordering

Mirror cbatten's Python import grouping in Rust—separate each group with a
single blank line and sort alphabetically within each group:

1. `mod` declarations (in `lib.rs` / `mod.rs`)
2. Standard library (`std::`, `core::`)
3. External crates (`pyo3::`, `cranelift::`, ...)
4. Crate-local imports (`crate::`, `super::`)

```rust
mod bits;
#[cfg(feature = "sim")]
mod sim;

use std::cmp::Ordering;

use pyo3::basic::CompareOp;
use pyo3::exceptions::{ PyIndexError, PyTypeError, PyValueError };
use pyo3::prelude::*;
use pyo3::types::{ PyAny, PyBytes, PyInt, PySlice, PyTuple };

use crate::bits::{ Bits, mask64 };
```

---

## 7. Rust & PyO3 Engineering Idioms

Translate cbatten's hardware-grade rigor into Rust-specific guarantees:

- **Zero warnings**: `cargo build --release` and `cargo clippy` must pass
  with zero warnings (avoid blanket `#[allow(...)]`; narrow it to a single
  item with a reason if ever required).
- **Compile-time layout assertions**: Enforce critical memory-layout and
  constant invariants at compile time:
  ```rust
  const _: () = assert!( std::mem::size_of::<Bits>() == 24 );
  ```
- **Minimal, documented `unsafe`**: Prefer 100% safe Rust. Every `unsafe`
  block MUST carry a `// SAFETY:` comment explaining why the invariant
  holds (e.g. GIL held while reading `PyByteArray::as_bytes`).
- **No panics across FFI**: Never call `.unwrap()` or `.expect()` on user
  or Python input; return `PyResult<T>` with exact Python exception types
  matching `PythonBits.py` (`PyValueError`, `PyIndexError`, `PyTypeError`,
  `PyZeroDivisionError`).
- **Zero-alloc fast paths first**: On hot PyO3 paths, check
  `other.cast::<Bits>()` and `other.cast::<PyInt>()` (pointer checks, no
  `PyErr` allocation) before falling back to duck-typed `getattr` or
  `int(other)` conversion.
- **Self-aliasing safety on mutating PyO3 methods**: Any `&mut` Python
  method taking another Python object (`__imatmul__`, `__ilshift__`,
  `__setitem__`) MUST accept `slf: &Bound<'_, Self>` and extract/validate
  inputs *before* calling `slf.borrow_mut()` so `b @= b` and `b[:] = b`
  never panic with `Already mutably borrowed`.
- **Feature-gate heavy dependencies**: Keep Phase 1 `Bits` minimal (`pyo3`
  only, `abi3-py39`), and gate heavier subsystems (e.g. Cranelift JIT)
  behind Cargo features so lightweight builds stay fast and small.

---

## 8. Choosing Between Classic cbatten vs. `rustfmt`-Friendly Mode

Because `rustfmt` cannot preserve inner paren spacing (`foo( a, b )`) or
manual alignment of `let`/`=`/`//`, choose **one** workflow explicitly:

| Aspect | Mode A — Classic cbatten (Manual / Custom Checker) | Mode B — `rustfmt`-Friendly cbatten *(Recommended for teams)* |
| :--- | :--- | :--- |
| Indentation & width | 2 spaces, 74-col target | 2 spaces, `max_width = 74` in `rustfmt.toml` |
| 4-tier `//===` / `//---` banners | Identical (col-74 anchored) | Identical (col-74 anchored; `rustfmt` leaves comments alone) |
| Inner paren spacing | `foo( a, b )` (exact Python/C++ visual match) | `foo(a, b)` (auto-formatted by `cargo fmt`) |
| Vertical alignment | Everywhere (`let`, `struct`, `match`, `//`) | `#[rustfmt::skip]` on tables / `match` blocks, auto elsewhere |
| CI enforcement | Lightweight Python/Rust style checker script | `cargo fmt --check` + `cargo clippy` + banner checker |

### Starter `rustfmt.toml` (for Mode B)

```toml
edition                 = "2021"
tab_spaces              = 2
max_width               = 74
comment_width           = 74
wrap_comments           = false
newline_style           = "Unix"
use_small_heuristics    = "Max"
match_arm_blocks        = false
reorder_imports         = true
```

*(Setting `wrap_comments = false` ensures `cargo fmt` never mangles
74-column `//===` / `//---` banners or ASCII bitfield diagrams.)*
