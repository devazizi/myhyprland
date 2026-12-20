#!/usr/bin/env bash
# Window overview (Super+Tab): every open window grouped by workspace,
# with app icons. Pick one to jump to it (switches workspace/monitor).
set -euo pipefail

clients_json=$(hyprctl clients -j 2>/dev/null || true)
[ -n "$clients_json" ] || { notify-send -a Overview "Overview" "Could not query windows"; exit 1; }
mapfile -t rows < <(printf '%s' "$clients_json" | jq -r '
  map(select(.mapped and .workspace.id > 0))
  | sort_by(.workspace.id, .at[1], .at[0])[]
  | [.address, (.workspace.id|tostring), .class, (.title | gsub("[\n\t]"; " ") | gsub("[‎‏⁦-⁩]"; ""))] | @tsv')

[ "${#rows[@]}" -gt 0 ] || { notify-send -a Overview "Overview" "No open windows"; exit 0; }

addrs=()
idx=$(
  # rofi returns the picked row's index; rows[] maps it back to an address.
  for r in "${rows[@]}"; do
    IFS=$'\t' read -r _ ws class title <<<"$r"
    icon=${class,,}
    # rofi row metadata: \0icon\x1f<name> shows the app icon
    printf '[%s]  %-14.14s  %s\0icon\x1f%s\n' "$ws" "$class" "${title:0:70}" "$icon"
  done | rofi -dmenu -i -show-icons -format i -p "Windows" \
       -theme-str 'window {width: 760px;} listview {lines: 10;} element-icon {size: 28px;}'
) || exit 0
[ -n "$idx" ] || exit 0

addr=$(cut -f1 <<<"${rows[$idx]}")
[[ $addr =~ ^0x[0-9a-fA-F]+$ ]] || exit 1
hyprctl dispatch "hl.dsp.focus({ window = \"address:$addr\" })" >/dev/null
