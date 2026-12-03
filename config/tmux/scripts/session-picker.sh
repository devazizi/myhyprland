#!/usr/bin/env bash
# Fuzzy-pick an existing tmux session or a project directory and switch to it.
# Directories under TMUX_PROJECT_ROOTS (default: ~/Workspace) get a session created on demand.
# Typing a name that matches nothing creates a new session with that name.
. "$(dirname "$0")/_fzf-theme.sh"
roots=${TMUX_PROJECT_ROOTS:-$HOME/Workspace}
out=$(
  {
    tmux list-sessions -F '#{session_name}'
    for r in $roots; do find "$r" -mindepth 1 -maxdepth 1 -type d -not -name '.*' 2>/dev/null; done
  } | fzf --no-sort --print-query \
        --header='enter: switch / create   esc: cancel'
)
rc=$?
[ $rc -eq 0 ] || [ $rc -eq 1 ] || exit 0   # 130 = aborted
sel=$(tail -n1 <<<"$out")
[ -n "$sel" ] || exit 0
if [ -d "$sel" ]; then
  name=$(basename "$sel" | tr '.:' '__'); dir=$sel
else
  name=$(tr '.:' '__' <<<"$sel"); dir=$HOME
fi
tmux has-session -t "=$name" 2>/dev/null || tmux new-session -ds "$name" -c "$dir"
tmux switch-client -t "=$name"
