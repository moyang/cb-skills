"""
==========================================================================
ex1_arbiter_rtl.py
==========================================================================
Canonical PyMTL3 RTL example demonstrating Batten / Cornell BRG coding
style: 2-space indentation, 74-column 4-tier comment banners, aligned
ports and combinational logic, and bitwise RTL expressions.

Author : yo96
  Date : Dec 10, 2026
"""

from pymtl3 import *
from pymtl3.stdlib.basic_rtl import RegEnRst

#-------------------------------------------------------------------------
# RoundRobinArbiterRTL
#-------------------------------------------------------------------------
# Parameterizable round-robin arbiter using the double-width subtraction
# kill-chain idiom.

class RoundRobinArbiterRTL( Component ):

  #-----------------------------------------------------------------------
  # Construct
  #-----------------------------------------------------------------------

  def construct( s, nreqs=4 ):

    # Local parameters
    ReqType = mk_bits( nreqs   )
    DblType = mk_bits( nreqs*2 )

    # Interface
    s.en     = InPort ()           # Advance priority pointer
    s.reqs   = InPort ( ReqType )  # Input request vector
    s.grants = OutPort( ReqType )  # One-hot grant vector

    # Subcomponents
    s.priority = RegEnRst( ReqType, reset_value=1 )

    # Internal wires
    s.dbl_reqs   = Wire( DblType )
    s.dbl_grants = Wire( DblType )

    # Connections
    s.priority.en //= s.en

    # Combinational grant logic
    @update
    def up_grants():
      s.dbl_reqs   @= concat( s.reqs, s.reqs )
      s.dbl_grants @= s.dbl_reqs & ~(
        s.dbl_reqs - zext( s.priority.out, DblType )
      )
      s.grants     @= s.dbl_grants[0:nreqs] | s.dbl_grants[nreqs:nreqs*2]

    # Next priority pointer (rotate left by 1)
    @update
    def up_priority_next():
      if s.grants != 0:
        s.priority.in_ @= concat(
          s.grants[0:nreqs-1], s.grants[nreqs-1:nreqs]
        )
      else:
        s.priority.in_ @= s.priority.out

  #-----------------------------------------------------------------------
  # Line Trace
  #-----------------------------------------------------------------------

  def line_trace( s ):
    return f"{s.reqs}->{s.grants}"
