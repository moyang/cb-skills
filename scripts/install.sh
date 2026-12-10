#!/usr/bin/env bash
set -euo pipefail

# Install cb-skills into Antigravity (plugin or global skills), Claude Code, or a project workspace.
# Usage:
#   ./scripts/install.sh [--target antigravity-plugin|antigravity-skills|claude|workspace] [--workspace DIR] [--skip-npm]

TARGET="antigravity-plugin"
WORKSPACE_DIR="$(pwd)"
SKIP_NPM=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      TARGET="$2"; shift 2 ;;
    --workspace)
      WORKSPACE_DIR="$2"; shift 2 ;;
    --skip-npm)
      SKIP_NPM=1; shift ;;
    -h|--help)
      sed -n '3,8p' "$0"; exit 0 ;;
    *)
      echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
SKILLS_SRC="${REPO_ROOT}/skills"

install_node_deps() {
  local skill_dir="$1"
  local scripts_dir="${skill_dir}/scripts"
  if [[ "$SKIP_NPM" -eq 1 || ! -f "${scripts_dir}/package.json" ]]; then
    return
  fi
  if ! command -v npm >/dev/null 2>&1; then
    echo "Warning: npm not found on PATH; skipping @resvg/resvg-js install in ${scripts_dir} (Inkscape fallback still works)." >&2
    return
  fi
  echo "Installing Node renderer dependencies in ${scripts_dir} ..."
  (cd "${scripts_dir}" && npm install --no-audit --no-fund)
}

copy_clean_dir() {
  local src="$1"
  local dst="$2"
  rm -rf "$dst"
  mkdir -p "$dst"
  tar -C "$src" --exclude='node_modules' --exclude='__pycache__' -cf - . | tar -C "$dst" -xf -
}

case "$TARGET" in
  antigravity-plugin)
    DEST="${HOME}/.gemini/config/plugins/cb-skills"
    echo "Installing cb-skills Antigravity plugin -> ${DEST}"
    rm -rf "$DEST"
    mkdir -p "$DEST"
    for item in plugin.json README.md LICENSE; do
      [[ -f "${REPO_ROOT}/${item}" ]] && cp "${REPO_ROOT}/${item}" "${DEST}/${item}"
    done
    for dir in assets resources skills; do
      [[ -d "${REPO_ROOT}/${dir}" ]] && copy_clean_dir "${REPO_ROOT}/${dir}" "${DEST}/${dir}"
    done
    for skill in "${DEST}/skills"/*; do
      [[ -d "$skill" ]] && install_node_deps "$skill"
    done
    ;;
  antigravity-skills)
    BASE="${HOME}/.gemini/config/skills"
    mkdir -p "$BASE"
    for skill in "${SKILLS_SRC}"/*; do
      [[ -d "$skill" ]] || continue
      name="$(basename "$skill")"
      echo "Installing skill '${name}' -> ${BASE}/${name}"
      copy_clean_dir "$skill" "${BASE}/${name}"
      install_node_deps "${BASE}/${name}"
    done
    ;;
  claude)
    BASE="${HOME}/.claude/skills"
    mkdir -p "$BASE"
    for skill in "${SKILLS_SRC}"/*; do
      [[ -d "$skill" ]] || continue
      name="$(basename "$skill")"
      echo "Installing skill '${name}' -> ${BASE}/${name}"
      copy_clean_dir "$skill" "${BASE}/${name}"
      install_node_deps "${BASE}/${name}"
    done
    ;;
  workspace)
    BASE="${WORKSPACE_DIR}/.agents/skills"
    mkdir -p "$BASE"
    for skill in "${SKILLS_SRC}"/*; do
      [[ -d "$skill" ]] || continue
      name="$(basename "$skill")"
      echo "Installing skill '${name}' -> ${BASE}/${name}"
      copy_clean_dir "$skill" "${BASE}/${name}"
      install_node_deps "${BASE}/${name}"
    done
    ;;
  *)
    echo "Unsupported --target: ${TARGET}" >&2
    exit 1
    ;;
esac

echo "Done! Refresh or restart your agent session to pick up newly installed skills."
