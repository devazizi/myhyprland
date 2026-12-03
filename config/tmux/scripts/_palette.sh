# Sourced by the scripts: load the tmux @c_* palette into C_* shell variables,
# so script output follows the active light/dark theme.
eval "$(tmux show -g 2>/dev/null | sed -nE 's/^@c_([a-z0-9_]+) "?(#[0-9a-fA-F]{6})"?$/C_\1=\2/p')"
# pill ICON_COLOR SOFT_COLOR ICON TEXT -> [accent icon][soft tint + text]
pill() {
  printf '#[fg=%s,bg=default]#[fg=%s,bg=%s]%s #[fg=%s,bg=%s] %s#[fg=%s,bg=default] ' \
    "$1" "$C_on_accent" "$1" "$3" "$C_fg" "$2" "$4" "$2"
}
