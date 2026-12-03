#!/usr/bin/env bash
# Battery pill for the tmux status bar (sums all /sys/class/power_supply/BAT*).
now=0; full=0; charging=0
for b in /sys/class/power_supply/BAT*; do
  n=$(cat "$b/energy_now" 2>/dev/null); f=$(cat "$b/energy_full" 2>/dev/null)
  [[ $n =~ ^[0-9]+$ && $f =~ ^[0-9]+$ ]] || continue   # skip absent/empty batteries
  now=$((now + n)); full=$((full + f))
  [ "$(cat "$b/status" 2>/dev/null)" = Charging ] && charging=1
done
[ "$full" -gt 0 ] || exit 0
pct=$((now * 100 / full))
icons=(󰂎 󰁺 󰁻 󰁼 󰁽 󰁾 󰁿 󰂀 󰂁 󰂂 󰁹)
icon=${icons[$((pct / 10))]}
. "$(dirname "$0")/_palette.sh"
if   [ "$charging" = 1 ]; then pill "$C_green"  "$C_green_soft"  "󰂄" "$pct%"
elif [ "$pct" -le 20 ];   then pill "$C_red"    "$C_red_soft"    "$icon"  "$pct%"
elif [ "$pct" -le 50 ];   then pill "$C_yellow" "$C_yellow_soft" "$icon"  "$pct%"
else                           pill "$C_green"  "$C_green_soft"  "$icon"  "$pct%"; fi
