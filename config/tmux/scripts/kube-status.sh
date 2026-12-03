#!/usr/bin/env bash
# Kube context/namespace pill for the tmux status bar.
# Arg 1: regex; matching contexts are drawn red.
command -v kubectl >/dev/null || exit 0
ctx=$(kubectl config current-context 2>/dev/null) || exit 0
ns=$(kubectl config view --minify -o jsonpath='{..namespace}' 2>/dev/null)
. "$(dirname "$0")/_palette.sh"
if [ -n "${1:-}" ] && [[ $ctx =~ $1 ]]; then c=$C_red; s=$C_red_soft; else c=$C_blue; s=$C_blue_soft; fi
pill "$c" "$s" "󱃾" "#[bold]$ctx#[nobold,fg=$C_overlay]/${ns:-default}"
