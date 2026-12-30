# Sourced by the popup scripts: fzf colors from the active tmux palette, filling the popup.
. "$(dirname "${BASH_SOURCE[0]}")/_palette.sh"
export FZF_DEFAULT_OPTS="${FZF_DEFAULT_OPTS:-} \
--height=100% --layout=reverse --border=none --no-scrollbar \
--info=inline-right --pointer='▌' --marker='●' --separator='─' \
--prompt='  ' --header-first \
--color=bg:$C_bg,bg+:${C_accent_soft:-$C_blue_soft},gutter:$C_bg,fg:$C_fg,fg+:$C_fg:bold \
--color=hl:${C_accent:-$C_blue}:bold,hl+:${C_accent:-$C_blue}:bold,info:$C_overlay,prompt:${C_accent:-$C_blue} \
--color=pointer:${C_accent:-$C_blue},marker:$C_green,spinner:$C_orange,header:$C_overlay:italic \
--color=separator:$C_surface2,query:$C_fg:regular"
