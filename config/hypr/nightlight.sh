#!/usr/bin/env bash
# Night light control for hyprsunset.
#   nightlight.sh toggle   switch warm light on/off now (overrides the schedule)
#   nightlight.sh status   JSON for the waybar module
# The automatic evening schedule lives in ~/.config/hypr/hyprsunset.conf.
set -euo pipefail

TEMP=4800

current() {
  # Temperature in K; empty if hyprsunset is unreachable. hyprctl prints
  # connection errors on stdout, so only accept a bare number.
  local t
  t=$(hyprctl hyprsunset temperature 2>/dev/null | tr -d '[:space:]') || true
  [[ $t =~ ^[0-9]+$ ]] && echo "$t" || true
}

is_on() {
  local t; t=$(current)
  [ -n "$t" ] && [ "$t" -lt 6000 ]
}

case "${1:-status}" in
  toggle)
    pgrep -x hyprsunset >/dev/null || { hyprsunset >/dev/null 2>&1 & disown; sleep 0.5; }
    if is_on; then
      hyprctl hyprsunset identity >/dev/null
      notify-send -a "Night light" -i weather-clear "Night light" "Off"
    else
      hyprctl hyprsunset temperature "$TEMP" >/dev/null
      notify-send -a "Night light" -i weather-clear-night "Night light" "On (${TEMP}K)"
    fi
    pkill -RTMIN+9 -x waybar || true   # refresh the waybar icon
    ;;
  status)
    if is_on; then
      printf '{"text":"󰖔","class":"on","tooltip":"Night light on (%sK)\\nClick: turn off"}\n' "$(current)"
    else
      printf '{"text":"󰖙","class":"off","tooltip":"Night light off\\nClick: turn on\\nAuto: on at 19:30, off at 07:00"}\n'
    fi
    ;;
  *) echo "usage: $0 {toggle|status}" >&2; exit 2 ;;
esac
