#!/usr/bin/env bash
# Wi-Fi picker (rofi + nmcli).
# Lists nearby networks; picking one connects to it. Passwords are never
# handled here: NetworkManager asks its secret agent (nm-applet), which
# shows its own password dialog for new secured networks.
set -euo pipefail

notify() { notify-send -a Wi-Fi -i network-wireless "Wi-Fi" "$1"; }
menu()   { rofi -dmenu -i -format i -p "$1" -theme-str 'window {width: 560px;} listview {lines: 12;}'; }

radio=$(nmcli -t radio wifi)

labels=() actions=()
add() { labels+=("$1"); actions+=("$2"); }

if [ "$radio" != "enabled" ]; then
  add "󰖩  Turn Wi-Fi on" "on"
else
  # SSIDs that already have a saved profile.
  declare -A saved=()
  while IFS=: read -r uuid type; do
    [ "$type" = "802-11-wireless" ] || continue
    s=$(nmcli -g 802-11-wireless.ssid connection show "$uuid" 2>/dev/null || true)
    [ -n "$s" ] && saved["$s"]=1
  done < <(nmcli -t -f UUID,TYPE connection show)

  declare -A seen=()
  # Terse output, SSID last so colons inside it (escaped as \:) stay intact.
  while IFS=: read -r inuse signal security ssid; do
    ssid=${ssid//\\:/:}
    [ -n "$ssid" ] && [ -z "${seen[$ssid]:-}" ] || continue
    seen["$ssid"]=1
    if   (( signal >= 75 )); then icon="󰤨"
    elif (( signal >= 50 )); then icon="󰤥"
    elif (( signal >= 25 )); then icon="󰤢"
    else icon="󰤟"; fi
    lock=" "; [ -n "$security" ] && [ "$security" != "--" ] && lock="󰌾"
    tag=""
    [ -n "${saved[$ssid]:-}" ] && tag="  saved"
    [ "$inuse" = "*" ] && tag="  connected"
    add "$icon  $lock  $(printf '%-28s %3s%%' "$ssid" "$signal")$tag" "net:$ssid"
  done < <(nmcli -t -f IN-USE,SIGNAL,SECURITY,SSID device wifi list --rescan auto)

  if nmcli -t -f TYPE,STATE device | grep -q '^wifi:connected$'; then
    add "󰖪  Disconnect" "disconnect"
  fi
  add "󰑐  Rescan" "rescan"
  add "󰖪  Turn Wi-Fi off" "off"
fi
add "󰒓  Advanced settings" "editor"

idx=$(printf '%s\n' "${labels[@]}" | menu "Wi-Fi") || exit 0
[ -n "$idx" ] || exit 0
action=${actions[$idx]}

case "$action" in
  on)      nmcli radio wifi on && notify "Wi-Fi turned on" ;;
  off)     nmcli radio wifi off && notify "Wi-Fi turned off" ;;
  rescan)  nmcli device wifi rescan 2>/dev/null || true; sleep 2; exec "$0" ;;
  editor)  exec nm-connection-editor ;;
  disconnect)
    dev=$(nmcli -t -f DEVICE,TYPE,STATE device | awk -F: '$2=="wifi" && $3=="connected"{print $1; exit}')
    nmcli device disconnect "$dev" >/dev/null && notify "Disconnected" ;;
  net:*)
    ssid=${action#net:}
    notify "Connecting to $ssid..."
    if out=$(nmcli device wifi connect "$ssid" 2>&1); then
      notify "Connected to $ssid"
    else
      notify "Could not connect to $ssid: ${out#Error: }"
    fi
    ;;
esac
