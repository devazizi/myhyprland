#!/usr/bin/env bash
# Switch every monitor to a random wallpaper with an animated awww
# transition. The focused monitor's transition grows out from the mouse
# cursor; other monitors grow from the center.
#
# Landscape monitors use images in $WALLPAPER_DIR (default
# ~/Pictures/wallpapers). Rotated (portrait) monitors use
# $WALLPAPER_DIR/portrait when it has images. Falls back to Hyprland's
# bundled wallpapers when nothing is found.
#
# Theme-aware: images whose name contains "-light" or "-dark" are only used
# in that theme (state file written by theme.py); untagged images suit both.
set -euo pipefail

dir="${WALLPAPER_DIR:-$HOME/Pictures/wallpapers}"

list_images() {
  find "$@" -maxdepth 1 -type f \
    \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' -o -iname '*.gif' \) \
    ! -iname 'lock*' 2>/dev/null || true
}

state_dir="${XDG_STATE_HOME:-$HOME/.local/state}/alihypr"

if [ "${1:-}" = "watch" ]; then
  interval="${2:-600}"
  mkdir -p "$state_dir"
  pidfile="$state_dir/wallpaper-watch.pid"
  if [ -f "$pidfile" ]; then
    old_pid=$(cat "$pidfile" 2>/dev/null || true)
    if [ -n "$old_pid" ] && [ "$old_pid" != "$$" ] && kill -0 "$old_pid" 2>/dev/null; then
      kill "$old_pid" 2>/dev/null || true
    fi
  fi
  echo "$$" > "$pidfile"
  trap 'rm -f "$pidfile"' EXIT

  # Wait for awww-daemon to become ready before setting the initial wallpaper.
  for _ in $(seq 1 30); do
    awww query >/dev/null 2>&1 && break
    sleep 0.5
  done
  "$0" || true
  while pgrep -x awww-daemon >/dev/null 2>&1; do
    sleep "$interval"
    pgrep -x awww-daemon >/dev/null 2>&1 || break
    "$0" || true
  done
  exit 0
fi

theme=$(cat "$state_dir/theme-mode" 2>/dev/null || cat "$state_dir/theme" 2>/dev/null || echo light)
[ "$theme" = dark ] || theme=light
other=light; [ "$theme" = light ] && other=dark
# Drop images tagged with the other theme.
for_theme() { grep -viE -- "-${other}([.-]|$)" || true; }

mapfile -t landscape < <(list_images "$dir" | for_theme)
mapfile -t portrait < <(list_images "$dir/portrait" | for_theme)
[ "${#landscape[@]}" -gt 0 ] || mapfile -t landscape < <(list_images /usr/share/hypr)
[ "${#portrait[@]}" -gt 0 ] || portrait=("${landscape[@]}")
[ "${#landscape[@]}" -gt 0 ] || { echo "No wallpapers found in $dir" >&2; exit 1; }

if [ "${1:-}" = "menu" ]; then
  chosen=$(printf '%s\n' "${landscape[@]}" | xargs -n1 basename | sort |
    rofi -dmenu -i -p "Wallpaper" -theme-str 'window {width: 420px;} listview {lines: 8;}') || exit 0
  [ -n "$chosen" ] || exit 0
  chosen_path="$dir/$chosen"
  [ -f "$chosen_path" ] || exit 1
  read -r cx cy < <(hyprctl cursorpos 2>/dev/null | tr -d ',' || echo "0 0")
  [[ "${cx:-}" =~ ^-?[0-9]+$ && "${cy:-}" =~ ^-?[0-9]+$ ]] || { cx=0; cy=0; }
  monitors_json=$(hyprctl monitors -j 2>/dev/null || true)
  [ -n "$monitors_json" ] || exit 0
  printf '%s' "$monitors_json" | jq -r '.[] | "\(.name) \(.x) \(.y) \(.focused)"' |
  while read -r name mx my focused; do
    pos="center"
    if [ "$focused" = "true" ] && [[ "${mx:-}" =~ ^-?[0-9]+$ && "${my:-}" =~ ^-?[0-9]+$ ]]; then
      pos="$((cx - mx)),$((cy - my))"
    fi
    awww img -o "$name" "$chosen_path" \
      --transition-type grow \
      --transition-pos "$pos" --invert-y \
      --transition-duration 1.5 \
      --transition-fps 60 \
      --transition-bezier .43,1.19,1,.4 &
  done
  wait
  exit 0
fi

# Pick a random image, avoiding the one already shown on that output.
pick() {
  local output=$1; shift
  local current
  current=$(awww query 2>/dev/null | awk -v o="$output:" '$2 == o' | sed -n 's/.*image: //p' || true)
  local img
  img=$(printf '%s\n' "$@" | grep -vxF "${current:-}" | shuf -n1 || true)
  echo "${img:-$1}"
}

read -r cx cy < <(hyprctl cursorpos 2>/dev/null | tr -d ',' || echo "0 0")
[[ "${cx:-}" =~ ^-?[0-9]+$ && "${cy:-}" =~ ^-?[0-9]+$ ]] || { cx=0; cy=0; }

monitors_json=$(hyprctl monitors -j 2>/dev/null || true)
[ -n "$monitors_json" ] || exit 0
printf '%s' "$monitors_json" | jq -r '.[] | "\(.name) \(.transform) \(.x) \(.y) \(.focused)"' |
while read -r name transform mx my focused; do
  if (( transform % 2 == 1 )); then
    img=$(pick "$name" "${portrait[@]}")
  else
    img=$(pick "$name" "${landscape[@]}")
  fi

  pos="center"
  if [ "$focused" = "true" ] && [[ "${mx:-}" =~ ^-?[0-9]+$ && "${my:-}" =~ ^-?[0-9]+$ ]]; then
    # Cursor position relative to this monitor; hyprctl's origin is top-left.
    pos="$((cx - mx)),$((cy - my))"
  fi

  awww img -o "$name" "$img" \
    --transition-type grow \
    --transition-pos "$pos" --invert-y \
    --transition-duration 1.5 \
    --transition-fps 60 \
    --transition-bezier .43,1.19,1,.4 &
done
wait
