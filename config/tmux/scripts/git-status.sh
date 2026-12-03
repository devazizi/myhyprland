#!/usr/bin/env bash
# Git branch pill for the tmux status bar. Arg 1: directory.
cd "${1:-.}" 2>/dev/null || exit 0
branch=$(git branch --show-current 2>/dev/null) || exit 0
[ -n "$branch" ] || branch=$(git rev-parse --short HEAD 2>/dev/null) || exit 0
. "$(dirname "$0")/_palette.sh"
if [ -n "$(git status --porcelain --untracked-files=no 2>/dev/null | head -n1)" ]; then
  pill "$C_yellow" "$C_yellow_soft" "" "$branch "
else
  pill "$C_purple" "$C_purple_soft" "" "$branch"
fi
