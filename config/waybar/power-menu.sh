#!/usr/bin/env bash
# Small rofi power menu for the waybar power button.
set -euo pipefail

choice=$(printf '%s\n' Lock Logout Suspend Reboot Shutdown |
  rofi -dmenu -i -p "Power" -no-custom -theme-str 'window {width: 220px;} listview {lines: 5;}') || exit 0

case "$choice" in
  Lock)     pidof hyprlock >/dev/null || hyprlock ;;
  Logout)   hyprctl dispatch 'hl.dsp.exit()' ;;
  Suspend)  systemctl suspend ;;
  Reboot)   systemctl reboot ;;
  Shutdown) systemctl poweroff ;;
esac
