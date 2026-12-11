#!/usr/bin/env python3
"""
=========================================================================
check_style.py
=========================================================================
Unified multi-language dispatcher for Batten / Cornell BRG style auditing.
Routes Python (.py) files to check_python_style.py and Rust (.rs) files
to check_rust_style.py, supporting both explicit paths and --git-diff.

Uses Python 3 standard library only (Python 3.8+).

Author : yo96
  Date : Dec 10, 2026
"""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys
from typing import List, Optional, Sequence

SCRIPT_DIR = Path( __file__ ).resolve().parent
if str( SCRIPT_DIR ) not in sys.path:
  sys.path.insert( 0, str( SCRIPT_DIR ) )

import check_python_style as py_chk
import check_rust_style as rs_chk

#-------------------------------------------------------------------------
# CLI Entrypoint
#-------------------------------------------------------------------------

def main( argv: Optional[Sequence[str]] = None ) -> int:
  parser = argparse.ArgumentParser(
    description="Audit Python/PyMTL3 and Rust files against Batten / BRG style."
  )
  parser.add_argument(
    "paths", nargs="*",
    help="Files or directories to check (omitted with --git-diff)."
  )
  parser.add_argument(
    "--repo", default=".",
    help="Git repository root for --git-diff (default: current directory)."
  )
  parser.add_argument(
    "--git-diff", dest="git_diff", default=None,
    help="Git diff range (e.g. 'main..HEAD', 'HEAD~1..HEAD', or 'staged')."
  )
  parser.add_argument(
    "--changed-only", action="store_true",
    help="With --git-diff, report only findings on added/modified lines."
  )
  parser.add_argument(
    "--rust-mode", choices=[ "classic", "rustfmt" ], default="classic",
    help="Rust paren-spacing mode (default: classic)."
  )
  parser.add_argument(
    "--severity", choices=[ "all", "error", "warn" ], default="all",
    help="Severity filter (default: all)."
  )
  parser.add_argument(
    "--ignore", default="",
    help="Comma-separated rule codes to ignore (e.g. 'W002,W006')."
  )
  parser.add_argument(
    "--strict", action="store_true",
    help="Exit with code 1 if any warnings are reported."
  )
  parser.add_argument(
    "--format", choices=[ "text", "json" ], default="text",
    help="Output format (default: text)."
  )

  args = parser.parse_args( argv )
  if not args.paths and not args.git_diff:
    parser.error( "Provide one or more paths or --git-diff <range>." )

  common_flags: List[str] = [ "--severity", args.severity ]
  if args.ignore:
    common_flags += [ "--ignore", args.ignore ]
  if args.strict:
    common_flags.append( "--strict" )
  if args.git_diff:
    common_flags += [ "--repo", args.repo, "--git-diff", args.git_diff ]
    if args.changed_only:
      common_flags.append( "--changed-only" )

  py_paths: List[str] = []
  rs_paths: List[str] = []
  if not args.git_diff:
    for raw in args.paths:
      p = Path( raw )
      if p.is_dir():
        py_paths.append( raw )
        rs_paths.append( raw )
      elif p.suffix == ".rs":
        rs_paths.append( raw )
      else:
        py_paths.append( raw )

  run_py = bool( args.git_diff or py_paths )
  run_rs = bool( args.git_diff or rs_paths )

  if args.format == "json":
    import io
    from contextlib import redirect_stdout

    combined = []
    rc       = 0
    if run_py:
      buf = io.StringIO()
      with redirect_stdout( buf ):
        rc |= py_chk.main( py_paths + common_flags + [ "--format", "json" ] )
      combined.extend( json.loads( buf.getvalue() or "[]" ) )
    if run_rs:
      buf = io.StringIO()
      with redirect_stdout( buf ):
        rc |= rs_chk.main(
          rs_paths + common_flags + [ "--mode", args.rust_mode, "--format", "json" ]
        )
      combined.extend( json.loads( buf.getvalue() or "[]" ) )
    print( json.dumps( combined, indent=2 ) )
    return 1 if rc != 0 else 0

  rc = 0
  if run_py:
    rc |= py_chk.main( py_paths + common_flags )
  if run_rs:
    rc |= rs_chk.main( rs_paths + common_flags + [ "--mode", args.rust_mode ] )
  return 1 if rc != 0 else 0

if __name__ == "__main__":
  sys.exit( main() )
