# Christopher Batten (cbatten) / Cornell BRG PyMTL3 Style Guide

Empirically verified against `pymtl3-net` (`master`, 162 Python files) and
`pymtl3` (`pymtl3/stdlib` and `examples`, 151 Python files).

---

## 1. Indentation, Whitespace, and Line Length

- **2-space indentation** for all logical code blocks (`def`, `class`, `if`,
  `for`, `while`, `with`, `try`). Never use 4-space block indentation or tabs.
- **No trailing whitespace** on any line.
- **Unix LF (`\n`) line endings** and a **single trailing newline** at EOF.
- **Line length**:
  - Target: **74 columns** (matches divider bars; 95% of `pymtl3-net` lines are
    `<= 74` chars).
  - Soft warning threshold: **79 columns**.
  - Hard warning threshold: **88 columns**.
  - Pragmatic exceptions: URLs, long error/assertion strings, and wide tabular
    `mk_test_case_table` or `TestVectorSimulator` rows where wrapping breaks
    column readability.

```python
# Good (2-space block indent; aligned continuation inside parens)
class InputUnitRTL( Component ):

  def construct( s, PacketType, QueueType=NormalQueueRTL ):
    s.recv = RecvIfcRTL( PacketType )
    s.send = SendIfcRTL( PacketType )

# Bad (4-space block indent, trailing spaces)
class InputUnitRTL(Component):
    def construct(s, PacketType, QueueType=NormalQueueRTL):
        s.recv = RecvIfcRTL(PacketType)
```

---

## 2. Comments, File Headers, and the 4-Tier Hierarchy

Christopher Batten / Cornell BRG code organizes comments into a strict
**4-tier visual hierarchy** anchored to **column 74**, making hardware
modules, sections, logical blocks, and signal tables scannable at a glance.

### 2.1 Tier 1 — File Header Banner

Every non-`__init__.py` module starts with a **74-column** banner — either
a `#===...` comment banner (`#` + 73 `=` = 74 chars) or a module docstring
banner (`"""` / `'''` with 74 `=` chars; 73 tolerated in legacy files) —
containing:

- The **exact filename** matching the file's basename (e.g.,
  `MeshRouterMflitRTL.py`),
- A concise module description wrapped at **column 74**, and
- Vertically aligned `Author :` and `  Date :` colons (either right-aligned
  `Author :` / `  Date :` or left-aligned `Author :` / `Date   :`).
- **Updating existing files**: When modifying an existing file, append the
  modifier's name to `Author :` if not already listed (e.g.,
  `Author : Cheng Tan, Yanghui Ou`) and append `; <Mon D, YYYY>` to `Date :`
  (e.g., `  Date : Feb 9, 2020; Dec 5, 2026`), preserving colon alignment and
  staying within **74 columns** (without duplicating today's date if already
  present).

```python
# Good (docstring style — 74 '=' chars, exact filename, aligned colons)
"""
==========================================================================
MeshRouterMflitRTL.py
==========================================================================
Mesh router that supports multi-flit packets.

Author : Yanghui Ou
  Date : Feb 13, 2020
"""

# Good (comment style — '#' + 73 '=' = 74 chars total)
#=========================================================================
# Router.py
#=========================================================================
# A generic router model parameterized by input, route, switch, and output
# unit types.
#
# Author : Yanghui Ou, Cheng Tan
#   Date : Mar 26, 2019

# Bad (wrong filename, misaligned colons, wrong bar width)
"""
==================================================
MeshRouteRTL.py
==================================================
Mesh router.
Author: Someone
Date: Jan 1, 2020
"""
```

### 2.2 Tier 2 — Major Section, Class, and Function Banners

Use paired `#---...` divider bars terminating at **column 74** (regardless
of indentation level) above top-level classes, functions, major internal
sections, and pytest test groups:

- Column 0 (`0` spaces): `#` + 73 `-` = 74 chars
- Indent 2 (`2` spaces): `  #` + 71 `-` = 74 chars
- Indent 4 (`4` spaces): `    #` + 69 `-` = 74 chars

Place optional `#` description lines **directly below the closing `#---`
bar** (wrapped at column 74), followed by **1 blank line** before the
`class` / `def` / code block. Prefer `#---` banners with `#` description
lines **above** `class` and `def` over PEP-257 `"""..."""` docstrings
**inside** them. Never use non-standard decorative bars (`#***`, `#~~~`,
`#+++`).

```python
# Good (col-74 bars at every indent level, description below closing bar)
#-------------------------------------------------------------------------
# MeshRouterMflitRTL
#-------------------------------------------------------------------------
# Multi-flit mesh router supporting configurable port counts and payload
# length field names.

class MeshRouterMflitRTL( Component ):

  #-----------------------------------------------------------------------
  # Construct
  #-----------------------------------------------------------------------

  def construct( s, Header, PositionType ):

    #---------------------------------------------------------------------
    # If latency > 0 and channel queue exists
    #---------------------------------------------------------------------

    if s.latency > 0:
      ...

# Bad (PEP-257 docstring inside def/class, wrong widths, stray '#***' bar)
#***********************************************************
# BadClass
#***********************************************************
class BadClass( Component ):
  """Docstring inside class instead of #--- banner above."""
  #-------------------------------------------------------------------------
  def construct( s ):
    """Docstring inside method."""
    pass
```

### 2.3 Tier 3 — Block Comments Inside `construct()` & Functions

Standalone `# ...` comment lines (or contiguous multi-line `# ...` comment
paragraphs) introducing logical blocks inside `construct()` or functions —
such as `# Local parameters`, `# Interface`, `# Components`,
`# Connections`, `# Logic`, `# Register input`, or
`# Wire the position ports of router` — follow these spacing rules:

- **1 blank line before** (required, unless immediately following a `:`
  block opener or a `#---` / `#===` banner) to visually separate the new
  section from preceding statements.
- **Blank line after is optional**: compact style with no blank line
  between the comment header and the statements it introduces (e.g.,
  `# Local parameters` directly followed by `s.num_inports = num_inports`)
  is completely valid and often more compact and readable. Adding a blank
  line after a comment (or multi-line explanatory paragraph) is also
  acceptable; stay consistent with the surrounding file.

```python
# Good (compact style — blank line before each block comment, none after)
  def construct( s, PacketType, PositionType, ncols=4, nrows=4 ):

    # Local parameters
    s.num_routers = ncols * nrows

    # Interface
    s.recv = [ RecvIfcRTL( PacketType ) for _ in range( s.num_routers ) ]
    s.send = [ SendIfcRTL( PacketType ) for _ in range( s.num_routers ) ]

    # Wire the position ports of each router
    for y in range( nrows ):
      for x in range( ncols ):
        s.routers[y*ncols+x].pos.pos_x //= x
        s.routers[y*ncols+x].pos.pos_y //= y

    # Connect routers together in a 2D mesh. Channels are stored in a
    # single flat list ordered by source router index.

    chl_id = 0
    for i in range( s.num_routers ):
      ...

# Bad (no blank line separating a block comment from preceding code)
    # Local parameters
    s.num_routers = ncols * nrows
    # Interface
    s.recv = [ RecvIfcRTL( PacketType ) for _ in range( s.num_routers ) ]
```

### 2.4 Tier 4 — Inline End-of-Line Comments

When consecutive parallel signal, port, constant, or table lines carry
inline end-of-line `# ...` comments, align the `#` character vertically to
a shared column (as long as the aligned lines stay within the 79-column
soft limit):

```python
# Good (vertically aligned inline '#' column)
STATE_HEADER = Bits2(0)  # Waiting for header flit
STATE_BODY   = Bits2(1)  # Forwarding body flits
STATE_DRAIN  = Bits2(2)  # Draining final tail flit

s.en     = InPort ()        # Arbiter enable
s.reqs   = InPort ( Type )  # Request vector
s.grants = OutPort( Type )  # One-hot grant vector

# Bad (jagged inline '#' columns)
STATE_HEADER = Bits2(0) # Waiting for header flit
STATE_BODY   = Bits2(1)  # Forwarding body flits
STATE_DRAIN  = Bits2(2)     # Draining final tail flit
```

### 2.5 General Comment Formatting Rules

- **Single space after `#`**: Always put one space after `#` (`# Comment`,
  not `#Comment`). Exceptions: `#===...` / `#---...` dividers, `#!`
  shebangs, bare `#` paragraph separators, and tooling directives
  (`# noqa`, `# type:`, `# pragma:`).
- **Wrap prose at column 74**: Wrap standalone prose `# ...` comment lines
  at **column 74** to align visually with Tier 1 and Tier 2 banners
  (exceptions: URLs, ASCII diagrams / bitfield boxes containing `+---` or
  `|`, aligned table headers, `''' TUTORIAL` markers, and tooling
  directives).
- **No stale commented-out dead code**: Remove leftover debug prints or
  commented-out old implementations instead of committing dead code blocks.

```python
# Good (1 space after '#', wrapped <= 74 cols)
# Route packets using dimension-order XY routing: traverse X first until
# pos_x matches dst_x, then traverse Y until pos_y matches dst_y.

# Bad (missing space after '#', prose exceeding col 74, dead code)
#Route packets using dimension-order XY routing: traverse X first until pos_x matches dst_x, then traverse Y until pos_y matches dst_y.
# print("debug:", s.out_dir)
```

---

## 3. Parentheses, Brackets, and Operator Spacing

### Inner Spaces (Signature cbatten Convention)

Put **one space** immediately after `(` / `[` and before `)` / `]` for:

1. **`def` and `class` headers** (99% of `pymtl3-net`):
   - `class MeshNetworkRTL( Component ):`
   - `def construct( s, PacketType, PositionType, ncols=4, nrows=4 ):`
   - `def line_trace( s ):`
2. **Ports, wires, interfaces, and component instantiations**:
   - `s.recv = RecvIfcRTL( PacketType )`
   - `s.pos  = InPort( PositionType )`
   - `s.full = Wire( Bits1 )`
   - `s.q    = NormalQueueRTL( PacketType, num_entries=2 )`
3. **General calls and list comprehensions**:
   - `for i in range( s.num_routers ):`
   - `XType = mk_bits( clog2( ncols ) )`
   - `s.recv = [ RecvIfcRTL( PacketType ) for _ in range( s.num_inports ) ]`

### Tight Delimiters (No Inner Space)

Do **not** insert spaces inside:

1. **Empty delimiters** (100% in `pymtl3-net`): `()`, `[]`, `{}` — NEVER `( )`
   or `[ ]`.
   - `s.full = Wire()`
   - `def test_sanity_check():`
   - `pkts = []`
2. **Short bit-literal constructors & simple numeric literals**:
   - `Bits1(0)`, `Bits3(0)`, `Bits32(0xdeadbeef)`, `b2(0)`, `b5(i)`, `range(5)`
3. **Simple subscripting and slicing**:
   - `s.recv[i]`, `s.in_[0:nreqs]`, `s.routers[y*ncols+x]`
   - (Spaced indexing like `s.send[ s.out_dir ].val` is acceptable for longer
     expressions.)

### Multiline `def construct` Signatures

Both canonical BRG multiline forms are accepted:

```python
# Form A: aligned continuation
  def construct( s, PacketType, PositionType,
                 ncols=4, nrows=4, chl_lat=0 ):

# Form B: 2-space indented parameter block with aligned '='
  def construct( s,
    Header,
    PositionType,
    InputUnitType  = InputUnitRTL,
    RouteUnitType  = MeshRouteUnitRTLMflitXY,
    SwitchUnitType = SwitchUnitGrantHoldRTL,
    OutputUnitType = OutputUnitRTL,
  ):
```

### Operator & Keyword Spacing

- Spaces around binary operators: `a = b`, `a //= b`, `a @= b`, `a <<= b`,
  `a == b`, `a & b`, `a | b`.
- Tight unary bitwise NOT: `~s.full`, `~s.send.rdy`.
- Tight arithmetic inside compact indices/slices is idiomatic: `i+1`, `i-1`,
  `s.routers[y*ncols+x]`, `clog2( num_entries+1 )`.
- Keyword defaults: `ncols=4` (tight) on single lines, or aligned `=` in
  multiline blocks (`num_inports    = 2`).

---

## 4. Vertical Alignment

Vertical alignment of operators, signals, ports, conditions, and expressions
across parallel lines is a signature cbatten / Cornell BRG convention that
turns repetitive hardware wiring and control logic into scannable tables.

### 4.1 Consecutive Operator Blocks (`//=`, `@=`, `<<=`, `=`)

Align assignment and connection operators vertically across consecutive
cohesive statements—for **both** `s.<attr>` declarations/connections (even
when entries span multiline comprehensions or calls) **and** plain local
variable blocks (`ncols`/`nrows`/`ntiles`, `in_q`/`out_q`, `addr_nbits`/
`count_nbits`, `line_trace` locals):

```python
# Good: aligned '//=' connections
for i in range( s.num_inports ):
  s.recv[i]             //= s.input_units[i].recv
  s.input_units[i].send //= s.route_units[i].recv
  s.pos                 //= s.route_units[i].pos

# Good: aligned '<<=' reset and '@=' combinational assignments
@update_ff
def up_reg():
  if s.reset:
    s.head  <<= 0
    s.tail  <<= 0
    s.count <<= 0

@update
def up_give_rdy_hold():
  for i in range( s.num_outports ):
    s.send[i].val @= ( i == s.out_dir ) & s.recv.val
    s.hold[i]     @= ( i == s.out_dir ) & ( s.state == s.STATE_BODY )

# Good: aligned '=' for both local variables and s.<attr> declarations
dir_nbits = 1 if num_outports == 1 else clog2( num_outports )
DirT      = mk_bits( dir_nbits )
BitsN     = mk_bits( num_outports )

s.num_inports  = num_inports
s.num_outports = num_outports
s.sel_width    = clog2( num_inports )

# Good: aligned '=' across multiline component comprehensions (Router.py)
s.input_units  = [ InputUnitType( PacketType )
                   for _ in range( s.num_inports ) ]
s.route_units  = [ RouteUnitType( PacketType, PositionType, s.num_outports )
                   for _ in range( s.num_inports ) ]
s.switch_units = [ SwitchUnitType( PacketType, s.num_inports )
                   for _ in range( s.num_outports ) ]
s.output_units = [ OutputUnitType( PacketType )
                   for _ in range( s.num_outports ) ]

# Bad: jagged consecutive connections and declarations
for i in range( s.num_inports ):
  s.recv[i] //= s.input_units[i].recv
  s.input_units[i].send //= s.route_units[i].recv
  s.pos //= s.route_units[i].pos

ncols = 4
nrows = 4
ntiles = ncols * nrows
```

### 4.2 RHS Signal, Port, and Expression Alignment

Align corresponding tokens on the right-hand side across parallel lines—
port/component opening parentheses, parallel arguments, closing parentheses
of symmetric comprehensions/calls, slice bounds, and port tables:

```python
# Good: aligned InPort / OutPort '(' and symmetric closing ')'
s.en     = InPort ()
s.reqs   = InPort ( Type )
s.grants = OutPort( Type )

s.pos  = InPort( PositionType )
s.recv = [ RecvIfcRTL( PacketType ) for _ in range( s.num_inports  ) ]
s.send = [ SendIfcRTL( PacketType ) for _ in range( s.num_outports ) ]

# Good: aligned call parens, arguments, and closing ')'
addr_nbits  = clog2( num_entries   )
count_nbits = clog2( num_entries+1 )

NetReq  = mk_req_msg ( Req,  num_responders )
NetResp = mk_resp_msg( Resp, num_requesters )

s.req_net  = XbarRTL( NetReq,  num_requesters, num_responders )
s.resp_net = XbarRTL( NetResp, num_responders, num_requesters )

s.ctrl  = NormalQueueCtrlRTL ( num_entries )
s.dpath = NormalQueueDpathRTL( EntryType, num_entries )

# Good: aligned slice indices and connection tables
s.reqs_int[    0:nreqs  ] @= s.reqs
s.reqs_int[nreqs:nreqsX2] @= s.reqs

for i in range( num_requesters ):
  s.req_adapter[i].minion      //= s.minion[i]
  s.req_adapter[i].master.req  //= s.req_net.recv[i]
  s.req_adapter[i].master.resp //= s.resp_net.send[i]

# Bad: misaligned parallel constructor arguments and port calls
s.en = InPort()
s.reqs = InPort( Type )
s.grants = OutPort( Type )
s.ctrl = NormalQueueCtrlRTL( num_entries )
s.dpath = NormalQueueDpathRTL( EntryType, num_entries )
```

### 4.3 `if` / `elif` / `else` Alignment

When parallel `if` / `elif` / `else` branches test symmetric conditions or
perform single-line `@=` / `<<=` / `return` actions, align `if` with `elif`
(`if   ...`), comparison operators, and the inline assignment column:

```python
# Good: aligned if / elif / else conditions and inline '@=' / '<<=' bodies
if   ( s.pos.pos_x <  s.header.dst_x ): s.out_dir @= EAST
elif ( s.pos.pos_x >  s.header.dst_x ): s.out_dir @= WEST
elif ( s.pos.pos_y <  s.header.dst_y ): s.out_dir @= NORTH
elif ( s.pos.pos_y >  s.header.dst_y ): s.out_dir @= SOUTH
else:                                   s.out_dir @= SELF

if   s.reset:               s.full <<= Bits1(0)
elif s.full_next_cycle:     s.full <<= Bits1(1)
elif ( s.do_deq & s.full ): s.full <<= Bits1(0)
else:                       s.full <<= s.full

# Good: aligned truth-table checks (valrdy_to_str)
if     val and not rdy: return "#".ljust( trace_len )
if not val and     rdy: return " ".ljust( trace_len )
if not val and not rdy: return ".".ljust( trace_len )

# Bad: jagged inline branch assignments
if s.reset: s.full <<= Bits1(0)
elif s.full_next_cycle: s.full <<= Bits1(1)
elif ( s.do_deq & s.full ): s.full <<= Bits1(0)
else: s.full <<= s.full
```

### 4.4 Multi-Line Combinational & Boolean Expressions

When a combinational boolean expression or chained conditional spans
multiple lines, align parallel signal terms and operators vertically so
each row's structure can be compared at a glance:

```python
# Good: aligned parallel boolean terms
s.ostall_hazard_D @= (
  s.ostall_ld_X_rs1_D   | s.ostall_ld_X_rs2_D   |
  s.ostall_xcel_X_rs1_D | s.ostall_xcel_X_rs2_D
)

# Good: aligned chained ternary expressions (line_trace)
dir_ch = 'n' if s.out_dir == NORTH else \
         's' if s.out_dir == SOUTH else \
         'w' if s.out_dir == WEST  else \
         'e' if s.out_dir == EAST  else \
         'S' if s.out_dir == SELF  else \
         '?'

# Bad: ragged multi-line boolean terms
s.ostall_hazard_D @= (
  s.ostall_ld_X_rs1_D | s.ostall_ld_X_rs2_D |
  s.ostall_xcel_X_rs1_D | s.ostall_xcel_X_rs2_D
)
```

### 4.5 `@bitstruct` Fields, Multiline `def` Defaults, and Test Tables

Align type-annotation colons in `@bitstruct` definitions, keyword default
`=` in multiline `def construct(...)` parameter blocks, and columns in
`mk_test_case_table` / `TestVectorSimulator` tables:

```python
# Good: aligned '@bitstruct' colons (and matching closing ')' if desired)
@bitstruct
class TestHeader:
  opaque : Bits8
  src_x  : Bits4
  src_y  : Bits4
  dst_x  : Bits4
  dst_y  : Bits4
  plen   : Bits8

# Good: aligned '=' in multiline def construct(...)
def construct( s,
  PacketType, PositionType, k_ary, n_fly,
  InputUnitType  = InputUnitRTL,
  RouteUnitType  = DTRBflyRouteUnitRTL,
  SwitchUnitType = SwitchUnitRTL,
  OutputUnitType = OutputUnitRTL,
):

# Good: aligned mk_test_case_table columns
test_case_table = mk_test_case_table([
  (                'msg_func        ncols  nrows' ),
  [ 'basic',        basic_pkts,     2,     2      ],
  [ 'basic4x4',     basic_pkts,     4,     4      ],
  [ 'neighbor2x2',  neighbor_pkts,  2,     2      ],
])

# Good: aligned TestVectorSimulator columns
run_test( RoundRobinArbiter(4), [
  # reqs     grants
  [ 0b0000,  0b0000 ],
  [ 0b0001,  0b0001 ],
  [ 0b1111,  0b0001 ],
])

# Bad: unaligned '@bitstruct' colons and multiline def defaults
@bitstruct
class TestHeader:
  opaque: Bits8
  src_x: Bits4
  dst_x: Bits4

def construct( s,
  PacketType,
  InputUnitType=InputUnitRTL,
  RouteUnitType=DTRBflyRouteUnitRTL,
):
```

### 4.6 Pragmatic Alignment Boundaries

Vertical alignment is meant to improve scannability—not to create absurd
whitespace or line-length violations:

- **Do not force alignment across wildly disparate LHS lengths** (e.g., a
  short `s.x` directly above a 30-char `s.routers[y*ncols+x].pos.pos_x`);
  insert a blank line to separate unrelated groups instead.
- **Do not pad lines past the 79/88-column limit** just to align a single
  outlier; group or wrap the long line cleanly instead.
- **Respect blank lines and comments** as natural alignment-group
  boundaries: statements in separate groups do not need to share the same
  operator column.

---

## 5. Naming & `s` vs `self`

- **`s` parameter**: Every method (`construct`, `line_trace`, `done`, helpers)
  in any `Component` subclass MUST use `s` — never `self` (276/276 in
  `pymtl3-net`). Prefer `s` in `@bitstruct` methods and pytest test classes too.
- **Types & classes**: `CamelCase` (`MeshRouterMflitRTL`, `PacketType`,
  `PositionType`, `InputUnitType`, `QueueType`, `PhitType`).
- **Instances, ports, wires, functions**: `snake_case` (`input_units`,
  `num_inports`, `up_ru_routing`, `mk_pkt`).
- **Model level suffixes**: `*RTL`, `*CL`, `*FL`; unit tests end in `*_test.py`.
- **Update block prefixes**: `up_*` (preferred in `pymtl3-net`), `comb_*`, or
  `ff_*`.
- **Shorthand binding idiom**: `s.rf = m = RegisterFile( EntryType, num_entries )`
  followed by aligned `m.<port> //= ...` connections.

---

## 6. Import Ordering & Modern PyMTL3 APIs

Group top-level imports in this order, separated by blank lines:

1. Python standard library (`os`, `sys`, `copy`, `math`, `collections`, ...)
2. Third-party libraries (`pytest`, `hypothesis`, ...)
3. `pymtl3` (`from pymtl3 import *`, `from pymtl3.stdlib.stream...`, ...)
4. `pymtl3_net` absolute imports
5. Relative package imports (`from .directions import *`, `from ..Foo import Foo`)

```python
# Good
import os

import pytest
import hypothesis
from hypothesis import strategies as st

from pymtl3 import *
from pymtl3.stdlib.stream.ifcs import RecvIfcRTL, SendIfcRTL
from pymtl3.stdlib.stream.queues import NormalQueueRTL
from pymtl3.stdlib.test_utils import mk_test_case_table

from pymtl3_net.ocnlib.utils import run_sim

from .directions import *
from .MeshRouterRTL import MeshRouterRTL

# Bad (legacy en/rdy imports; pymtl3_net before pymtl3)
from pymtl3_net.router.Router import Router
from pymtl3 import *
from pymtl3.stdlib.ifcs import RecvIfcRTL, SendIfcRTL
from pymtl3.stdlib.queues import NormalQueueRTL
```

**Modern Stream API rule**: For RTL components and RTL tests, always import:
- `RecvIfcRTL`, `SendIfcRTL`, `MasterIfcRTL`, `MinionIfcRTL` from
  `pymtl3.stdlib.stream.ifcs`
- `NormalQueueRTL`, `PipeQueueRTL`, `BypassQueueRTL` from
  `pymtl3.stdlib.stream.queues`
- `SourceRTL`, `SinkRTL` from `pymtl3.stdlib.stream`

(CL queues such as `NormalQueueCL` / `BypassQueueCL` still live in
`pymtl3.stdlib.queues`.)

---

## 7. PyMTL3 RTL & Test Idioms

### RTL Components

- Decorators: always `@update` and `@update_ff` — NEVER legacy `@s.update` or
  `@s.update_ff`.
- Boolean logic in translatable RTL `@update` / `@update_ff`: always use bitwise
  `&`, `|`, `~` — NEVER Python `and`, `or`, `not` (which fail or misbehave
  during SystemVerilog translation).

```python
# Good (translatable RTL)
@update
def up_ru_routing():
  if ( s.pos.pos_x == s.recv.msg.dst_x ) & ( s.pos.pos_y == s.recv.msg.dst_y ):
    s.out_dir @= SELF

# Bad (breaks Verilog translation)
@s.update
def up_ru_routing():
  if ( s.pos.pos_x == s.recv.msg.dst_x ) and ( s.pos.pos_y == s.recv.msg.dst_y ):
    s.out_dir @= SELF
```

- Sequential reset: explicitly handle `if s.reset:` inside `@update_ff` blocks
  that hold control/counter state so Verilog `--test-verilog=zeros|ones`
  passes cleanly without X-propagation.
- Always provide `def line_trace( s ):` returning a compact human-readable
  summary (typically `f"{s.recv}({state}){s.send}"`).

### Pytest RTL Tests

- Structure test files with 74-column `#---` sections:
  1. `@bitstruct` message/header types (if needed)
  2. `TestHarness( Component )` with `construct`, `done`, `line_trace`
  3. Message/packet helper functions
  4. `test_case_table = mk_test_case_table([...])`
  5. `@pytest.mark.parametrize( **test_case_table )` driver accepting
     `( test_params, cmdline_opts )` and calling `run_sim( th, cmdline_opts )`
- Always wire `cmdline_opts` through RTL test functions (or
  `@pytest.mark.usefixtures("cmdline_opts")` on test classes) so Verilator
  translation tests (`--test-verilog=zeros|ones`) and waveform dumping
  (`--dump-vcd`) work seamlessly.
