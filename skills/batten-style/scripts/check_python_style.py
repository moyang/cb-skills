#!/usr/bin/env python3
"""
==========================================================================
check_python_style.py
==========================================================================
Standalone Python 3 style checker for Christopher Batten (cbatten) /
Cornell BRG PyMTL3 coding conventions.

Supports explicit files/directories as well as --git-diff <range> (e.g.
--git-diff master..HEAD), distinguishing findings on changed lines from
preexisting issues in modified files.

Uses Python 3 standard library only (Python 3.8+).

Author : Antigravity (style-skill-dev)
  Date : Dec 4, 2026
"""

from __future__ import annotations

import argparse
import ast
from dataclasses import dataclass, asdict
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tokenize
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

#-------------------------------------------------------------------------
# Constants & Rule Configuration
#-------------------------------------------------------------------------

SKIP_DIRS = {
  ".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".tox",
  "venv", ".venv", "build", "dist", "node_modules",
}

DIVIDER_COL = 74
DOC_EQ_VALID_WIDTHS = { 73, 74 }
SOFT_LINE_LIMIT = 79
HARD_LINE_LIMIT = 88

# Calibrated list of PyMTL3 & common Python calls that follow cbatten
# inner-space convention: Func( arg ) rather than Func(arg).
SPACED_CALL_NAMES = {
  "RecvIfcRTL", "SendIfcRTL", "MasterIfcRTL", "MinionIfcRTL",
  "CalleeIfcRTL", "CallerIfcRTL", "CalleeIfcCL", "CallerIfcCL",
  "CreditRecvIfcRTL", "CreditSendIfcRTL",
  "InPort", "OutPort", "Wire",
  "range", "len", "mk_bits", "clog2",
  "NormalQueueRTL", "PipeQueueRTL", "BypassQueueRTL",
  "NormalQueue1EntryRTL", "PipeQueue1EntryRTL", "BypassQueue1EntryRTL",
  "ChannelRTL", "BidirectionalChannelRTL",
  "SourceRTL", "SinkRTL",
  "Mux", "Encoder", "RoundRobinArbiter", "RoundRobinArbiterEn",
  "Reg", "RegEn", "RegRst", "RegEnRst",
  "GrantHoldArbiter", "Counter",
  "SerializerRTL", "DeserializerRTL",
  "TestHarness", "run_sim", "run_test_vector_sim",
}

def _is_spaced_call_name( name: str ) -> bool:
  if name in SPACED_CALL_NAMES:
    return True
  return name.endswith( ( "RTL", "Ifc", "IfcRTL", "IfcCL", "IfcFL" ) )

# Known standalone subsection header titles inside construct() / functions
SECTION_COMMENT_TITLES = {
  "interface", "interfaces",
  "component", "components", "subcomponents",
  "local parameter", "local parameters", "local param", "local params",
  "constant", "constants", "parameter", "parameters",
  "connection", "connections",
  "logic", "combinational logic", "sequential logic",
  "wires", "wire", "registers", "register",
  "line trace", "state encoding", "routing logic", "data",
}

# Legacy RTL symbols that should come from pymtl3.stdlib.stream.* instead
LEGACY_IFCS_RTL_SYMBOLS = {
  "RecvIfcRTL", "SendIfcRTL", "GetIfcRTL", "GiveIfcRTL",
  "MasterIfcRTL", "MinionIfcRTL", "EnRdyIfcRTL",
  "RecvRTL2SendCL", "RecvCL2SendRTL",
  "SendRTL2RecvCL", "SendCL2RecvRTL",
  "*",
}

LEGACY_QUEUES_RTL_SUFFIXES = ( "RTL", )
LEGACY_QUEUES_RTL_SYMBOLS = { "EnqIfcRTL", "DeqIfcRTL", "*" }

# Fallback stdlib module list for Python < 3.10
_FALLBACK_STDLIB = {
  "abc", "argparse", "array", "ast", "asyncio", "atexit", "base64",
  "bisect", "builtins", "calendar", "cmath", "cmd", "code", "codecs",
  "collections", "colorsys", "concurrent", "configparser", "contextlib",
  "contextvars", "copy", "copyreg", "cProfile", "csv", "ctypes", "curses",
  "dataclasses", "datetime", "decimal", "difflib", "dis", "doctest",
  "email", "enum", "errno", "faulthandler", "fcntl", "filecmp",
  "fileinput", "fnmatch", "fractions", "ftplib", "functools", "gc",
  "getopt", "getpass", "gettext", "glob", "gzip", "hashlib", "heapq",
  "hmac", "html", "http", "imaplib", "importlib", "inspect", "io",
  "ipaddress", "itertools", "json", "keyword", "linecache", "locale",
  "logging", "lzma", "mailbox", "math", "mimetypes", "mmap", "modulefinder",
  "multiprocessing", "netrc", "numbers", "operator", "optparse", "os",
  "pathlib", "pdb", "pickle", "pkgutil", "platform", "plistlib", "poplib",
  "posix", "posixpath", "pprint", "profile", "pstats", "pty", "pwd",
  "queue", "quopri", "random", "re", "readline", "reprlib", "resource",
  "rlcompleter", "runpy", "sched", "secrets", "select", "selectors",
  "shelve", "shlex", "shutil", "signal", "site", "smtplib", "socket",
  "socketserver", "sqlite3", "ssl", "stat", "statistics", "string",
  "stringprep", "struct", "subprocess", "sys", "sysconfig", "tarfile",
  "tempfile", "termios", "textwrap", "threading", "time", "timeit",
  "token", "tokenize", "trace", "traceback", "tracemalloc", "tty",
  "turtle", "types", "typing", "unicodedata", "unittest", "urllib",
  "uuid", "venv", "warnings", "wave", "weakref", "webbrowser", "xml",
  "xmlrpc", "zipfile", "zipimport", "zlib", "__future__",
}
STDLIB_MODULES: Set[str] = set(
  getattr( sys, "stdlib_module_names", _FALLBACK_STDLIB )
) | _FALLBACK_STDLIB

#-------------------------------------------------------------------------
# Data Structures
#-------------------------------------------------------------------------

@dataclass
class Finding:
  file: str
  line: int
  col: int
  severity: str  # "ERROR" or "WARN"
  code: str
  message: str
  changed: Optional[bool] = None  # None when not in --git-diff mode

#-------------------------------------------------------------------------
# File Discovery & Git Diff Parsing
#-------------------------------------------------------------------------

def is_python_file( path: Path ) -> bool:
  if not path.is_file():
    return False
  if path.suffix == ".py":
    return True
  try:
    with path.open( "rb" ) as f:
      first_line = f.readline( 128 )
    return first_line.startswith( b"#!" ) and b"python" in first_line.lower()
  except OSError:
    return False


def collect_paths( raw_paths: Sequence[str] ) -> List[Path]:
  found: List[Path] = []
  seen: Set[Path] = set()
  for raw in raw_paths:
    p = Path( raw ).resolve()
    if p.is_file():
      if is_python_file( p ) and p not in seen:
        seen.add( p )
        found.append( p )
    elif p.is_dir():
      for dirpath, dirnames, filenames in os.walk( p ):
        dirnames[:] = sorted(
          d for d in dirnames
          if d not in SKIP_DIRS and not d.endswith( ".egg-info" )
        )
        for fn in sorted( filenames ):
          fp = ( Path( dirpath ) / fn ).resolve()
          if is_python_file( fp ) and fp not in seen:
            seen.add( fp )
            found.append( fp )
    else:
      print( f"Warning: path not found: {raw}", file=sys.stderr )
  return found


def parse_git_diff(
  repo: Path,
  diff_range: str,
) -> Tuple[Dict[Path, Set[int]], Set[Path]]:
  """Return ({abs_path: changed_line_numbers}, newly_added_abs_paths)."""
  repo = repo.resolve()
  base_cmd = [ "git", "-C", str( repo ), "diff", "--unified=0", "--no-color" ]
  if diff_range == "staged":
    diff_cmd  = base_cmd + [ "--cached", "--diff-filter=ACMR" ]
    added_cmd = [ "git", "-C", str( repo ), "diff", "--cached",
                  "--diff-filter=A", "--name-only" ]
  else:
    diff_cmd  = base_cmd + [ "--diff-filter=ACMR", diff_range ]
    added_cmd = [ "git", "-C", str( repo ), "diff",
                  "--diff-filter=A", "--name-only", diff_range ]

  diff_out = subprocess.check_output( diff_cmd, text=True, errors="replace" )
  added_out = subprocess.check_output( added_cmd, text=True, errors="replace" )
  added_files = {
    ( repo / rel.strip() ).resolve()
    for rel in added_out.splitlines()
    if rel.strip()
  }

  changed: Dict[Path, Set[int]] = {}
  cur_path: Optional[Path] = None
  hunk_re = re.compile( r'^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@' )

  for ln in diff_out.splitlines():
    if ln.startswith( "+++ b/" ):
      rel = ln[6:]
      abs_p = ( repo / rel ).resolve()
      if is_python_file( abs_p ):
        cur_path = abs_p
        changed.setdefault( cur_path, set() )
      else:
        cur_path = None
    elif ln.startswith( "+++ /dev/null" ):
      cur_path = None
    elif cur_path is not None and ln.startswith( "@@" ):
      m = hunk_re.match( ln )
      if m:
        start = int( m.group( 1 ) )
        count = int( m.group( 2 ) ) if m.group( 2 ) is not None else 1
        if count > 0:
          changed[ cur_path ].update( range( start, start + count ) )

  return changed, added_files

#-------------------------------------------------------------------------
# Helper Utilities for AST & Token Analysis
#-------------------------------------------------------------------------

def _dotted_name( node: ast.AST ) -> str:
  if isinstance( node, ast.Name ):
    return node.id
  if isinstance( node, ast.Attribute ):
    parent = _dotted_name( node.value )
    return f"{parent}.{node.attr}" if parent else node.attr
  if isinstance( node, ast.Call ):
    return _dotted_name( node.func )
  return ""


def _is_component_class( node: ast.ClassDef ) -> bool:
  base_names = [ _dotted_name( b ) for b in node.bases ]
  comp_hints = ( "Component", "Model", "Router", "Network", "Channel", "Xbar" )
  if any( any( h in bn for h in comp_hints ) for bn in base_names ):
    return True
  for item in node.body:
    if isinstance( item, ast.FunctionDef ) and item.name == "construct":
      return True
  return False


def _is_non_rtl_file( path: Path ) -> bool:
  name = path.name
  lower = name.lower()
  if lower.endswith( "_test.py" ) or lower.startswith( "test_" ):
    return True
  non_rtl_tokens = (
    "CL.py", "FL.py", "test_srcs.py", "test_sinks.py",
    "net_sinks.py", "stream_sinks.py", "net_srcs.py", "stream_srcs.py",
    "sim_utils.py", "measure_packets.py", "CLNetWrapper.py",
    "SourceRTL.py", "SinkRTL.py",
  )
  return any( name.endswith( tok ) for tok in non_rtl_tokens )


def _is_non_rtl_class( cls_name: str ) -> bool:
  skip_substrings = (
    "CL", "FL", "Source", "Sink", "Src", "Test", "Harness", "Wrapper",
  )
  return any( sub in cls_name for sub in skip_substrings )


def _import_group( node: ast.AST ) -> int:
  if isinstance( node, ast.ImportFrom ) and node.level > 0:
    return 4
  if isinstance( node, ast.Import ):
    mod = node.names[0].name.split( "." )[0]
  elif isinstance( node, ast.ImportFrom ) and node.module:
    mod = node.module.split( "." )[0]
  else:
    return 4

  if mod == "pymtl3":
    return 2
  if mod == "pymtl3_net":
    return 3
  if mod in STDLIB_MODULES:
    return 0
  return 1


def _collect_table_line_ranges( tree: Optional[ast.AST] ) -> Set[int]:
  """Lines inside mk_test_case_table / run_test_vector_sim / TestVectorSimulator."""
  table_lines: Set[int] = set()
  if tree is None:
    return table_lines
  table_fns = {
    "mk_test_case_table", "run_test_vector_sim", "TestVectorSimulator",
  }
  for node in ast.walk( tree ):
    if isinstance( node, ast.Call ):
      name = _dotted_name( node.func ).split( "." )[-1]
      if (
        name in table_fns
        and hasattr( node, "lineno" )
        and hasattr( node, "end_lineno" )
        and node.end_lineno
      ):
        table_lines.update( range( node.lineno, node.end_lineno + 1 ) )
  return table_lines


#-------------------------------------------------------------------------
# Per-File Style Checker
#-------------------------------------------------------------------------

def check_file(
  path: Path,
  display_name: str,
) -> List[Finding]:
  findings: List[Finding] = []
  try:
    raw_bytes = path.read_bytes()
  except OSError as exc:
    findings.append( Finding(
      display_name, 1, 1, "ERROR", "E000", f"Cannot read file: {exc}"
    ) )
    return findings

  if not raw_bytes:
    return findings

  raw_text = raw_bytes.decode( "utf-8", errors="replace" )

  # E003 (CRLF)
  if "\r\n" in raw_text:
    first_crlf = raw_text.find( "\r\n" )
    lineno = raw_text.count( "\n", 0, first_crlf ) + 1
    findings.append( Finding(
      display_name, lineno, 1, "ERROR", "E003",
      "CRLF line ending detected; use Unix LF"
    ) )

  norm_text = raw_text.replace( "\r\n", "\n" )
  lines = norm_text.split( "\n" )
  has_eof_nl = norm_text.endswith( "\n" )
  if has_eof_nl:
    lines = lines[:-1]

  # E004 (Missing EOF newline)
  if not has_eof_nl:
    findings.append( Finding(
      display_name, len( lines ), len( lines[-1] ) + 1, "ERROR", "E004",
      "Missing trailing newline at end of file"
    ) )

  # Parse AST (best-effort)
  tree: Optional[ast.AST] = None
  try:
    tree = ast.parse( norm_text, filename=display_name )
  except SyntaxError as exc:
    findings.append( Finding(
      display_name, exc.lineno or 1, exc.offset or 1, "ERROR", "E000",
      f"SyntaxError: {exc.msg}"
    ) )

  # Tokenize (best-effort)
  tokens: List[tokenize.TokenInfo] = []
  string_span_lines: Set[int] = set()
  string_only_lines: Set[int] = set()
  module_doc_lines: Set[int] = set()
  try:
    tokens = list( tokenize.generate_tokens( io.StringIO( norm_text ).readline ) )
  except ( tokenize.TokenError, IndentationError ):
    tokens = []

  # Identify string-literal spans and leading module docstring lines
  first_code_seen = False
  for tok in tokens:
    if tok.type == tokenize.STRING:
      s_line, _ = tok.start
      e_line, _ = tok.end
      if e_line > s_line:
        string_span_lines.update( range( s_line, e_line + 1 ) )
      if not first_code_seen and s_line <= 3:
        module_doc_lines.update( range( s_line, e_line + 1 ) )
      # Check if line is solely a string literal (e.g. long message / format string)
      if s_line == e_line:
        stripped = lines[ s_line - 1 ].strip()
        if stripped.startswith( ( "'", '"', "f'", 'f"', "r'", 'r"', "b'", 'b"' ) ):
          string_only_lines.add( s_line )
      first_code_seen = True
    elif tok.type not in (
      tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE,
      tokenize.ENCODING, tokenize.ENDMARKER,
    ):
      first_code_seen = True

  table_lines = _collect_table_line_ranges( tree )

  # 1. Raw line-by-line checks: tabs, trailing ws, dividers, line lengths, comments
  _check_lines(
    lines, display_name, string_span_lines, string_only_lines,
    module_doc_lines, table_lines, tree, tokens, findings,
  )

  # 2. Token-based checks: indentation (E002), paren/bracket spacing (W003, W004),
  #    comment spacing & inline comment alignment (W011)
  if tokens:
    _check_tokens( tokens, lines, display_name, string_span_lines, table_lines, findings )

  # 3. Consecutive operator, variable, @bitstruct, and multiline def alignment (W006)
  _check_alignment(
    lines, display_name, string_span_lines, table_lines, tree, findings,
  )

  # 4. AST checks (E005, E006, E007, E008, W007, W008, W009, W010, W012)
  if tree is not None:
    _check_ast( tree, path, lines, module_doc_lines, display_name, findings )

  findings.sort( key=lambda f: ( f.line, f.col, f.severity, f.code ) )
  return findings


def _collect_construct_block_lines(
  tree: Optional[ast.AST],
) -> Dict[int, int]:
  """Map line numbers in Component.construct() (outside nested defs) to def indent."""
  result: Dict[int, int] = {}
  if tree is None:
    return result

  for node in ast.walk( tree ):
    if not isinstance( node, ast.ClassDef ) or not _is_component_class( node ):
      continue
    for item in node.body:
      if isinstance( item, ast.FunctionDef ) and item.name == "construct":
        end_ln = item.end_lineno or item.lineno
        nested_lines: Set[int] = set()
        for sub in ast.walk( item ):
          if sub is item:
            continue
          if isinstance( sub, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
            sub_start = sub.lineno
            for dec in sub.decorator_list:
              if hasattr( dec, "lineno" ) and dec.lineno < sub_start:
                sub_start = dec.lineno
            sub_end = sub.end_lineno or sub.lineno
            nested_lines.update( range( sub_start, sub_end + 1 ) )
        for ln_no in range( item.lineno + 1, end_ln + 1 ):
          if ln_no not in nested_lines:
            result[ ln_no ] = item.col_offset
  return result


def _collect_bracket_depth_per_line(
  tokens: List[tokenize.TokenInfo],
  num_lines: int,
) -> List[int]:
  """Return 1-indexed list of bracket nesting depth at start of each line."""
  depths = [ 0 ] * ( num_lines + 2 )
  if not tokens:
    return depths
  cur_depth = 0
  cur_line = 1
  for tok in tokens:
    t_line = tok.start[0]
    while cur_line <= t_line and cur_line <= num_lines:
      depths[ cur_line ] = cur_depth
      cur_line += 1
    if tok.type == tokenize.OP:
      if tok.string in ( "(", "[", "{" ):
        cur_depth += 1
      elif tok.string in ( ")", "]", "}" ):
        if cur_depth > 0:
          cur_depth -= 1
  while cur_line <= num_lines:
    depths[ cur_line ] = cur_depth
    cur_line += 1
  return depths


def _is_diagram_or_special_comment( stripped: str ) -> bool:
  """Return True if a standalone '#' comment is a diagram, URL, directive, or tutorial marker."""
  low = stripped.lower()
  if (
    "http://" in stripped
    or "https://" in stripped
    or "'''" in stripped
    or stripped.startswith( "#!" )
    or "noqa" in low
    or "type:" in low
    or "pragma:" in low
    or "pylint:" in low
    or "fmt:" in low
  ):
    return True
  # ASCII diagrams, tables, boxes, arrows, bitfield charts
  single_pipes = len( re.findall( r'(?<!\|)\|(?!\|)', stripped ) )
  if (
    "+---" in stripped
    or "---+" in stripped
    or "--->" in stripped
    or "<---" in stripped
    or "===>" in stripped
    or "<===" in stripped
    or single_pipes >= 2
    or "----" in stripped
    or "====" in stripped
  ):
    return True
  return False


def _check_lines(
  lines: List[str],
  display_name: str,
  string_span_lines: Set[int],
  string_only_lines: Set[int],
  module_doc_lines: Set[int],
  table_lines: Set[int],
  tree: Optional[ast.AST],
  tokens: List[tokenize.TokenInfo],
  findings: List[Finding],
) -> None:
  eq_comment_re   = re.compile( r'^(\s*)#(={20,})\s*$' )
  dash_comment_re = re.compile( r'^(\s*)#(-{20,})\s*$' )
  bad_div_re      = re.compile( r'^(\s*)#([*~+])\2{19,}\s*$' )
  doc_eq_re       = re.compile( r'^(={20,})\s*$' )
  sec_comment_re  = re.compile( r'^(\s+)#\s*([A-Za-z][A-Za-z0-9 /_-]{1,35})\s*$' )
  note_tag_re     = re.compile( r'^#\s*(?:TODO|FIXME|NOTE|XXX|HACK)\b', re.IGNORECASE )

  construct_block_lines = _collect_construct_block_lines( tree )
  line_depths           = _collect_bracket_depth_per_line( tokens, len( lines ) )
  w011_long_lines: Set[int] = set()

  for idx, ln in enumerate( lines, start=1 ):
    # E001: Tabs
    if "\t" in ln and idx not in string_span_lines:
      col = ln.index( "\t" ) + 1
      findings.append( Finding(
        display_name, idx, col, "ERROR", "E001",
        "Tab character used; use 2-space indentation"
      ) )

    # E003: Trailing whitespace
    stripped_right = ln.rstrip( " \t" )
    if len( stripped_right ) != len( ln ):
      findings.append( Finding(
        display_name, idx, len( stripped_right ) + 1, "ERROR", "E003",
        "Trailing whitespace"
      ) )

    # E009: Malformed divider width or non-standard decorative divider bars
    is_divider = False
    m_eq = eq_comment_re.match( stripped_right )
    if m_eq and idx not in string_span_lines:
      is_divider = True
      if len( stripped_right ) != DIVIDER_COL:
        findings.append( Finding(
          display_name, idx, 1, "ERROR", "E009",
          f"Comment banner '#===...' ends at col {len( stripped_right )}; "
          f"expected col {DIVIDER_COL}"
        ) )
    m_dash = dash_comment_re.match( stripped_right )
    if m_dash and idx not in string_span_lines:
      is_divider = True
      if len( stripped_right ) != DIVIDER_COL:
        findings.append( Finding(
          display_name, idx, 1, "ERROR", "E009",
          f"Section divider '#---...' ends at col {len( stripped_right )}; "
          f"expected col {DIVIDER_COL}"
        ) )
    m_bad_div = bad_div_re.match( stripped_right )
    if m_bad_div and idx not in string_span_lines:
      is_divider = True
      ch = m_bad_div.group( 2 )
      findings.append( Finding(
        display_name, idx, 1, "ERROR", "E009",
        f"Non-standard decorative divider '#{ch * 3}...' used; "
        f"use col-{DIVIDER_COL} '#---...' or '#===...'"
      ) )
    if idx in module_doc_lines:
      m_deq = doc_eq_re.match( stripped_right )
      if m_deq and len( stripped_right ) not in DOC_EQ_VALID_WIDTHS:
        findings.append( Finding(
          display_name, idx, 1, "ERROR", "E009",
          f"Header banner '===...' is {len( stripped_right )} chars; "
          f"expected 74 (or 73)"
        ) )

    # W011 (part 2): Standalone prose '#' comment exceeding 74 columns
    stripped_both = stripped_right.lstrip( " " )
    length = len( stripped_right )
    if (
      not is_divider
      and idx not in string_span_lines
      and idx not in table_lines
      and stripped_both.startswith( "#" )
      and length > DIVIDER_COL
      and not _is_diagram_or_special_comment( stripped_both )
    ):
      w011_long_lines.add( idx )
      findings.append( Finding(
        display_name, idx, DIVIDER_COL + 1, "WARN", "W011",
        f"Standalone comment length {length} exceeds {DIVIDER_COL}-column limit"
      ) )

    # W001 / W002: Line length
    if length > SOFT_LINE_LIMIT and idx not in w011_long_lines:
      skip_len = (
        "http://" in stripped_right
        or "https://" in stripped_right
        or "noqa" in stripped_right.lower()
        or idx in table_lines
        or idx in string_only_lines
        or idx in string_span_lines
        or (
          stripped_both.startswith( "#" )
          and _is_diagram_or_special_comment( stripped_both )
        )
      )
      if not skip_len:
        if length > HARD_LINE_LIMIT:
          findings.append( Finding(
            display_name, idx, HARD_LINE_LIMIT + 1, "WARN", "W001",
            f"Line length {length} exceeds hard limit ({HARD_LINE_LIMIT})"
          ) )
        else:
          findings.append( Finding(
            display_name, idx, SOFT_LINE_LIMIT + 1, "WARN", "W002",
            f"Line length {length} exceeds soft limit ({SOFT_LINE_LIMIT}; "
            f"cbatten target is 74)"
          ) )

  # W005: Blank line before standalone block comments in construct() and
  # known subsection headers elsewhere (treating contiguous '#' lines as
  # a single paragraph). A blank line after a block comment is optional.
  def _is_divider_line( s: str ) -> bool:
    return bool(
      eq_comment_re.match( s )
      or dash_comment_re.match( s )
      or bad_div_re.match( s )
    )

  n_lines = len( lines )
  idx = 1
  while idx <= n_lines:
    ln = lines[ idx - 1 ].rstrip( " \t" )
    stripped = ln.lstrip( " " )
    if (
      idx in string_span_lines
      or not stripped.startswith( "#" )
      or _is_divider_line( ln )
    ):
      idx += 1
      continue

    indent = len( ln ) - len( stripped )
    p_start = idx
    p_end   = idx
    while p_end < n_lines:
      nxt_ln = lines[ p_end ].rstrip( " \t" )
      nxt_st = nxt_ln.lstrip( " " )
      nxt_ind = len( nxt_ln ) - len( nxt_st )
      if (
        ( p_end + 1 ) not in string_span_lines
        and nxt_st.startswith( "#" )
        and nxt_ind == indent
        and not _is_divider_line( nxt_ln )
      ):
        p_end += 1
      else:
        break

    first_st = lines[ p_start - 1 ].strip()
    is_special = (
      note_tag_re.match( first_st ) is not None
      or "'''" in first_st
      or first_st.startswith( "#!" )
      or "noqa" in first_st.lower()
      or "type:" in first_st.lower()
      or "pragma:" in first_st.lower()
    )

    in_construct = (
      p_start in construct_block_lines
      and indent > construct_block_lines[ p_start ]
      and line_depths[ p_start ] == 0
      and p_start not in table_lines
    )

    # Outside construct(), still check known standalone subsection headers
    # such as '# Line trace' at class level.
    m_sec = sec_comment_re.match( lines[ p_start - 1 ].rstrip( " \t" ) )
    is_known_sec = (
      p_start == p_end
      and m_sec is not None
      and m_sec.group( 2 ).strip().lower() in SECTION_COMMENT_TITLES
      and line_depths[ p_start ] == 0
    )

    if ( in_construct and not is_special ) or is_known_sec:
      prev_ln = lines[ p_start - 2 ].strip() if p_start >= 2 else ""
      prev_ok = (
        prev_ln == ""
        or prev_ln.endswith( ":" )
        or prev_ln.startswith( "#---" )
        or prev_ln.startswith( "#===" )
      )
      label = first_st if len( first_st ) <= 40 else first_st[:37] + "..."
      if not prev_ok:
        findings.append( Finding(
          display_name, p_start, 1, "WARN", "W005",
          f"Missing blank line before block comment '{label}'"
        ) )

    idx = p_end + 1


def _check_tokens(
  tokens: List[tokenize.TokenInfo],
  lines: List[str],
  display_name: str,
  string_span_lines: Set[int],
  table_lines: Set[int],
  findings: List[Finding],
) -> None:
  # 1. E002: Block indentation delta must be 2 spaces
  indent_stack = [ 0 ]
  for tok in tokens:
    if tok.type == tokenize.INDENT:
      new_ind = len( tok.string.expandtabs( 8 ) )
      delta = new_ind - indent_stack[-1]
      if delta != 2:
        findings.append( Finding(
          display_name, tok.start[0], 1, "ERROR", "E002",
          f"Block indentation increased by {delta} spaces "
          f"(from {indent_stack[-1]} to {new_ind}); expected 2-space indent"
        ) )
      indent_stack.append( new_ind )
    elif tok.type == tokenize.DEDENT:
      if len( indent_stack ) > 1:
        indent_stack.pop()

  # Filter out non-code whitespace/comment tokens for delimiter matching
  code_toks = [
    t for t in tokens
    if t.type not in (
      tokenize.ENCODING, tokenize.ENDMARKER, tokenize.COMMENT,
      tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT,
    )
  ]

  # Build matching delimiter map (index of open -> index of close)
  match_map: Dict[int, int] = {}
  stack: List[int] = []
  for i, tok in enumerate( code_toks ):
    if tok.type == tokenize.OP and tok.string in ( "(", "[", "{" ):
      stack.append( i )
    elif tok.type == tokenize.OP and tok.string in ( ")", "]", "}" ):
      if stack:
        open_i = stack.pop()
        match_map[ open_i ] = i

  reported_w003: Set[Tuple[int, int]] = set()
  reported_w004: Set[Tuple[int, int]] = set()

  def emit_w003( line: int, col: int, msg: str ) -> None:
    key = ( line, col )
    if key not in reported_w003:
      reported_w003.add( key )
      findings.append( Finding( display_name, line, col, "WARN", "W003", msg ) )

  def emit_w004( line: int, col: int, msg: str ) -> None:
    key = ( line, col )
    if key not in reported_w004:
      reported_w004.add( key )
      findings.append( Finding( display_name, line, col, "WARN", "W004", msg ) )

  for i, tok in enumerate( code_toks ):
    if tok.type != tokenize.OP or tok.string not in ( "(", "[" ):
      continue
    close_i = match_map.get( i )
    if close_i is None:
      continue
    close_tok = code_toks[ close_i ]

    # Empty () or []: must NOT have internal spaces
    if close_i == i + 1:
      if tok.start[0] == close_tok.start[0] and close_tok.start[1] > tok.end[1]:
        emit_w003(
          tok.start[0], tok.start[1] + 1,
          f"Do not put spaces inside empty '{tok.string}{close_tok.string}'"
        )
      continue

    first_inner = code_toks[ i + 1 ]
    last_inner  = code_toks[ close_i - 1 ]

    # Check def / class header parens (W003)
    is_def_or_class = (
      i >= 2
      and tok.string == "("
      and code_toks[ i - 1 ].type == tokenize.NAME
      and code_toks[ i - 2 ].type == tokenize.NAME
      and code_toks[ i - 2 ].string in ( "def", "class" )
    )
    if is_def_or_class:
      kw = code_toks[ i - 2 ].string
      name = code_toks[ i - 1 ].string
      # Check leading space if first arg is on same line as '('
      missing_lead = (
        first_inner.start[0] == tok.start[0]
        and first_inner.start[1] == tok.end[1]
      )
      # Check trailing space if last arg is on same line as ')'
      missing_trail = (
        last_inner.end[0] == close_tok.start[0]
        and close_tok.start[1] == last_inner.end[1]
      )
      if missing_lead or missing_trail:
        emit_w003(
          tok.start[0], tok.start[1] + 1,
          f"Missing inner space in '{kw} {name}( ... )' parentheses"
        )
      continue

    # Check single-line list comprehension [ expr for ... ] (W004)
    if tok.string == "[" and tok.start[0] == close_tok.start[0]:
      has_for = any(
        code_toks[k].type == tokenize.NAME and code_toks[k].string == "for"
        for k in range( i + 1, close_i )
      )
      if has_for:
        missing_lead = first_inner.start[1] == tok.end[1]
        missing_trail = close_tok.start[1] == last_inner.end[1]
        if missing_lead or missing_trail:
          emit_w004(
            tok.start[0], tok.start[1] + 1,
            "Missing inner space in list comprehension '[ ... ]'"
          )
      continue

    # Check calibrated single-line PyMTL3 / common calls (W004)
    if (
      tok.string == "("
      and tok.start[0] == close_tok.start[0]
      and i >= 1
      and code_toks[ i - 1 ].type == tokenize.NAME
      and _is_spaced_call_name( code_toks[ i - 1 ].string )
    ):
      callee = code_toks[ i - 1 ].string
      # Skip single short numeric literal like range(5), mk_bits(1), Wire(1)
      if (
        close_i == i + 2
        and first_inner.type == tokenize.NUMBER
      ):
        continue
      missing_lead = first_inner.start[1] == tok.end[1]
      missing_trail = close_tok.start[1] == last_inner.end[1]
      if missing_lead or missing_trail:
        emit_w004(
          tok.start[0], tok.start[1] + 1,
          f"Missing inner space in '{callee}( ... )'"
        )

  # 3. W011: Comment space after '#' and consecutive inline '#' alignment
  directive_re = re.compile( r'^#\s*(?:noqa|type:|pragma:|pylint:|fmt:)', re.IGNORECASE )
  # Tuple: (lineno, indent, code_end_col, hash_col, comment_len)
  inline_run: List[Tuple[int, int, int, int, int]] = []

  def flush_inline_run() -> None:
    if len( inline_run ) >= 2:
      hash_cols = { x[3] for x in inline_run }
      if len( hash_cols ) > 1 and ( max( hash_cols ) - min( hash_cols ) <= 20 ):
        target_col = max( x[2] + 2 for x in inline_run )
        max_aligned = max( target_col + x[4] for x in inline_run )
        if max_aligned <= SOFT_LINE_LIMIT:
          start_ln, end_ln = inline_run[0][0], inline_run[-1][0]
          findings.append( Finding(
            display_name, start_ln, inline_run[0][3] + 1, "WARN", "W011",
            f"Consecutive inline '#' comments (lines {start_ln}-{end_ln}) "
            f"are not vertically aligned"
          ) )
    inline_run.clear()

  for tok in tokens:
    if tok.type != tokenize.COMMENT:
      continue
    lineno   = tok.start[0]
    hash_col = tok.start[1]
    ctext    = tok.string.rstrip( " \t\r\n" )

    # W011 (part 1): Missing space after '#'
    if len( ctext ) > 1 and ctext[1] != " ":
      skip_space = (
        ctext.startswith( ( "#!", "#=", "#-", "#*", "#~", "#+" ) )
        or directive_re.match( ctext ) is not None
      )
      if not skip_space:
        findings.append( Finding(
          display_name, lineno, hash_col + 1, "WARN", "W011",
          "Missing space after '#' in comment"
        ) )

    # W011 (part 3): Consecutive inline end-of-line '#' comment alignment
    ln = lines[ lineno - 1 ]
    prefix = ln[ :hash_col ]
    if (
      prefix.strip()
      and lineno not in string_span_lines
      and lineno not in table_lines
      and directive_re.match( ctext ) is None
    ):
      indent       = len( ln ) - len( ln.lstrip( " " ) )
      code_end_col = len( prefix.rstrip( " \t" ) )
      if inline_run and (
        inline_run[-1][0] != lineno - 1 or inline_run[-1][1] != indent
      ):
        flush_inline_run()
      inline_run.append( ( lineno, indent, code_end_col, hash_col, len( ctext ) ) )
    else:
      flush_inline_run()
  flush_inline_run()


def _find_top_level_colon( line: str, start: int = 0 ) -> int:
  """Return index of first ':' at bracket depth 0 outside strings/comments, or -1."""
  depth = 0
  in_str: Optional[str] = None
  i = start
  n = len( line )
  while i < n:
    ch = line[i]
    if in_str is not None:
      if ch == "\\":
        i += 2
        continue
      if ch == in_str:
        in_str = None
    else:
      if ch == "#":
        break
      if ch in ( "'", '"' ):
        in_str = ch
      elif ch in ( "(", "[", "{" ):
        depth += 1
      elif ch in ( ")", "]", "}" ):
        if depth > 0:
          depth -= 1
      elif ch == ":" and depth == 0:
        return i
    i += 1
  return -1


def _strip_line_comment( line: str ) -> str:
  """Strip trailing '#' comment outside string literals."""
  in_str: Optional[str] = None
  i = 0
  n = len( line )
  while i < n:
    ch = line[i]
    if in_str is not None:
      if ch == "\\":
        i += 2
        continue
      if ch == in_str:
        in_str = None
    else:
      if ch == "#":
        return line[:i]
      if ch in ( "'", '"' ):
        in_str = ch
    i += 1
  return line


def _iter_stmt_lists( tree: ast.AST ) -> Iterable[List[ast.stmt]]:
  """Yield every statement list (body/orelse/finalbody/handlers) in AST."""
  for node in ast.walk( tree ):
    for field in ( "body", "orelse", "finalbody" ):
      val = getattr( node, field, None )
      if isinstance( val, list ) and val:
        yield val


def _check_alignment(
  lines: List[str],
  display_name: str,
  string_span_lines: Set[int],
  table_lines: Set[int],
  tree: Optional[ast.AST],
  findings: List[Finding],
) -> None:
  # 1. Consecutive //=, @=, <<= blocks anywhere
  ctrl_kw_re = re.compile(
    r'^(if|elif|else|for|while|return|assert|def|class|try|except|finally|with)\b'
  )
  assign_op_re = re.compile(
    r'^(\s*)([A-Za-z_][\w.\[\]:+\-*/\s]*?)\s*(//=|@=|<<=)\s*(.+)$'
  )

  # Tuple: (lineno, indent, op, op_col, lhs_len, rhs_stripped)
  run: List[Tuple[int, int, str, int, int, str]] = []

  def flush_op_run() -> None:
    if len( run ) >= 2:
      lhs_lens = [ x[4] for x in run ]
      op_cols  = { x[3] for x in run }
      if len( op_cols ) > 1 and ( max( lhs_lens ) - min( lhs_lens ) <= 28 ):
        indent        = run[0][1]
        op_str        = run[0][2]
        target_op_col = indent + max( lhs_lens ) + 1
        max_aligned   = max(
          target_op_col + len( op_str ) + 1 + len( x[5] )
          for x in run
        )
        if max_aligned <= HARD_LINE_LIMIT:
          start_ln, end_ln = run[0][0], run[-1][0]
          findings.append( Finding(
            display_name, start_ln, run[0][3] + 1, "WARN", "W006",
            f"Consecutive '{op_str}' statements (lines {start_ln}-{end_ln}) "
            f"are not vertically aligned"
          ) )
    run.clear()

  for idx, ln in enumerate( lines, start=1 ):
    if idx in string_span_lines:
      flush_op_run()
      continue
    stripped = ln.lstrip( " " )
    if not stripped or stripped.startswith( "#" ) or ctrl_kw_re.match( stripped ):
      flush_op_run()
      continue
    code_part = _strip_line_comment( stripped )
    if (
      code_part.count( "(" ) != code_part.count( ")" )
      or code_part.count( "[" ) != code_part.count( "]" )
      or code_part.count( "{" ) != code_part.count( "}" )
      or code_part.rstrip().endswith( "\\" )
    ):
      flush_op_run()
      continue
    m = assign_op_re.match( _strip_line_comment( ln ).rstrip() )
    if not m:
      flush_op_run()
      continue
    indent = len( m.group( 1 ) )
    lhs    = m.group( 2 ).rstrip()
    op     = m.group( 3 )
    rhs    = m.group( 4 ).strip()
    op_col = ln.find( op, indent + len( lhs ) )
    if run and ( run[-1][0] != idx - 1 or run[-1][1] != indent or run[-1][2] != op ):
      flush_op_run()
    run.append( ( idx, indent, op, op_col, len( lhs ), rhs ) )
  flush_op_run()

  # 2. Consecutive inline if / elif / else '@=' / '<<=' statements
  inline_kw_re   = re.compile( r'^(\s*)(if|elif|else)\b' )
  inline_body_re = re.compile(
    r'^(\s*)([A-Za-z_][\w.\[\]:+\-*/\s]*?)\s*(@=|<<=)\s*(.+)$'
  )
  # Tuple: (lineno, indent, kw, op, op_col, min_op_col, rhs_stripped)
  if_run: List[Tuple[int, int, str, str, int, int, str]] = []

  def flush_if_run() -> None:
    if len( if_run ) >= 2:
      op_cols = { x[4] for x in if_run }
      min_ops = [ x[5] for x in if_run ]
      if len( op_cols ) > 1 and ( max( min_ops ) - min( min_ops ) <= 42 ):
        op_str        = if_run[0][3]
        target_op_col = max( min_ops )
        max_aligned   = max(
          target_op_col + len( op_str ) + 1 + len( x[6] )
          for x in if_run
        )
        if max_aligned <= HARD_LINE_LIMIT:
          start_ln, end_ln = if_run[0][0], if_run[-1][0]
          findings.append( Finding(
            display_name, start_ln, if_run[0][4] + 1, "WARN", "W006",
            f"Consecutive inline if/elif/else '{op_str}' statements "
            f"(lines {start_ln}-{end_ln}) are not vertically aligned"
          ) )
    if_run.clear()

  for idx, ln in enumerate( lines, start=1 ):
    if idx in string_span_lines:
      flush_if_run()
      continue
    code_ln = _strip_line_comment( ln ).rstrip()
    m_kw = inline_kw_re.match( code_ln )
    if not m_kw:
      flush_if_run()
      continue
    if (
      code_ln.count( "(" ) != code_ln.count( ")" )
      or code_ln.count( "[" ) != code_ln.count( "]" )
      or code_ln.count( "{" ) != code_ln.count( "}" )
      or code_ln.endswith( "\\" )
    ):
      flush_if_run()
      continue
    indent = len( m_kw.group( 1 ) )
    kw     = m_kw.group( 2 )
    colon_idx = _find_top_level_colon( code_ln, m_kw.end() )
    if colon_idx < 0:
      flush_if_run()
      continue
    if kw == "else" and code_ln[ m_kw.end():colon_idx ].strip() != "":
      flush_if_run()
      continue
    after_colon = code_ln[ colon_idx + 1: ]
    if not after_colon.strip():
      flush_if_run()
      continue
    m_body = inline_body_re.match( after_colon )
    if not m_body:
      flush_if_run()
      continue
    lhs    = m_body.group( 2 ).rstrip()
    op     = m_body.group( 3 )
    rhs    = m_body.group( 4 ).strip()
    op_col = code_ln.find( op, colon_idx + 1 + len( m_body.group( 1 ) ) + len( lhs ) )
    # Minimal op_col if this line were tightly formatted: "<cond>: <lhs> <op>"
    min_op_col = colon_idx + 2 + len( lhs ) + 1
    if if_run:
      prev = if_run[-1]
      new_chain = ( kw == "if" and prev[2] in ( "elif", "else" ) )
      if prev[0] != idx - 1 or prev[1] != indent or prev[3] != op or new_chain:
        flush_if_run()
    if_run.append( ( idx, indent, kw, op, op_col, min_op_col, rhs ) )
  flush_if_run()

  if tree is None:
    return

  # 3. Consecutive simple '=' blocks (both s.<attr> — including multiline
  #    comprehensions/calls — and plain local variables) via AST
  # Tuple: (lineno, end_lineno, indent, eq_col, lhs_len, rhs_first, is_s_attr, is_multi, lhs)
  for stmts in _iter_stmt_lists( tree ):
    eq_run: List[Tuple[int, int, int, int, int, str, bool, bool, str]] = []

    def flush_eq_run() -> None:
      if len( eq_run ) >= 2:
        lhs_lens = [ x[4] for x in eq_run ]
        eq_cols  = { x[3] for x in eq_run }
        if len( eq_cols ) > 1 and ( max( lhs_lens ) - min( lhs_lens ) <= 18 ):
          indent        = eq_run[0][2]
          target_eq_col = indent + max( lhs_lens ) + 1
          max_aligned   = max(
            target_eq_col + 2 + len( x[5] )
            for x in eq_run
          )
          if max_aligned <= HARD_LINE_LIMIT:
            start_ln, end_ln = eq_run[0][0], eq_run[-1][1]
            findings.append( Finding(
              display_name, start_ln, eq_run[0][3] + 1, "WARN", "W006",
              f"Consecutive '=' assignments (lines {start_ln}-{end_ln}) "
              f"are not vertically aligned"
            ) )
      eq_run.clear()

    for stmt in stmts:
      if not isinstance( stmt, ast.Assign ) or len( stmt.targets ) != 1:
        flush_eq_run()
        continue
      target = stmt.targets[0]
      if isinstance( target, ast.Name ):
        lhs = target.id
      elif isinstance( target, ast.Attribute ):
        lhs = _dotted_name( target )
        if not lhs:
          flush_eq_run()
          continue
      else:
        flush_eq_run()
        continue

      start_ln = stmt.lineno
      end_ln   = stmt.end_lineno or start_ln
      if start_ln in string_span_lines or start_ln in table_lines:
        flush_eq_run()
        continue

      is_s_attr = lhs.startswith( "s." )
      is_multi  = end_ln > start_ln

      # Plain local multiline assignments (e.g. big test packet lists) break runs;
      # multiline s.<attr> declarations (e.g. component comprehensions/calls)
      # remain eligible when reasonably compact.
      if is_multi and ( not is_s_attr or ( end_ln - start_ln ) > 12 ):
        flush_eq_run()
        continue

      ln = lines[ start_ln - 1 ]
      code_ln = _strip_line_comment( ln ).rstrip()
      if ";" in code_ln:
        flush_eq_run()
        continue
      indent = len( ln ) - len( ln.lstrip( " " ) )
      if not code_ln[ indent: ].startswith( lhs ):
        flush_eq_run()
        continue
      eq_col = code_ln.find( "=", indent + len( lhs ) )
      if eq_col < 0 or ( eq_col + 1 < len( code_ln ) and code_ln[ eq_col + 1 ] == "=" ):
        flush_eq_run()
        continue
      # Ensure only whitespace between lhs and '='
      if code_ln[ indent + len( lhs ):eq_col ].strip() != "":
        flush_eq_run()
        continue

      rhs_first = code_ln[ eq_col + 1: ].strip()

      if eq_run:
        prev = eq_run[-1]
        has_multi_in_run = any( x[7] for x in eq_run )
        # Must immediately follow previous statement's closing line at same indent
        if start_ln != prev[1] + 1 or indent != prev[2]:
          flush_eq_run()
        # Object creation followed by attribute population (e.g. hdr = Hdr(); hdr.x = ...)
        elif lhs.startswith( prev[8] + "." ):
          flush_eq_run()
        # Keep multiline runs strictly s.<attr> declarations
        elif ( is_multi and not all( x[6] for x in eq_run ) ) or ( has_multi_in_run and not is_s_attr ):
          flush_eq_run()

      eq_run.append( ( start_ln, end_ln, indent, eq_col, len( lhs ), rhs_first, is_s_attr, is_multi, lhs ) )
    flush_eq_run()

  # 4. @bitstruct field annotation colon alignment
  for node in ast.walk( tree ):
    if not isinstance( node, ast.ClassDef ):
      continue
    is_bitstruct = any(
      _dotted_name( d ).split( "." )[-1] == "bitstruct"
      for d in node.decorator_list
    )
    if not is_bitstruct:
      continue

    bs_run: List[Tuple[int, int, int, int, str]] = []  # (lineno, indent, colon_col, lhs_len, rhs)

    def flush_bs_run() -> None:
      if len( bs_run ) >= 2:
        lhs_lens   = [ x[3] for x in bs_run ]
        colon_cols = { x[2] for x in bs_run }
        if len( colon_cols ) > 1 and ( max( lhs_lens ) - min( lhs_lens ) <= 24 ):
          indent           = bs_run[0][1]
          target_colon_col = indent + max( lhs_lens ) + 1
          max_aligned      = max(
            target_colon_col + 2 + len( x[4] )
            for x in bs_run
          )
          if max_aligned <= HARD_LINE_LIMIT:
            start_ln, end_ln = bs_run[0][0], bs_run[-1][0]
            findings.append( Finding(
              display_name, start_ln, bs_run[0][2] + 1, "WARN", "W006",
              f"@bitstruct '{node.name}' fields (lines {start_ln}-{end_ln}) "
              f"do not have vertically aligned ':'"
            ) )
      bs_run.clear()

    for stmt in node.body:
      if (
        not isinstance( stmt, ast.AnnAssign )
        or not isinstance( stmt.target, ast.Name )
        or ( stmt.end_lineno and stmt.end_lineno != stmt.lineno )
      ):
        flush_bs_run()
        continue
      ln = lines[ stmt.lineno - 1 ]
      code_ln = _strip_line_comment( ln ).rstrip()
      indent = len( ln ) - len( ln.lstrip( " " ) )
      fname  = stmt.target.id
      if not code_ln[ indent: ].startswith( fname ):
        flush_bs_run()
        continue
      colon_col = code_ln.find( ":", indent + len( fname ) )
      if colon_col < 0 or code_ln[ indent + len( fname ):colon_col ].strip() != "":
        flush_bs_run()
        continue
      rhs = code_ln[ colon_col + 1: ].strip()
      if bs_run and ( stmt.lineno != bs_run[-1][0] + 1 or indent != bs_run[-1][1] ):
        flush_bs_run()
      bs_run.append( ( stmt.lineno, indent, colon_col, len( fname ), rhs ) )
    flush_bs_run()

  # 5. Multiline 'def' keyword default '=' alignment
  for node in ast.walk( tree ):
    if not isinstance( node, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
      continue
    fn_args = node.args
    all_args: List[ast.arg] = (
      list( getattr( fn_args, "posonlyargs", [] ) )
      + list( fn_args.args )
      + list( fn_args.kwonlyargs )
    )
    if fn_args.vararg is not None:
      all_args.append( fn_args.vararg )
    if fn_args.kwarg is not None:
      all_args.append( fn_args.kwarg )

    line_arg_counts: Dict[int, int] = {}
    for a in all_args:
      if hasattr( a, "lineno" ):
        line_arg_counts[ a.lineno ] = line_arg_counts.get( a.lineno, 0 ) + 1

    pos_all = list( getattr( fn_args, "posonlyargs", [] ) ) + list( fn_args.args )
    n_def   = len( fn_args.defaults )
    kw_pairs: List[Tuple[ast.arg, ast.expr]] = []
    if n_def > 0:
      kw_pairs.extend( zip( pos_all[ len( pos_all ) - n_def: ], fn_args.defaults ) )
    for a, d in zip( fn_args.kwonlyargs, fn_args.kw_defaults ):
      if d is not None:
        kw_pairs.append( ( a, d ) )

    kw_pairs.sort( key=lambda pair: getattr( pair[0], "lineno", 0 ) )

    def_run: List[Tuple[int, int, int, int, str]] = []  # (lineno, indent, eq_col, lhs_len, rhs)

    def flush_def_run() -> None:
      if len( def_run ) >= 2:
        lhs_lens = [ x[3] for x in def_run ]
        eq_cols  = { x[2] for x in def_run }
        if len( eq_cols ) > 1 and ( max( lhs_lens ) - min( lhs_lens ) <= 24 ):
          indent        = def_run[0][1]
          target_eq_col = indent + max( lhs_lens ) + 1
          max_aligned   = max(
            target_eq_col + 2 + len( x[4] )
            for x in def_run
          )
          if max_aligned <= HARD_LINE_LIMIT:
            start_ln, end_ln = def_run[0][0], def_run[-1][0]
            findings.append( Finding(
              display_name, start_ln, def_run[0][2] + 1, "WARN", "W006",
              f"Multiline 'def {node.name}' keyword defaults "
              f"(lines {start_ln}-{end_ln}) are not vertically aligned"
            ) )
      def_run.clear()

    for arg, default in kw_pairs:
      if not hasattr( arg, "lineno" ) or not hasattr( default, "lineno" ):
        flush_def_run()
        continue
      a_ln   = arg.lineno
      d_end  = getattr( default, "end_lineno", default.lineno ) or default.lineno
      # Only indented single-parameter lines below the 'def' header line
      if a_ln <= node.lineno or line_arg_counts.get( a_ln, 0 ) != 1 or d_end != a_ln:
        flush_def_run()
        continue
      ln      = lines[ a_ln - 1 ]
      code_ln = _strip_line_comment( ln ).rstrip()
      indent  = len( ln ) - len( ln.lstrip( " " ) )
      aname   = arg.arg
      if not code_ln[ indent: ].startswith( aname ):
        flush_def_run()
        continue
      eq_col = code_ln.find( "=", indent + len( aname ) )
      if eq_col < 0 or code_ln[ indent + len( aname ):eq_col ].strip() != "":
        flush_def_run()
        continue
      rhs = code_ln[ eq_col + 1: ].strip()
      if def_run and ( a_ln != def_run[-1][0] + 1 or indent != def_run[-1][1] ):
        flush_def_run()
      def_run.append( ( a_ln, indent, eq_col, len( aname ), rhs ) )
    flush_def_run()


def _extract_file_header(
  lines: List[str],
  module_doc_lines: Set[int],
) -> List[Tuple[int, str]]:
  """Return [(lineno, line_text), ...] belonging to the top file header block."""
  if module_doc_lines:
    return [ ( ln_no, lines[ ln_no - 1 ] ) for ln_no in sorted( module_doc_lines ) ]

  header: List[Tuple[int, str]] = []
  started = False
  for idx, ln in enumerate( lines[:30], start=1 ):
    st = ln.strip()
    if not started:
      if st == "" or st.startswith( "#!" ) or st.startswith( "# -*-" ):
        continue
      if st.startswith( "#" ):
        started = True
        header.append( ( idx, ln ) )
      else:
        break
    else:
      if st.startswith( "#" ):
        header.append( ( idx, ln ) )
      else:
        break
  return header


def _check_ast(
  tree: ast.AST,
  path: Path,
  lines: List[str],
  module_doc_lines: Set[int],
  display_name: str,
  findings: List[Finding],
) -> None:
  # W007: File header banner, basename, and Author / Date alignment (skip __init__.py)
  if path.name != "__init__.py" and len( lines ) >= 5:
    header_pairs = _extract_file_header( lines, module_doc_lines )
    header_block = "\n".join( tln for _, tln in header_pairs )
    has_banner = bool( re.search( r'={20,}|-{20,}', header_block ) )
    has_author = bool( re.search( r'Author\s*:', header_block ) )
    has_date   = bool( re.search( r'Date\s*:', header_block ) )
    if not has_banner or not ( has_author and has_date ):
      missing = []
      if not has_banner:
        missing.append( "'===' banner" )
      if not has_author:
        missing.append( "'Author :'" )
      if not has_date:
        missing.append( "'Date :'" )
      findings.append( Finding(
        display_name, 1, 1, "WARN", "W007",
        f"File header missing {', '.join( missing )}"
      ) )

    # Check Author : / Date : colon alignment when both appear in top header
    author_colon_col: Optional[int] = None
    date_colon_col:   Optional[int] = None
    date_lineno = 1
    for i_ln, tln in header_pairs:
      if author_colon_col is None:
        m_a = re.search( r'Author\s*:', tln )
        if m_a:
          author_colon_col = m_a.end() - 1
      if date_colon_col is None:
        m_d = re.search( r'Date\s*:', tln )
        if m_d:
          date_colon_col = m_d.end() - 1
          date_lineno = i_ln
    if (
      author_colon_col is not None
      and date_colon_col is not None
      and author_colon_col != date_colon_col
    ):
      findings.append( Finding(
        display_name, date_lineno, date_colon_col + 1, "WARN", "W007",
        "File header 'Author :' and 'Date :' colons are not vertically aligned"
      ) )

    # Check top header mentions file basename (skip extensionless scripts)
    if has_banner and path.suffix == ".py":
      if path.name not in header_block and path.stem not in header_block:
        findings.append( Finding(
          display_name, 1, 1, "WARN", "W007",
          f"File header banner does not mention filename '{path.name}'"
        ) )

  # W012: Avoid PEP-257 docstrings inside class/def bodies (prefer '#---' banner above)
  for node in ast.walk( tree ):
    if isinstance( node, ( ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef ) ):
      if (
        node.body
        and isinstance( node.body[0], ast.Expr )
        and isinstance( node.body[0].value, ast.Constant )
        and isinstance( node.body[0].value.value, str )
      ):
        doc_node = node.body[0]
        kind = "class" if isinstance( node, ast.ClassDef ) else "def"
        findings.append( Finding(
          display_name, doc_node.lineno, doc_node.col_offset + 1, "WARN", "W012",
          f"Avoid docstring inside '{kind} {node.name}'; use a col-{DIVIDER_COL} "
          f"'#---' banner with '#' description above it"
        ) )

  # W008: Top-level import group ordering (only initial contiguous block)
  if isinstance( tree, ast.Module ):
    max_group = -1
    prev_group = -1
    seen_import = False
    for stmt in tree.body:
      # Skip module docstring
      if (
        not seen_import
        and isinstance( stmt, ast.Expr )
        and isinstance( stmt.value, ast.Constant )
        and isinstance( stmt.value.value, str )
      ):
        continue
      if isinstance( stmt, ( ast.Import, ast.ImportFrom ) ):
        seen_import = True
        grp = _import_group( stmt )
        if grp < max_group and grp != prev_group:
          findings.append( Finding(
            display_name, stmt.lineno, stmt.col_offset + 1, "WARN", "W008",
            "Out-of-order import group (expected: stdlib -> third-party -> "
            "pymtl3 -> pymtl3_net -> relative)"
          ) )
        elif grp > max_group:
          max_group = grp
        prev_group = grp
      else:
        break

  # E008: Legacy RTL en/rdy imports from pymtl3.stdlib.ifcs / queues
  is_enrdy_adapter = "enrdy" in path.name.lower()
  for node in ast.walk( tree ):
    if isinstance( node, ast.ImportFrom ) and node.module and not is_enrdy_adapter:
      if node.module == "pymtl3.stdlib.ifcs" or node.module.startswith( "pymtl3.stdlib.ifcs." ):
        bad_syms = [
          a.name for a in node.names
          if a.name in LEGACY_IFCS_RTL_SYMBOLS or a.name.endswith( "RTL" )
        ]
        if bad_syms:
          findings.append( Finding(
            display_name, node.lineno, node.col_offset + 1, "ERROR", "E008",
            f"Legacy RTL import from '{node.module}' ({', '.join( bad_syms )}); "
            f"use 'pymtl3.stdlib.stream.ifcs'"
          ) )
      elif node.module == "pymtl3.stdlib.queues" or node.module.startswith( "pymtl3.stdlib.queues." ):
        bad_syms = [
          a.name for a in node.names
          if a.name in LEGACY_QUEUES_RTL_SYMBOLS
          or a.name.endswith( LEGACY_QUEUES_RTL_SUFFIXES )
        ]
        if bad_syms:
          findings.append( Finding(
            display_name, node.lineno, node.col_offset + 1, "ERROR", "E008",
            f"Legacy RTL queue import from '{node.module}' ({', '.join( bad_syms )}); "
            f"use 'pymtl3.stdlib.stream.queues'"
          ) )

  # E005 / W010: self vs s in classes, E006: @s.update*, E007: and/or/not in RTL @update*
  file_non_rtl = _is_non_rtl_file( path )
  for node in ast.walk( tree ):
    if isinstance( node, ast.ClassDef ):
      is_comp = _is_component_class( node )
      cls_non_rtl = file_non_rtl or _is_non_rtl_class( node.name )
      for item in node.body:
        if isinstance( item, ast.FunctionDef ):
          decs = [ _dotted_name( d ) for d in item.decorator_list ]
          if not any( d in ( "staticmethod", "classmethod" ) for d in decs ):
            if item.args.args and item.args.args[0].arg == "self":
              if is_comp:
                findings.append( Finding(
                  display_name, item.lineno, item.col_offset + 1, "ERROR", "E005",
                  f"Use 's' instead of 'self' in Component method "
                  f"'{node.name}.{item.name}'"
                ) )
              else:
                findings.append( Finding(
                  display_name, item.lineno, item.col_offset + 1, "WARN", "W010",
                  f"Prefer 's' instead of 'self' in method "
                  f"'{node.name}.{item.name}'"
                ) )
          # Inspect nested @update / @update_ff blocks inside construct()
          if is_comp and item.name == "construct":
            _check_update_blocks(
              item, display_name, check_boolops=not cls_non_rtl, findings=findings
            )

    # Also catch @s.update* outside standard construct()
    elif isinstance( node, ast.FunctionDef ):
      for dec in node.decorator_list:
        dname = _dotted_name( dec )
        if dname in ( "s.update", "s.update_ff", "s.update_once",
                      "self.update", "self.update_ff" ):
          # Avoid duplicate if already caught inside construct()
          already = any(
            f.code == "E006" and f.line == dec.lineno for f in findings
          )
          if not already:
            findings.append( Finding(
              display_name, dec.lineno, dec.col_offset + 1, "ERROR", "E006",
              f"Use '@{dname.split( '.' )[-1]}' instead of '@{dname}'"
            ) )

  # W009: Missing cmdline_opts on RTL test functions
  if path.name.endswith( "_test.py" ) and isinstance( tree, ast.Module ):
    _check_test_cmdline_opts( tree, display_name, findings )


def _check_update_blocks(
  construct_fn: ast.FunctionDef,
  display_name: str,
  check_boolops: bool,
  findings: List[Finding],
) -> None:
  for node in ast.walk( construct_fn ):
    if not isinstance( node, ast.FunctionDef ) or node is construct_fn:
      continue
    is_update_block = False
    for dec in node.decorator_list:
      dname = _dotted_name( dec )
      if dname in ( "s.update", "s.update_ff", "s.update_once",
                    "self.update", "self.update_ff" ):
        findings.append( Finding(
          display_name, dec.lineno, dec.col_offset + 1, "ERROR", "E006",
          f"Use '@{dname.split( '.' )[-1]}' instead of '@{dname}'"
        ) )
        is_update_block = True
      elif dname in ( "update", "update_ff" ):
        is_update_block = True

    if is_update_block and check_boolops:
      for sub in ast.walk( node ):
        if isinstance( sub, ast.BoolOp ):
          op_word = "and" if isinstance( sub.op, ast.And ) else "or"
          bit_op  = "&" if op_word == "and" else "|"
          findings.append( Finding(
            display_name, sub.lineno, sub.col_offset + 1, "ERROR", "E007",
            f"Use bitwise '{bit_op}' instead of '{op_word}' inside RTL "
            f"update block '{node.name}'"
          ) )
        elif isinstance( sub, ast.UnaryOp ) and isinstance( sub.op, ast.Not ):
          findings.append( Finding(
            display_name, sub.lineno, sub.col_offset + 1, "ERROR", "E007",
            f"Use bitwise '~' instead of 'not' inside RTL "
            f"update block '{node.name}'"
          ) )


def _check_test_cmdline_opts(
  tree: ast.Module,
  display_name: str,
  findings: List[Finding],
) -> None:
  sim_runners = {
    "run_sim", "run_test_vector_sim", "TestVectorSimulator",
    "config_model_with_cmdline_opts",
  }
  skip_name_hints = (
    "sanity", "elab", "line_trace", "str", "repr", "bitstruct", "packet",
    "fl", "cl",
  )

  for stmt in tree.body:
    if isinstance( stmt, ast.FunctionDef ) and stmt.name.startswith( "test_" ):
      arg_names = { a.arg for a in stmt.args.args }
      if "cmdline_opts" in arg_names:
        continue
      calls_runner = False
      instantiates_rtl = False
      for sub in ast.walk( stmt ):
        if isinstance( sub, ast.Call ):
          cname = _dotted_name( sub.func ).split( "." )[-1]
          if cname in sim_runners:
            calls_runner = True
          if (
            ( cname.endswith( "RTL" ) or "RTL" in cname )
            and not any(
              s in cname for s in ( "Source", "Sink", "Src", "Harness" )
            )
          ):
            instantiates_rtl = True
      low = stmt.name.lower()
      if calls_runner or (
        instantiates_rtl and not any( h in low for h in skip_name_hints )
      ):
        findings.append( Finding(
          display_name, stmt.lineno, stmt.col_offset + 1, "WARN", "W009",
          f"RTL test '{stmt.name}' does not accept 'cmdline_opts' fixture"
        ) )

#-------------------------------------------------------------------------
# Output Formatting & CLI Entrypoint
#-------------------------------------------------------------------------

def print_text_report(
  findings: List[Finding],
  total_files: int,
  git_mode: bool,
) -> None:
  by_file: Dict[str, List[Finding]] = {}
  for f in findings:
    by_file.setdefault( f.file, [] ).append( f )

  for fname, flist in by_file.items():
    print( f"\n{fname}" )
    for f in flist:
      tag = ""
      if git_mode and f.changed is not None:
        tag = "[changed]     " if f.changed else "[preexisting] "
      print(
        f"  {f.line:4d}:{f.col:<3d} {f.severity:<5s} {f.code} {tag}{f.message}"
      )

  err_all  = sum( 1 for f in findings if f.severity == "ERROR" )
  warn_all = sum( 1 for f in findings if f.severity == "WARN" )
  print( "\n" + "-" * 74 )
  if git_mode:
    err_chg  = sum( 1 for f in findings if f.severity == "ERROR" and f.changed )
    warn_chg = sum( 1 for f in findings if f.severity == "WARN"  and f.changed )
    print(
      f"Checked {total_files} file(s): "
      f"{err_chg} changed ERROR(s), {warn_chg} changed WARN(s) | "
      f"total {err_all} ERROR(s), {warn_all} WARN(s)"
    )
  else:
    print(
      f"Checked {total_files} file(s): {err_all} ERROR(s), {warn_all} WARN(s)"
    )


def main( argv: Optional[Sequence[str]] = None ) -> int:
  parser = argparse.ArgumentParser(
    description="Check Python/PyMTL3 files against cbatten / BRG coding style."
  )
  parser.add_argument(
    "paths", nargs="*",
    help="Files or directories to check (omitted when using --git-diff)."
  )
  parser.add_argument(
    "--repo", default=".",
    help="Git repository root for --git-diff (default: current directory)."
  )
  parser.add_argument(
    "--git-diff", dest="git_diff", default=None,
    help="Git diff range (e.g. 'master..HEAD', 'HEAD~1..HEAD', or 'staged')."
  )
  parser.add_argument(
    "--changed-only", action="store_true",
    help="With --git-diff, report only findings on added/modified lines."
  )
  parser.add_argument(
    "--severity", choices=[ "all", "error", "warn" ], default="all",
    help="Minimum/specific severity to report (default: all)."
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
  ignore_codes = { c.strip().upper() for c in args.ignore.split( "," ) if c.strip() }

  if not args.paths and not args.git_diff:
    parser.error( "Provide one or more paths or --git-diff <range>." )

  git_mode = args.git_diff is not None
  changed_map: Dict[Path, Set[int]] = {}
  added_files: Set[Path] = set()
  targets: List[Tuple[Path, str]] = []

  if git_mode:
    repo = Path( args.repo ).resolve()
    changed_map, added_files = parse_git_diff( repo, args.git_diff )
    for abs_p in sorted( changed_map.keys() ):
      try:
        disp = str( abs_p.relative_to( repo ) )
      except ValueError:
        disp = str( abs_p )
      targets.append( ( abs_p, disp ) )
  else:
    cwd = Path.cwd().resolve()
    for abs_p in collect_paths( args.paths ):
      try:
        disp = str( abs_p.relative_to( cwd ) )
      except ValueError:
        disp = str( abs_p )
      targets.append( ( abs_p, disp ) )

  span_re = re.compile( r'\(lines (\d+)-(\d+)\)' )
  all_findings: List[Finding] = []
  for abs_p, disp in targets:
    file_findings = check_file( abs_p, disp )
    if git_mode:
      chg_lines = changed_map.get( abs_p, set() )
      is_new = abs_p in added_files
      for f in file_findings:
        if is_new or ( f.line in chg_lines ):
          f.changed = True
        else:
          m_span = span_re.search( f.message )
          if m_span:
            s_ln = int( m_span.group( 1 ) )
            e_ln = int( m_span.group( 2 ) )
            f.changed = any( ln in chg_lines for ln in range( s_ln, e_ln + 1 ) )
          else:
            f.changed = False
    all_findings.extend( file_findings )

  # Apply filters
  filtered: List[Finding] = []
  for f in all_findings:
    if f.code in ignore_codes:
      continue
    if args.severity == "error" and f.severity != "ERROR":
      continue
    if args.severity == "warn" and f.severity != "WARN":
      continue
    if git_mode and args.changed_only and not f.changed:
      continue
    filtered.append( f )

  if args.format == "json":
    print( json.dumps( [ asdict( f ) for f in filtered ], indent=2 ) )
  else:
    print_text_report( filtered, len( targets ), git_mode )

  has_errors = any( f.severity == "ERROR" for f in filtered )
  has_warns  = any( f.severity == "WARN"  for f in filtered )
  if has_errors or ( args.strict and has_warns ):
    return 1
  return 0


if __name__ == "__main__":
  sys.exit( main() )
