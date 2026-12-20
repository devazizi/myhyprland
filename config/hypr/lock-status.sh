#!/usr/bin/env bash
# Battery text for the hyprlock status corner: "<icon>  <percent>%".
# Sums every /sys/class/power_supply/BAT* (this laptop has two) and prints
# nothing on machines without a battery.
set -euo pipefail

now=0 full=0 charging=0
for b in /sys/class/power_supply/BAT*; do
  [ -e "$b" ] || continue
  n=$(cat "$b/energy_now" 2>/dev/null || cat "$b/charge_now" 2>/dev/null || true)
  f=$(cat "$b/energy_full" 2>/dev/null || cat "$b/charge_full" 2>/dev/null || true)
  [[ $n =~ ^[0-9]+$ && $f =~ ^[0-9]+$ ]] || continue
  now=$((now + n)) full=$((full + f))
  [ "$(cat "$b/status" 2>/dev/null)" = Charging ] && charging=1
done
[ "$full" -gt 0 ] || exit 0

pct=$((now * 100 / full))
(( pct < 0 )) && pct=0
(( pct > 100 )) && pct=100
icons=(󰂎 󰁺 󰁻 󰁼 󰁽 󰁾 󰁿 󰂀 󰂁 󰂂 󰁹)
icon=${icons[$((pct / 10))]}
[ "$charging" = 1 ] && icon=󰂄
printf '%s  %s%%\n' "$icon" "$pct"
