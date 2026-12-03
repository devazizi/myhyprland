#!/usr/bin/env bash
# Pick URLs visible in a pane's scrollback. Enter opens them, ctrl-y copies.
. "$(dirname "$0")/_fzf-theme.sh"
pane=${1:?usage: url-picker.sh <pane-id>}
urls=$(tmux capture-pane -J -p -S -3000 -t "$pane" \
  | grep -oE '(https?|ftp|file)://[^][:space:]"<>'"'"'`|()[]+' \
  | sed 's/[.,;:]$//' | tac | awk '!seen[$0]++')
[ -n "$urls" ] || { tmux display-message " no URLs found "; exit 0; }
fzf --multi --header='enter: open  ctrl-y: copy' \
  --bind 'ctrl-y:execute-silent(printf %s {+} | wl-copy)+abort' <<<"$urls" \
  | while read -r u; do setsid -f xdg-open "$u" >/dev/null 2>&1; done
