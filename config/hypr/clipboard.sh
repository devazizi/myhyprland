#!/usr/bin/env bash
# Clipboard history picker (cliphist + rofi).
#   clipboard.sh         pick an entry and copy it back to the clipboard
#   clipboard.sh delete  pick an entry and remove it from history
#   clipboard.sh wipe    clear the whole history
set -euo pipefail

command -v cliphist >/dev/null || {
  notify-send -a Clipboard "Clipboard" "cliphist is not installed"
  exit 1
}

pick() {
  # -display-columns 2 hides cliphist's numeric id column.
  cliphist list | rofi -dmenu -i -p "$1" -display-columns 2 \
    -theme-str 'window {width: 640px;} listview {lines: 12;}'
}

case "${1:-copy}" in
  copy)
    entry=$(pick "Clipboard") || exit 0
    printf '%s' "$entry" | cliphist decode | wl-copy
    ;;
  delete)
    entry=$(pick "Delete") || exit 0
    printf '%s' "$entry" | cliphist delete
    ;;
  wipe)
    cliphist wipe
    notify-send -a Clipboard "Clipboard" "History cleared"
    ;;
  *)
    echo "usage: $0 [copy|delete|wipe]" >&2
    exit 2
    ;;
esac
