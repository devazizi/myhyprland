#!/usr/bin/env bash
# Brightness control for laptop backlight (brightnessctl) and external monitors (ddcutil / DDC/CI).
#
#   brightness.sh [--target focused|internal|external] [--rescan] up [STEP]
#   brightness.sh [--target focused|internal|external] [--rescan] down [STEP]
#   brightness.sh [--target focused|internal|external] [--rescan] set PCT
#   brightness.sh [--target focused|internal|external] [--rescan] get
#   brightness.sh [--rescan] bus
#
# Default target is "focused": adjusts the internal backlight when an eDP panel
# is focused, or the external monitor via DDC/CI otherwise (falling back to the
# internal backlight if ddcutil is missing or the display does not expose DDC/CI).
set -euo pipefail

state_dir="${XDG_STATE_HOME:-$HOME/.local/state}/alihypr"
bus_cache="$state_dir/ddc-bus"
val_cache="$state_dir/ddc-brightness"
lock_file="$state_dir/ddc.lock"
cache_ttl=5

target="focused"
rescan=0

usage() {
  sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//' >&2
  exit 2
}

while [ $# -gt 0 ]; do
  case "$1" in
    --target)
      [ $# -ge 2 ] || usage
      target="$2"
      shift 2
      ;;
    --target=*)
      target="${1#*=}"
      shift
      ;;
    --rescan)
      rescan=1
      shift
      ;;
    -h|--help)
      usage
      ;;
    --)
      shift
      break
      ;;
    *)
      break
      ;;
  esac
done

cmd="${1:-get}"
arg="${2:-}"

case "$target" in
  focused|internal|external) ;;
  *) echo "brightness.sh: invalid target '$target'" >&2; exit 2 ;;
esac

focused_monitor() {
  command -v hyprctl >/dev/null 2>&1 && command -v jq >/dev/null 2>&1 || return 0
  hyprctl monitors -j 2>/dev/null | jq -r '.[] | select(.focused) | .name' 2>/dev/null | head -n1 || true
}

detect_bus() {
  command -v ddcutil >/dev/null 2>&1 || return 1
  mkdir -p "$state_dir"
  if [ "$rescan" -eq 0 ] && [ -s "$bus_cache" ]; then
    cat "$bus_cache"
    return 0
  fi
  local bus
  bus=$(ddcutil detect --brief 2>/dev/null | awk '
    /^Display [0-9]+/ { in_disp=1; skip=0; b="" }
    /^Invalid display/ { in_disp=0; skip=1; b="" }
    in_disp && /DRM connector:.*eDP/ { skip=1 }
    in_disp && /I2C bus:/ {
      if (match($0, /\/dev\/i2c-([0-9]+)/, m)) b=m[1]
    }
    in_disp && !skip && b != "" && /Monitor:/ { print b; exit }
    END { }
  ' || true)
  [ -n "$bus" ] || return 1
  printf '%s\n' "$bus" > "$bus_cache"
  echo "$bus"
}

read_ext_raw() {
  local bus="$1" force="${2:-0}" now cached_bus cached_cur cached_max cached_ts out cur max
  now=$(date +%s)
  if [ "$force" -eq 0 ] && [ -s "$val_cache" ]; then
    read -r cached_bus cached_cur cached_max cached_ts < "$val_cache" || true
    if [ "${cached_bus:-}" = "$bus" ] && [[ "${cached_cur:-}" =~ ^[0-9]+$ ]] \
       && [[ "${cached_max:-}" =~ ^[0-9]+$ ]] && [ "$cached_max" -gt 0 ] \
       && [[ "${cached_ts:-}" =~ ^[0-9]+$ ]] && [ $((now - cached_ts)) -lt "$cache_ttl" ]; then
      echo "$cached_cur $cached_max"
      return 0
    fi
  fi
  out=$(ddcutil --bus "$bus" getvcp 10 --terse 2>/dev/null) || return 1
  read -r _ _ _ cur max <<< "$out"
  [[ "${cur:-}" =~ ^[0-9]+$ && "${max:-}" =~ ^[0-9]+$ && "$max" -gt 0 ]] || return 1
  printf '%s %s %s %s\n' "$bus" "$cur" "$max" "$now" > "$val_cache"
  echo "$cur $max"
}

with_ext_bus() {
  # Sets global EXT_BUS, retrying once with a fresh detect if cached read fails.
  local fn="$1"; shift
  EXT_BUS=$(detect_bus) || return 1
  if "$fn" "$EXT_BUS" "$@"; then
    return 0
  fi
  if [ "$rescan" -eq 0 ]; then
    rescan=1
    rm -f "$bus_cache" "$val_cache"
    EXT_BUS=$(detect_bus) || return 1
    "$fn" "$EXT_BUS" "$@"
    return $?
  fi
  return 1
}

show_ext_osd() {
  local pct="$1" mon="$2"
  command -v swayosd-client >/dev/null 2>&1 || return 0
  pgrep -x swayosd-server >/dev/null 2>&1 || return 0
  local prog
  prog=$(awk -v p="$pct" 'BEGIN { printf "%.2f", p / 100 }')
  if [ -n "$mon" ] && [[ "$mon" != eDP-* ]]; then
    swayosd-client --monitor "$mon" \
      --custom-icon display-brightness-symbolic \
      --custom-progress "$prog" \
      --custom-progress-text "External ${pct}%" >/dev/null 2>&1 || true
  else
    swayosd-client \
      --custom-icon display-brightness-symbolic \
      --custom-progress "$prog" \
      --custom-progress-text "External ${pct}%" >/dev/null 2>&1 || true
  fi
}

internal_get() {
  brightnessctl -m 2>/dev/null | awk -F, '{ gsub("%", "", $4); print $4 }'
}

internal_set() {
  local pct="$1"
  [ "$pct" -lt 1 ] && pct=1
  [ "$pct" -gt 100 ] && pct=100
  brightnessctl -q set "${pct}%"
}

internal_step() {
  local dir="$1" step="$2"
  if command -v swayosd-client >/dev/null 2>&1 && pgrep -x swayosd-server >/dev/null 2>&1; then
    local sign="+"
    [ "$dir" = "down" ] && sign="-"
    swayosd-client --brightness "${sign}${step}" >/dev/null 2>&1 && return 0
  fi
  if [ "$dir" = "up" ]; then
    brightnessctl -e4 -n2 set "${step}%+" >/dev/null
  else
    brightnessctl -e4 -n2 set "${step}%-" >/dev/null
  fi
}

ext_get_on_bus() {
  local bus="$1" cur max
  read -r cur max < <(read_ext_raw "$bus" 1) || return 1
  echo $(( (cur * 100 + max / 2) / max ))
}

ext_set_on_bus() {
  local bus="$1" pct="$2" mon="$3" cur max raw now
  [ "$pct" -lt 1 ] && pct=1
  [ "$pct" -gt 100 ] && pct=100
  if read -r cur max < <(read_ext_raw "$bus" 0); then
    :
  else
    max=100
  fi
  raw=$(( (pct * max + 50) / 100 ))
  [ "$raw" -lt 0 ] && raw=0
  [ "$raw" -gt "$max" ] && raw="$max"
  ddcutil --bus "$bus" setvcp 10 "$raw" --noverify >/dev/null 2>&1 || return 1
  now=$(date +%s)
  printf '%s %s %s %s\n' "$bus" "$raw" "$max" "$now" > "$val_cache"
  show_ext_osd "$pct" "$mon"
}

ext_step_on_bus() {
  local bus="$1" dir="$2" step="$3" mon="$4" cur max pct
  read -r cur max < <(read_ext_raw "$bus" 0) || return 1
  pct=$(( (cur * 100 + max / 2) / max ))
  if [ "$dir" = "up" ]; then
    pct=$((pct + step))
  else
    pct=$((pct - step))
  fi
  ext_set_on_bus "$bus" "$pct" "$mon"
}

if [ "$cmd" = "bus" ]; then
  detect_bus
  exit $?
fi

mon=""
if [ "$target" = "focused" ]; then
  mon=$(focused_monitor)
  if [ -z "$mon" ] || [[ "$mon" == eDP-* ]]; then
    target="internal"
  else
    target="external"
    if ! command -v ddcutil >/dev/null 2>&1 || ! detect_bus >/dev/null 2>&1; then
      target="internal"
    fi
  fi
elif [ "$target" = "external" ]; then
  mon=$(focused_monitor)
fi

if [ "$target" = "external" ]; then
  command -v ddcutil >/dev/null 2>&1 || {
    echo "brightness.sh: ddcutil is not installed (needed for external monitor brightness)" >&2
    exit 1
  }
  mkdir -p "$state_dir"
  exec 9>"$lock_file"
  flock -x 9
  case "$cmd" in
    get)
      with_ext_bus ext_get_on_bus
      ;;
    set)
      [[ "${arg:-}" =~ ^[0-9]+$ ]] || usage
      with_ext_bus ext_set_on_bus "$arg" "$mon"
      ;;
    up|down)
      step="${arg:-5}"
      [[ "$step" =~ ^[0-9]+$ ]] || usage
      with_ext_bus ext_step_on_bus "$cmd" "$step" "$mon"
      ;;
    *)
      usage
      ;;
  esac
else
  case "$cmd" in
    get)
      internal_get
      ;;
    set)
      [[ "${arg:-}" =~ ^[0-9]+$ ]] || usage
      internal_set "$arg"
      ;;
    up|down)
      step="${arg:-5}"
      [[ "$step" =~ ^[0-9]+$ ]] || usage
      internal_step "$cmd" "$step"
      ;;
    *)
      usage
      ;;
  esac
fi
