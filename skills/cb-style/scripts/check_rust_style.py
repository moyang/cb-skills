#!/usr/bin/env python3
"""
=========================================================================
check_rust_style.py
=========================================================================
Standalone Python 3 style checker for Christopher Batten (cbatten) /
Cornell BRG Rust and PyO3 coding conventions.

Supports explicit files/directories as well as --git-diff <range> (e.g.
--git-diff main..HEAD), distinguishing findings on changed lines from
preexisting issues in modified files, and supports both Classic cbatten
(--mode classic) and rustfmt-friendly (--mode rustfmt) modes.

Uses Python 3 standard library only (Python 3.8+).

Author : yo96
  Date : Dec 10, 2026
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Dict, List, Optional, Sequence, Set, Tuple

#-------------------------------------------------------------------------
# Constants & Rule Configuration
#-------------------------------------------------------------------------

SKIP_DIRS = {
  ".git", "target", "__pycache__", ".pytest_cache", "node_modules",
  "build", "dist", "venv", ".venv",
}

DIVIDER_COL     = 74
SOFT_LINE_LIMIT = 79
HARD_LINE_LIMIT = 88

#-------------------------------------------------------------------------
# Data Structures
#-------------------------------------------------------------------------

@dataclass
class Finding:
  file     : str
  line     : int
  col      : int
  severity : str                  # "ERROR" or "WARN"
  code     : str
  message  : str
  changed  : Optional[bool] = None

#-------------------------------------------------------------------------
# File Discovery & Git Diff Parsing
#-------------------------------------------------------------------------

def is_rust_file( path: Path ) -> bool:
  return path.is_file() and path.suffix == ".rs"

def collect_paths( raw_paths: Sequence[str] ) -> List[Path]:
  found: List[Path] = []
  seen: Set[Path]   = set()
  for raw in raw_paths:
    p = Path( raw ).resolve()
    if p.is_file():
      if is_rust_file( p ) and p not in seen:
        seen.add( p )
        found.append( p )
    elif p.is_dir():
      for dirpath, dirnames, filenames in os.walk( p ):
        dirnames[:] = sorted(
          d for d in dirnames if d not in SKIP_DIRS
        )
        for fn in sorted( filenames ):
          fp = ( Path( dirpath ) / fn ).resolve()
          if is_rust_file( fp ) and fp not in seen:
            seen.add( fp )
            found.append( fp )
    else:
      print( f"Warning: path not found: {raw}", file=sys.stderr )
  return found

def parse_git_diff(
  repo       : Path,
  diff_range : str,
) -> Tuple[Dict[Path, Set[int]], Set[Path]]:
  repo     = repo.resolve()
  base_cmd = [ "git", "-C", str( repo ), "diff", "--unified=0", "--no-color" ]
  if diff_range == "staged":
    diff_cmd  = base_cmd + [ "--cached", "--diff-filter=ACMR" ]
    added_cmd = [ "git", "-C", str( repo ), "diff", "--cached",
                  "--diff-filter=A", "--name-only" ]
  else:
    diff_cmd  = base_cmd + [ "--diff-filter=ACMR", diff_range ]
    added_cmd = [ "git", "-C", str( repo ), "diff",
                  "--diff-filter=A", "--name-only", diff_range ]

  diff_out    = subprocess.check_output( diff_cmd, text=True, errors="replace" )
  added_out   = subprocess.check_output( added_cmd, text=True, errors="replace" )
  added_files = {
    ( repo / rel.strip() ).resolve()
    for rel in added_out.splitlines()
    if rel.strip()
  }

  changed: Dict[Path, Set[int]] = {}
  cur_path: Optional[Path]      = None
  hunk_re                       = re.compile( r'^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@' )

  for ln in diff_out.splitlines():
    if ln.startswith( "+++ b/" ):
      abs_p = ( repo / ln[6:] ).resolve()
      if is_rust_file( abs_p ):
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
# Rust Lexical Helpers (String / Comment / Block Classification)
#-------------------------------------------------------------------------

def _split_code_and_comment(
  line        : str,
  in_block_cm : bool,
  in_raw_str  : Optional[int],
) -> Tuple[str, Optional[Tuple[int, str]], bool, Optional[int]]:
  """Return (code_part, (comment_col_0idx, comment_text) | None, new_in_block_cm, new_in_raw_str)."""
  i        = 0
  n        = len( line )
  code_buf : List[str] = []

  while i < n:
    if in_block_cm:
      end = line.find( "*/", i )
      if end == -1:
        return "".join( code_buf ), None, True, in_raw_str
      in_block_cm = False
      i = end + 2
      continue

    if in_raw_str is not None:
      close_tok = '"' + "#" * in_raw_str
      end       = line.find( close_tok, i )
      if end == -1:
        return "".join( code_buf ), None, False, in_raw_str
      in_raw_str = None
      i = end + len( close_tok )
      continue

    ch = line[i]

    # Line comment
    if ch == "/" and i + 1 < n and line[i + 1] == "/":
      return "".join( code_buf ), ( i, line[i:] ), False, None

    # Block comment
    if ch == "/" and i + 1 < n and line[i + 1] == "*":
      in_block_cm = True
      i += 2
      continue

    # Raw string literal r"...", r#"..."#, br#"..."#, cr#"..."#
    if ch in ( "r", "b", "c" ):
      j = i
      if ch in ( "b", "c" ) and j + 1 < n and line[j + 1] == "r":
        j += 1
      if line[j] == "r":
        k = j + 1
        while k < n and line[k] == "#":
          k += 1
        if k < n and line[k] == '"':
          hashes = k - ( j + 1 )
          # Ensure not part of an identifier
          if i == 0 or not ( line[i - 1].isalnum() or line[i - 1] == "_" ):
            code_buf.append( '""' )
            in_raw_str = hashes
            i = k + 1
            continue

    # Normal string literal "..."
    if ch == '"':
      code_buf.append( '"' )
      i += 1
      while i < n:
        if line[i] == "\\":
          i += 2
          continue
        if line[i] == '"':
          code_buf.append( '"' )
          i += 1
          break
        i += 1
      continue

    # Char literal 'a' or '\n' (avoid lifetimes like 'a or '_)
    if ch == "'" and i + 1 < n:
      if line[i + 1] == "\\" and i + 3 < n:
        end_q = line.find( "'", i + 2 )
        if end_q != -1 and end_q - i <= 10:
          code_buf.append( "' '" )
          i = end_q + 1
          continue
      elif i + 2 < n and line[i + 2] == "'":
        code_buf.append( "' '" )
        i += 3
        continue

    code_buf.append( ch )
    i += 1

  return "".join( code_buf ), None, in_block_cm, in_raw_str

def _is_special_comment( comment_text: str ) -> bool:
  low = comment_text.lower()
  if (
    "http://" in comment_text
    or "https://" in comment_text
    or "safety:" in low
    or "noqa" in low
    or "rustfmt" in low
    or "clippy::" in low
  ):
    return True
  single_pipes = len( re.findall( r'(?<!\|)\|(?!\|)', comment_text ) )
  if (
    "+---" in comment_text
    or "---+" in comment_text
    or "--->" in comment_text
    or "<---" in comment_text
    or "===>" in comment_text
    or "<===" in comment_text
    or single_pipes >= 2
    or "----" in comment_text
    or "====" in comment_text
  ):
    return True
  return False

def _use_group( use_path: str ) -> int:
  root = use_path.split( "::" )[0].strip().lstrip( "{" ).strip()
  if root in ( "std", "core", "alloc" ):
    return 0
  if root in ( "crate", "super", "self" ):
    return 2
  return 1

#-------------------------------------------------------------------------
# Per-File Style Checker
#-------------------------------------------------------------------------

def check_file(
  path         : Path,
  display_name : str,
  mode         : str = "classic",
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
    lineno     = raw_text.count( "\n", 0, first_crlf ) + 1
    findings.append( Finding(
      display_name, lineno, 1, "ERROR", "E003",
      "CRLF line ending detected; use Unix LF"
    ) )

  norm_text  = raw_text.replace( "\r\n", "\n" )
  lines      = norm_text.split( "\n" )
  has_eof_nl = norm_text.endswith( "\n" )
  if has_eof_nl:
    lines = lines[:-1]

  # E004 (Missing EOF newline)
  if not has_eof_nl:
    findings.append( Finding(
      display_name, len( lines ), len( lines[-1] ) + 1, "ERROR", "E004",
      "Missing trailing newline at end of file"
    ) )

  # Pre-scan lexical state per line
  code_lines   : List[str]                       = []
  comments     : List[Optional[Tuple[int, str]]] = []
  in_string    : List[bool]                      = []
  in_block_cm  = False
  in_raw_str   : Optional[int]                   = None

  for ln in lines:
    was_raw = in_raw_str is not None
    code, cm, in_block_cm, in_raw_str = _split_code_and_comment(
      ln, in_block_cm, in_raw_str
    )
    code_lines.append( code )
    comments.append( cm )
    in_string.append( was_raw or ( in_raw_str is not None ) )

  _check_file_header( lines, path, display_name, findings )
  _check_lines_and_comments(
    lines, code_lines, comments, in_string, display_name, mode, findings
  )
  _check_indentation( lines, code_lines, in_string, display_name, findings )
  _check_imports( code_lines, display_name, findings )
  _check_alignment( lines, code_lines, comments, display_name, findings )
  _check_rust_idioms( lines, code_lines, comments, display_name, findings )

  findings.sort( key=lambda f: ( f.line, f.col, f.severity, f.code ) )
  return findings

#-------------------------------------------------------------------------
# W007: Tier-1 File Header Banner
#-------------------------------------------------------------------------

def _check_file_header(
  lines        : List[str],
  path         : Path,
  display_name : str,
  findings     : List[Finding],
) -> None:
  if not lines:
    return

  eq_re = re.compile( r'^//(={20,})\s*$' )
  # Expect col-74 //===... banner near top of file
  first_eq = None
  for i in range( min( 5, len( lines ) ) ):
    if eq_re.match( lines[i].rstrip() ):
      first_eq = i
      break

  if first_eq is None:
    findings.append( Finding(
      display_name, 1, 1, "WARN", "W007",
      f"Missing Tier-1 col-{DIVIDER_COL} '//===...' file header banner"
    ) )
    return

  second_eq = None
  for i in range( first_eq + 1, min( first_eq + 6, len( lines ) ) ):
    if eq_re.match( lines[i].rstrip() ):
      second_eq = i
      break

  if second_eq is None:
    findings.append( Finding(
      display_name, first_eq + 1, 1, "WARN", "W007",
      "Unclosed Tier-1 '//===...' file header banner"
    ) )
    return

  # Verify filename mentioned inside header banner
  title_block = "\n".join( lines[ first_eq + 1 : second_eq ] )
  if path.name not in title_block:
    findings.append( Finding(
      display_name, first_eq + 2, 1, "WARN", "W007",
      f"File header banner does not contain exact filename '{path.name}'"
    ) )

  # Check Author : / Date : presence & colon alignment in header comment block
  author_col = None
  date_col   = None
  for i in range( second_eq + 1, min( second_eq + 25, len( lines ) ) ):
    ln = lines[i].rstrip()
    if not ln.startswith( "//" ):
      break
    m_a = re.match( r'^//\s*Author\s*(:)', ln )
    m_d = re.match( r'^//\s*Date\s*(:)', ln )
    if m_a:
      author_col = m_a.start( 1 )
    if m_d:
      date_col = m_d.start( 1 )

  missing = []
  if author_col is None:
    missing.append( "'Author :'" )
  if date_col is None:
    missing.append( "'Date :'" )
  if missing:
    findings.append( Finding(
      display_name, first_eq + 1, 1, "WARN", "W007",
      f"File header missing {', '.join( missing )}"
    ) )
  elif author_col != date_col:
    findings.append( Finding(
      display_name, first_eq + 1, 1, "WARN", "W007",
      f"File header 'Author :' (col {author_col + 1}) and 'Date :' "
      f"(col {date_col + 1}) colons are not vertically aligned"
    ) )

#-------------------------------------------------------------------------
# Line-by-Line, Divider, Length, Delimiter, and Comment Checks
#-------------------------------------------------------------------------

def _check_lines_and_comments(
  lines        : List[str],
  code_lines   : List[str],
  comments     : List[Optional[Tuple[int, str]]],
  in_string    : List[bool],
  display_name : str,
  mode         : str,
  findings     : List[Finding],
) -> None:
  eq_re        = re.compile( r'^(\s*)//(={20,})\s*$' )
  dash_re      = re.compile( r'^(\s*)//(-{20,})\s*$' )
  bad_div_re   = re.compile( r'^(\s*)//([*~+])\2{19,}\s*$' )
  empty_sp_re  = re.compile( r'\(\s+\)|\[\s+\]' )
  fn_tight_re  = re.compile( r'\bfn\s+[a-zA-Z_][a-zA-Z0-9_]*(?:<[^>]*>)?\(([^()\s][^()]*)\)' )
  skip_next    = False

  inline_group: List[Tuple[int, int]] = []  # (lineno, comment_col)

  def _flush_inline_group() -> None:
    if len( inline_group ) >= 2:
      cols = { c for _, c in inline_group }
      if len( cols ) > 1:
        s_ln = inline_group[0][0]
        e_ln = inline_group[-1][0]
        findings.append( Finding(
          display_name, s_ln, inline_group[0][1] + 1, "WARN", "W011",
          f"Consecutive inline '//' comments (lines {s_ln}-{e_ln}) "
          f"are not vertically aligned"
        ) )
    inline_group.clear()

  for idx, ln in enumerate( lines, start=1 ):
    code = code_lines[idx - 1]
    cm   = comments[idx - 1]

    if "#[rustfmt::skip]" in code:
      skip_next = True

    # E001: Tabs
    if "\t" in ln and not in_string[idx - 1]:
      findings.append( Finding(
        display_name, idx, ln.index( "\t" ) + 1, "ERROR", "E001",
        "Tab character used; use 2-space indentation"
      ) )

    # E003: Trailing whitespace
    stripped_right = ln.rstrip( " \t" )
    if len( stripped_right ) != len( ln ):
      findings.append( Finding(
        display_name, idx, len( stripped_right ) + 1, "ERROR", "E003",
        "Trailing whitespace"
      ) )

    # E006: Dividers
    is_divider = False
    if cm is not None and not code.strip():
      m_eq   = eq_re.match( stripped_right )
      m_dash = dash_re.match( stripped_right )
      m_bad  = bad_div_re.match( stripped_right )
      if m_eq:
        is_divider = True
        if len( stripped_right ) != DIVIDER_COL:
          findings.append( Finding(
            display_name, idx, 1, "ERROR", "E006",
            f"Comment banner '//===...' ends at col {len( stripped_right )}; "
            f"expected col {DIVIDER_COL}"
          ) )
      elif m_dash:
        is_divider = True
        if len( stripped_right ) != DIVIDER_COL:
          findings.append( Finding(
            display_name, idx, 1, "ERROR", "E006",
            f"Section divider '//---...' ends at col {len( stripped_right )}; "
            f"expected col {DIVIDER_COL}"
          ) )
      elif m_bad:
        is_divider = True
        ch = m_bad.group( 2 )
        findings.append( Finding(
          display_name, idx, 1, "ERROR", "E006",
          f"Non-standard decorative divider '//{ch * 3}...' used; "
          f"use col-{DIVIDER_COL} '//---...' or '//===...'"
        ) )

    # W010 & W011: Comment spacing, col-74 prose wrap, Tier-3 blank line before
    w011_long = False
    if cm is not None and not is_divider:
      cm_col, cm_txt = cm
      is_doc = cm_txt.startswith( "///" ) or cm_txt.startswith( "//!" )
      if not is_doc and len( cm_txt ) > 2 and cm_txt[2] not in ( " ", "/", "!" ):
        findings.append( Finding(
          display_name, idx, cm_col + 1, "WARN", "W011",
          "Missing space after '//' in comment"
        ) )

      if not code.strip():
        _flush_inline_group()
        # Standalone prose comment > 74 cols
        if len( stripped_right ) > DIVIDER_COL and not _is_special_comment( cm_txt ):
          w011_long = True
          findings.append( Finding(
            display_name, idx, DIVIDER_COL + 1, "WARN", "W011",
            f"Standalone comment length {len( stripped_right )} exceeds "
            f"{DIVIDER_COL}-column limit"
          ) )
        # Tier-3 block comment inside indented function body needs blank line before
        indent = len( ln ) - len( ln.lstrip( " " ) )
        if (
          indent >= 2
          and idx >= 2
          and not is_doc
          and "safety:" not in cm_txt.lower()
        ):
          prev_raw  = lines[idx - 2].rstrip()
          prev_code = code_lines[idx - 2].strip()
          prev_cm   = comments[idx - 2]
          if (
            prev_raw
            and prev_cm is None
            and prev_code
            and not prev_code.endswith( ( "{", "(", "[", "," ) )
            and not prev_code.startswith( "#[" )
          ):
            findings.append( Finding(
              display_name, idx, indent + 1, "WARN", "W010",
              "Missing blank line before standalone block comment"
            ) )
      else:
        # Inline end-of-line comment
        inline_group.append( ( idx, cm_col ) )
    else:
      _flush_inline_group()

    # W001 / W002: Line length (skip string-heavy lines, URLs, dividers, W011-flagged comments)
    length = len( stripped_right )
    is_str_heavy = (
      '""' in code
      or ( '"' in ln and len( re.findall( r'"[^"]{25,}"', ln ) ) > 0 )
      or "http://" in ln
      or "https://" in ln
    )
    if not is_divider and not w011_long and not is_str_heavy and not skip_next:
      if length > HARD_LINE_LIMIT:
        findings.append( Finding(
          display_name, idx, HARD_LINE_LIMIT + 1, "WARN", "W001",
          f"Line length {length} exceeds hard limit ({HARD_LINE_LIMIT})"
        ) )
      elif length > SOFT_LINE_LIMIT:
        findings.append( Finding(
          display_name, idx, SOFT_LINE_LIMIT + 1, "WARN", "W002",
          f"Line length {length} exceeds soft limit ({SOFT_LINE_LIMIT}; "
          f"cbatten target is {DIVIDER_COL})"
        ) )

    # W003: Space inside empty delimiters `( )` or `[ ]`
    m_empty = empty_sp_re.search( code )
    if m_empty:
      findings.append( Finding(
        display_name, idx, m_empty.start() + 1, "WARN", "W003",
        f"Unexpected space inside empty delimiter '{m_empty.group( 0 )}'"
      ) )

    # W004: Classic mode inner space inside non-empty `fn` signatures
    if mode == "classic":
      m_fn = fn_tight_re.search( code )
      if m_fn:
        inner = m_fn.group( 1 )
        if not inner.endswith( " " ) or not inner.startswith( " " ):
          # Avoid flagging single-line `&self` / `&mut self` if user keeps tight,
          # flag multi-arg or typed parameter signatures cleanly.
          if ":" in inner or "," in inner:
            findings.append( Finding(
              display_name, idx, m_fn.start( 1 ), "WARN", "W004",
              "Classic cbatten mode: add inner spaces inside non-empty 'fn( ... )'"
            ) )

    if skip_next and code.strip() and not code.strip().startswith( "#[" ):
      skip_next = False

  _flush_inline_group()

#-------------------------------------------------------------------------
# E002: 2-Space Block Indentation Check
#-------------------------------------------------------------------------

def _check_indentation(
  lines        : List[str],
  code_lines   : List[str],
  in_string    : List[bool],
  display_name : str,
  findings     : List[Finding],
) -> None:
  prev_indent  = 0
  prev_opened  = False

  for idx, ln in enumerate( lines, start=1 ):
    if in_string[idx - 1]:
      continue
    stripped = ln.lstrip( " " )
    if not stripped or stripped.startswith( "//" ):
      continue
    indent = len( ln ) - len( stripped )
    code   = code_lines[idx - 1].rstrip()

    if prev_opened and indent - prev_indent == 4:
      findings.append( Finding(
        display_name, idx, 1, "ERROR", "E002",
        f"4-space block indentation detected (indent {prev_indent} -> {indent}); "
        f"use 2-space indentation"
      ) )

    prev_indent = indent
    prev_opened = code.endswith( "{" )

#-------------------------------------------------------------------------
# W005: Import (`use`) Group Ordering
#-------------------------------------------------------------------------

def _check_imports(
  code_lines   : List[str],
  display_name : str,
  findings     : List[Finding],
) -> None:
  use_re   = re.compile( r'^(?:pub(?:\([^)]*\))?\s+)?use\s+([^;]+)' )
  last_grp = -1
  in_top   = True

  for idx, code in enumerate( code_lines, start=1 ):
    s = code.strip()
    if not s:
      continue
    if s.startswith( ( "mod ", "#[", "pub mod ", "extern crate " ) ):
      continue
    m = use_re.match( s )
    if m and in_top:
      grp = _use_group( m.group( 1 ) )
      if grp < last_grp:
        findings.append( Finding(
          display_name, idx, 1, "WARN", "W005",
          "Import out of cbatten Rust order "
          "(std/core -> external crates -> crate/super)"
        ) )
      else:
        last_grp = grp
    elif not s.startswith( ( "}", "{", ")", "," ) ):
      # Stop top-level import scan once non-import declarations begin
      if re.match( r'^(?:pub\s+)?(?:fn|struct|enum|impl|trait|const|static|type)\b', s ):
        in_top = False

#-------------------------------------------------------------------------
# W006: Vertical Alignment (`let`, `const`, struct fields `:`, `match` `=>`)
#-------------------------------------------------------------------------

def _check_alignment(
  lines        : List[str],
  code_lines   : List[str],
  comments     : List[Optional[Tuple[int, str]]],
  display_name : str,
  findings     : List[Finding],
) -> None:
  let_re   = re.compile( r'^(\s*)let\s+(?:mut\s+)?([a-zA-Z_][a-zA-Z0-9_]*)\s*(=)(?!=)' )
  const_re = re.compile( r'^(\s*)(?:pub\s+)?const\s+([A-Z0-9_]+)\s*(:)' )
  arm_re   = re.compile( r'^(\s*)([^/][^=]*?)\s*(=>)\s*(.+)$' )

  def _check_group(
    group   : List[Tuple[int, int, int, int]],  # (lineno, op_col, lhs_len, line_len)
    label   : str,
  ) -> None:
    if len( group ) < 2:
      return
    cols = { op_c for _, op_c, _, _ in group }
    if len( cols ) <= 1:
      return
    lhs_lens = [ ll for _, _, ll, _ in group ]
    if max( lhs_lens ) - min( lhs_lens ) > 20:
      return
    # Skip if aligning to max lhs would push a line past SOFT_LINE_LIMIT
    max_op = max( op_c for _, op_c, _, _ in group )
    for _, op_c, _, ln_len in group:
      if ln_len + ( max_op - op_c ) > SOFT_LINE_LIMIT:
        return
    s_ln = group[0][0]
    e_ln = group[-1][0]
    findings.append( Finding(
      display_name, s_ln, group[0][1] + 1, "WARN", "W006",
      f"Consecutive {label} (lines {s_ln}-{e_ln}) are not vertically aligned"
    ) )

  # 1. Consecutive `let x = ...;` (simple untyped single-line bindings)
  let_grp: List[Tuple[int, int, int, int]] = []
  let_ind: Optional[int]                   = None

  # 2. Consecutive `const X: ... = ...;`
  const_grp: List[Tuple[int, int, int, int]] = []
  const_ind: Optional[int]                   = None

  # 3. Consecutive single-line `match` arms `Pat => expr,`
  arm_grp: List[Tuple[int, int, int, int]] = []
  arm_ind: Optional[int]                   = None

  for idx, ln in enumerate( lines, start=1 ):
    code = code_lines[idx - 1].rstrip()
    s    = code.strip()

    # Blank line or comment breaks all alignment groups
    if not s:
      _check_group( let_grp,   "'let' assignments" )
      _check_group( const_grp, "'const' declarations" )
      _check_group( arm_grp,   "'match' arms ('=>')" )
      let_grp.clear();   let_ind   = None
      const_grp.clear(); const_ind = None
      arm_grp.clear();   arm_ind   = None
      continue

    # `let` group
    m_let = let_re.match( code )
    if m_let and code.endswith( ";" ) and "{" not in code:
      ind = len( m_let.group( 1 ) )
      if let_ind is not None and ind != let_ind:
        _check_group( let_grp, "'let' assignments" )
        let_grp.clear()
      let_ind = ind
      let_grp.append( ( idx, m_let.start( 3 ), len( m_let.group( 2 ) ), len( ln.rstrip() ) ) )
    else:
      _check_group( let_grp, "'let' assignments" )
      let_grp.clear()
      let_ind = None

    # `const` group
    m_const = const_re.match( code )
    if m_const and code.endswith( ";" ):
      ind = len( m_const.group( 1 ) )
      if const_ind is not None and ind != const_ind:
        _check_group( const_grp, "'const' declarations" )
        const_grp.clear()
      const_ind = ind
      const_grp.append( ( idx, m_const.start( 3 ), len( m_const.group( 2 ) ), len( ln.rstrip() ) ) )
    else:
      _check_group( const_grp, "'const' declarations" )
      const_grp.clear()
      const_ind = None

    # `match` arm group (single-line arms ending with `,`, not opening `{`)
    m_arm = arm_re.match( code )
    if (
      m_arm
      and code.endswith( "," )
      and not m_arm.group( 4 ).strip().startswith( "{" )
      and "{" not in m_arm.group( 2 )
    ):
      ind = len( m_arm.group( 1 ) )
      if arm_ind is not None and ind != arm_ind:
        _check_group( arm_grp, "'match' arms ('=>')" )
        arm_grp.clear()
      arm_ind = ind
      pat_len = len( m_arm.group( 2 ).strip() )
      arm_grp.append( ( idx, m_arm.start( 3 ), pat_len, len( ln.rstrip() ) ) )
    else:
      _check_group( arm_grp, "'match' arms ('=>')" )
      arm_grp.clear()
      arm_ind = None

  _check_group( let_grp,   "'let' assignments" )
  _check_group( const_grp, "'const' declarations" )
  _check_group( arm_grp,   "'match' arms ('=>')" )

#-------------------------------------------------------------------------
# E005, W008, W009: Rust Safety & PyO3 Idiom Checks
#-------------------------------------------------------------------------

def _check_rust_idioms(
  lines        : List[str],
  code_lines   : List[str],
  comments     : List[Optional[Tuple[int, str]]],
  display_name : str,
  findings     : List[Finding],
) -> None:
  unsafe_re       = re.compile( r'\bunsafe\b\s*(?:\{|fn\b|impl\b)' )
  unused_paren_re = re.compile( r'\b(?:if|while)\s+\(([^()]+)\)\s*\{' )
  unwrap_re       = re.compile( r'\.(?:unwrap|expect)\s*\(' )

  in_py_block     = False
  py_brace_depth  = 0
  pending_py_attr = False
  in_test_mod     = False

  for idx, code in enumerate( code_lines, start=1 ):
    s = code.strip()
    if "#[cfg(test)]" in s:
      in_test_mod = True

    if "#[pymethods]" in s or "#[pyfunction]" in s:
      pending_py_attr = True

    if pending_py_attr and "{" in code:
      in_py_block     = True
      pending_py_attr = False
      py_brace_depth  = code.count( "{" ) - code.count( "}" )
      if py_brace_depth <= 0:
        in_py_block = False
    elif in_py_block:
      py_brace_depth += code.count( "{" ) - code.count( "}" )
      if py_brace_depth <= 0:
        in_py_block = False

    # E005: `unsafe` requires a `// SAFETY:` comment on the same line or within 3 lines above
    m_u = unsafe_re.search( code )
    if m_u:
      has_safety = False
      for look in range( max( 0, idx - 4 ), idx ):
        cm = comments[look]
        if cm is not None and "safety:" in cm[1].lower():
          has_safety = True
          break
      if not has_safety:
        findings.append( Finding(
          display_name, idx, m_u.start() + 1, "ERROR", "E005",
          "'unsafe' block/fn missing preceding '// SAFETY: ...' justification comment"
        ) )

    # W008: Unnecessary outer parens in `if ( cond ) {` or `while ( cond ) {`
    m_p = unused_paren_re.search( code )
    if m_p:
      findings.append( Finding(
        display_name, idx, m_p.start() + 1, "WARN", "W008",
        "Unnecessary outer parentheses around 'if'/'while' condition (rustc unused_parens)"
      ) )

    # W009: `.unwrap()` / `.expect()` inside PyO3 FFI blocks (outside #[cfg(test)])
    if in_py_block and not in_test_mod:
      m_unw = unwrap_re.search( code )
      if m_unw:
        findings.append( Finding(
          display_name, idx, m_unw.start() + 1, "WARN", "W009",
          "Avoid panicking '.unwrap()'/'.expect()' in PyO3 FFI code; return PyResult"
        ) )

#-------------------------------------------------------------------------
# Output Formatting & CLI Entrypoint
#-------------------------------------------------------------------------

def print_text_report(
  findings    : List[Finding],
  total_files : int,
  git_mode    : bool,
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
      f"Checked {total_files} Rust file(s): "
      f"{err_chg} changed ERROR(s), {warn_chg} changed WARN(s) | "
      f"total {err_all} ERROR(s), {warn_all} WARN(s)"
    )
  else:
    print(
      f"Checked {total_files} Rust file(s): {err_all} ERROR(s), {warn_all} WARN(s)"
    )

def main( argv: Optional[Sequence[str]] = None ) -> int:
  parser = argparse.ArgumentParser(
    description="Check Rust files against cbatten / BRG coding style."
  )
  parser.add_argument(
    "paths", nargs="*",
    help="Rust files or directories to check (omitted with --git-diff)."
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
    "--mode", choices=[ "classic", "rustfmt" ], default="classic",
    help="Paren spacing style: 'classic' (inner spaces) or 'rustfmt' (tight)."
  )
  parser.add_argument(
    "--severity", choices=[ "all", "error", "warn" ], default="all",
    help="Severity filter to report (default: all)."
  )
  parser.add_argument(
    "--ignore", default="",
    help="Comma-separated rule codes to ignore (e.g. 'W002,W004')."
  )
  parser.add_argument(
    "--strict", action="store_true",
    help="Exit with code 1 if any warnings are reported."
  )
  parser.add_argument(
    "--format", choices=[ "text", "json" ], default="text",
    help="Output format (default: text)."
  )

  args         = parser.parse_args( argv )
  ignore_codes = { c.strip().upper() for c in args.ignore.split( "," ) if c.strip() }

  if not args.paths and not args.git_diff:
    parser.error( "Provide one or more paths or --git-diff <range>." )

  git_mode    = args.git_diff is not None
  changed_map : Dict[Path, Set[int]] = {}
  added_files : Set[Path]            = set()
  targets     : List[Tuple[Path, str]] = []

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

  span_re      = re.compile( r'\(lines (\d+)-(\d+)\)' )
  all_findings : List[Finding] = []
  for abs_p, disp in targets:
    file_findings = check_file( abs_p, disp, mode=args.mode )
    if git_mode:
      chg_lines = changed_map.get( abs_p, set() )
      is_new    = abs_p in added_files
      for f in file_findings:
        if is_new or ( f.line in chg_lines ):
          f.changed = True
        else:
          m_span = span_re.search( f.message )
          if m_span:
            s_ln      = int( m_span.group( 1 ) )
            e_ln      = int( m_span.group( 2 ) )
            f.changed = any( ln in chg_lines for ln in range( s_ln, e_ln + 1 ) )
          else:
            f.changed = False
    all_findings.extend( file_findings )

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
