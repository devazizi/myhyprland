#!/usr/bin/env bash
# KDE-style screenshots for Hyprland.
#   screenshot.sh screen   focused monitor
#   screenshot.sh window   active window
#   screenshot.sh area     drag to select a region (Esc cancels)
#   screenshot.sh all      every monitor
# Saves to ~/Pictures/Screenshots with Spectacle-style names, copies the
# image to the clipboard and shows a notification.
set -euo pipefail

mode="${1:-area}"
dir="${SCREENSHOT_DIR:-$HOME/Pictures/Screenshots}"
mkdir -p "$dir"
file="$dir/Screenshot_$(date +%Y%m%d_%H%M%S).png"

case "$mode" in
  screen)
    output=$(hyprctl monitors -j | jq -r '.[] | select(.focused) | .name')
    [ -n "$output" ] || { notify-send -a Screenshot "Screenshot" "No focused monitor"; exit 1; }
    grim -o "$output" "$file"
    ;;
  window)
    geom=$(hyprctl activewindow -j | jq -r 'if .at then "\(.at[0]),\(.at[1]) \(.size[0])x\(.size[1])" else empty end')
    [ -n "$geom" ] || { notify-send -a Screenshot "Screenshot" "No active window"; exit 1; }
    grim -g "$geom" "$file"
    ;;
  area)
    # slurp exits non-zero when the selection is cancelled with Esc.
    geom=$(slurp -d -b '#4f5b6233' -c '#35a77cff' -s '#00000000' -w 2) || exit 0
    grim -g "$geom" "$file"
    ;;
  all)
    grim "$file"
    ;;
  *)
    echo "usage: $0 {screen|window|area|all}" >&2
    exit 2
    ;;
esac

wl-copy --type image/png < "$file"
notify-send -a Screenshot -i "$file" "Screenshot saved" "$(basename "$file") (copied to clipboard)"
