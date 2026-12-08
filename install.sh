#!/usr/bin/env bash
# Install skills from this repo into Claude Code.
#
# Usage:
#   ./install.sh [options] [all | technical | non-technical | <skill-name>...]
#
# Options:
#   --link        Symlink skills instead of copying, so `git pull` updates them
#   --dest DIR    Install into DIR (default: ~/.claude/skills; use
#                 <project>/.claude/skills for one project only)
#   --force       Replace a skill that already exists at the destination
#   --list        List the available skills and exit
#   -h, --help    Show this help
#
# With no selection, installs everything.

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CATEGORIES="technical non-technical"
DEST="$HOME/.claude/skills"
MODE="copy"
FORCE=0
SELECTION=""

usage() { sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'; }

skill_dirs() {
  # Print the path of every skill folder in the given category.
  local category="$1" dir
  for dir in "$REPO_DIR/$category"/*/; do
    [ -f "$dir/SKILL.md" ] && printf '%s\n' "${dir%/}"
  done
  return 0
}

find_skill() {
  local name="$1" category
  for category in $CATEGORIES; do
    if [ -f "$REPO_DIR/$category/$name/SKILL.md" ]; then
      printf '%s\n' "$REPO_DIR/$category/$name"
      return 0
    fi
  done
  return 1
}

while [ $# -gt 0 ]; do
  case "$1" in
    --link) MODE="link" ;;
    --force) FORCE=1 ;;
    --dest)
      [ $# -ge 2 ] || { echo "--dest needs a directory" >&2; exit 2; }
      DEST="$2"; shift ;;
    --list)
      for category in $CATEGORIES; do
        echo "$category:"
        skill_dirs "$category" | while read -r dir; do echo "  $(basename "$dir")"; done
      done
      exit 0 ;;
    -h|--help) usage; exit 0 ;;
    -*) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
    *) SELECTION="$SELECTION $1" ;;
  esac
  shift
done

[ -n "$SELECTION" ] || SELECTION="all"

# Resolve the selection into a list of skill folders (an array, so paths
# with spaces survive).
TARGETS=()
add_category() {
  local dir
  while IFS= read -r dir; do TARGETS+=("$dir"); done < <(skill_dirs "$1")
}
for item in $SELECTION; do
  case "$item" in
    all) for category in $CATEGORIES; do add_category "$category"; done ;;
    technical|non-technical) add_category "$item" ;;
    *)
      path="$(find_skill "$item")" || { echo "No skill named '$item'. Run ./install.sh --list" >&2; exit 1; }
      TARGETS+=("$path") ;;
  esac
done

mkdir -p "$DEST"
installed=0; skipped=0
for src in "${TARGETS[@]}"; do
  name="$(basename "$src")"
  target="$DEST/$name"
  if [ -e "$target" ] || [ -L "$target" ]; then
    if [ "$FORCE" -eq 1 ]; then
      rm -rf "$target"
    else
      echo "skip     $name (already in $DEST; use --force to replace)"
      skipped=$((skipped + 1))
      continue
    fi
  fi
  if [ "$MODE" = "link" ]; then
    ln -s "$src" "$target"
    echo "linked   $name"
  else
    cp -R "$src" "$target"
    echo "copied   $name"
  fi
  installed=$((installed + 1))
done

echo
echo "$installed installed, $skipped skipped, in $DEST"
[ "$installed" -eq 0 ] || echo "Start a new Claude Code session to load them."
