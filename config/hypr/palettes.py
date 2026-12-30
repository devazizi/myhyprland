#!/usr/bin/env python3
"""Curated Gruvbox dark & light theme palettes for alihypr and per-app file generator.

Run directly (`python3 palettes.py`) to regenerate every app's theme files under
config/<app>/themes/ from this single source of truth.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Theme:
    id: str
    name: str
    mode: str  # "dark" or "light"
    pair: str  # paired opposite-mode theme id
    # Core UI surfaces & text
    bg0: str
    bg1: str
    bg2: str
    bg3: str
    fg: str
    subtext: str
    overlay: str
    on_accent: str
    # Semantic accents
    accent: str
    blue: str
    green: str
    yellow: str
    orange: str
    red: str
    purple: str
    teal: str
    # Hyprland window borders & shadows
    border_active: tuple[str, str]
    border_inactive: str
    shadow: str
    shadow_inactive: str
    # Terminal (kitty 16-color ANSI + tab/selection)
    cursor: str
    cursor_text: str
    selection_bg: str
    selection_fg: str
    url: str
    tab_bar_bg: str
    ansi: tuple[str, ...]  # 16 hex colors (color0..color15)
    # Optional per-theme overrides (defaults preserve existing layouts)
    accent_end: str | None = None
    tmux_accent: str | None = None
    wlogout_icons: str | None = None
    hyprlock_wall: tuple[str, str] | None = None


THEMES: tuple[Theme, ...] = (
    # ------------------------------------------------------------------
    # Gruvbox (Dark & Light)
    # ------------------------------------------------------------------
    Theme(
        id="gruvbox-dark",
        name="Gruvbox Dark",
        mode="dark",
        pair="gruvbox-light",
        bg0="#282828",
        bg1="#3c3836",
        bg2="#504945",
        bg3="#665c54",
        fg="#ebdbb2",
        subtext="#bdae93",
        overlay="#928374",
        on_accent="#282828",
        accent="#fabd2f",
        blue="#83a598",
        green="#b8bb26",
        yellow="#fabd2f",
        orange="#fe8019",
        red="#fb4934",
        purple="#d3869b",
        teal="#8ec07c",
        border_active=("fabd2fee", "fe8019ee"),
        border_inactive="665c5499",
        shadow="0x66000000",
        shadow_inactive="0x33000000",
        cursor="#ebdbb2",
        cursor_text="#282828",
        selection_bg="#504945",
        selection_fg="#ebdbb2",
        url="#83a598",
        tab_bar_bg="#1d2021",
        ansi=(
            "#282828", "#cc241d", "#98971a", "#d79921", "#458588", "#b16286", "#689d6a", "#a89984",
            "#928374", "#fb4934", "#b8bb26", "#fabd2f", "#83a598", "#d3869b", "#8ec07c", "#ebdbb2",
        ),
        accent_end="#fe8019",
        tmux_accent="#fabd2f",
        wlogout_icons="gruvbox-dark",
        hyprlock_wall=(
            "~/Pictures/wallpapers/gruvbox-lighthouse-dark.png",
            "~/Pictures/wallpapers/gruvbox-lighthouse-dark.png",
        ),
    ),
    Theme(
        id="gruvbox-light",
        name="Gruvbox Light",
        mode="light",
        pair="gruvbox-dark",
        bg0="#fbf1c7",
        bg1="#ebdbb2",
        bg2="#d5c4a1",
        bg3="#bdae93",
        fg="#3c3836",
        subtext="#665c54",
        overlay="#928374",
        on_accent="#fbf1c7",
        accent="#b57614",
        blue="#076678",
        green="#79740e",
        yellow="#b57614",
        orange="#af3a03",
        red="#9d0006",
        purple="#8f3f71",
        teal="#427b58",
        border_active=("b57614ee", "af3a03ee"),
        border_inactive="bdae9399",
        shadow="0x2a3c3836",
        shadow_inactive="0x123c3836",
        cursor="#3c3836",
        cursor_text="#fbf1c7",
        selection_bg="#d5c4a1",
        selection_fg="#3c3836",
        url="#076678",
        tab_bar_bg="#ebdbb2",
        ansi=(
            "#3c3836", "#cc241d", "#98971a", "#d79921", "#458588", "#b16286", "#689d6a", "#7c6f64",
            "#928374", "#9d0006", "#79740e", "#b57614", "#076678", "#8f3f71", "#427b58", "#504945",
        ),
        accent_end="#af3a03",
        tmux_accent="#b57614",
        wlogout_icons="gruvbox-light",
        hyprlock_wall=(
            "~/Pictures/wallpapers/gruvbox-lighthouse-light.png",
            "~/Pictures/wallpapers/gruvbox-lighthouse-light.png",
        ),
    ),
)

THEME_BY_ID: dict[str, Theme] = {t.id: t for t in THEMES}


def _rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rgb_str(hex_color: str) -> str:
    r, g, b = _rgb(hex_color)
    return f"{r}, {g}, {b}"


def _blend(c1: str, c2: str, t: float) -> str:
    """Blend c1 -> c2 by factor t in [0, 1]."""
    r1, g1, b1 = _rgb(c1)
    r2, g2, b2 = _rgb(c2)
    r = round(r1 + (r2 - r1) * t)
    g = round(g1 + (g2 - g1) * t)
    b = round(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def _hyprlock_rgba(hex_color: str, alpha: str = "ff") -> str:
    return f"rgba({hex_color.lstrip('#')}{alpha})"


def _hyprlock_rgb(hex_color: str) -> str:
    return f"rgb({hex_color.lstrip('#')})"


def render_waybar(t: Theme) -> str:
    return (
        f"/* waybar palette: {t.name} */\n"
        f"@define-color base     {t.bg0};\n"
        f"@define-color mantle   {t.bg1};\n"
        f"@define-color surface0 {t.bg2};\n"
        f"@define-color surface1 {t.bg3};\n"
        f"@define-color overlay0 {t.overlay};\n"
        f"@define-color text     {t.fg};\n"
        f"@define-color subtext  {t.subtext};\n"
        f"@define-color mauve    {t.accent};\n"
        f"@define-color blue     {t.blue};\n"
        f"@define-color sapphire {t.blue};\n"
        f"@define-color teal     {t.teal};\n"
        f"@define-color green    {t.green};\n"
        f"@define-color yellow   {t.yellow};\n"
        f"@define-color peach    {t.orange};\n"
        f"@define-color red      {t.red};\n"
        f"@define-color pink     {t.purple};\n"
        f"@define-color accent_end    {t.accent_end or t.blue};\n"
        f"@define-color popup_accent2 {t.accent_end or t.green};\n"
    )


def render_rofi(t: Theme) -> str:
    return (
        f"/* rofi palette: {t.name} */\n"
        f"* {{\n"
        f"  base:        {t.bg0};\n"
        f"  glass:       {t.bg0}d9;\n"
        f"  mantle:      {t.bg1};\n"
        f"  surface0:    {t.bg2};\n"
        f"  surface1:    {t.bg3};\n"
        f"  text:        {t.fg};\n"
        f"  subtext:     {t.overlay};\n"
        f"  mauve:       {t.accent};\n"
        f"  blue:        {t.blue};\n"
        f"  red:         {t.red};\n"
        f"  border-soft: {t.accent}55;\n"
        f"  input-bg:    {t.bg2}cc;\n"
        f"}}\n"
    )


def render_swaync(t: Theme) -> str:
    cc_alpha = "0.82" if t.mode == "dark" else "0.90"
    noti_alpha = "0.86" if t.mode == "dark" else "0.92"
    shadow_alpha = ("0.25", "0.30", "0.20") if t.mode == "dark" else ("0.10", "0.14", "0.08")
    return (
        f"/* swaync palette: {t.name} */\n"
        f":root {{\n"
        f"  --cc-bg: rgba({_rgb_str(t.bg0)}, {cc_alpha});\n"
        f"  --noti-border-color: rgba({_rgb_str(t.accent)}, 0.28);\n"
        f"  --noti-bg: {_rgb_str(t.bg1)};\n"
        f"  --noti-bg-alpha: {noti_alpha};\n"
        f"  --noti-bg-darker: rgb({_rgb_str(t.bg2)});\n"
        f"  --noti-bg-hover: rgb({_rgb_str(t.bg2)});\n"
        f"  --noti-bg-focus: rgba({_rgb_str(t.bg3)}, 0.8);\n"
        f"  --noti-close-bg: rgb({_rgb_str(t.bg3)});\n"
        f"  --noti-close-bg-hover: rgb({_rgb_str(t.overlay)});\n"
        f"  --text-color: rgb({_rgb_str(t.fg)});\n"
        f"  --text-color-disabled: rgb({_rgb_str(t.overlay)});\n"
        f"  --bg-selected: rgb({_rgb_str(t.accent)});\n"
        f"  --notification-shadow: 0 0 0 1px rgba(0, 0, 0, {shadow_alpha[0]}),\n"
        f"    0 1px 3px 1px rgba(0, 0, 0, {shadow_alpha[1]}), 0 2px 6px 2px rgba(0, 0, 0, {shadow_alpha[2]});\n"
        f"}}\n"
    )


def render_swayosd(t: Theme) -> str:
    bg_alpha = "0.88" if t.mode == "dark" else "0.92"
    return (
        f"/* swayosd palette: {t.name} */\n"
        f"@define-color osd_bg     rgba({_rgb_str(t.bg0)}, {bg_alpha});\n"
        f"@define-color osd_border rgba({_rgb_str(t.accent)}, 0.35);\n"
        f"@define-color osd_fg     {t.fg};\n"
        f"@define-color osd_trough rgba({_rgb_str(t.bg3)}, 0.6);\n"
        f"@define-color osd_accent {t.accent};\n"
    )


def render_wlogout(t: Theme) -> str:
    icon_variant = t.wlogout_icons or f"gruvbox-{t.mode}"
    win_alpha = "0.60" if t.mode == "dark" else "0.55"
    return (
        f"/* wlogout palette: {t.name} */\n"
        f"@define-color wl_window        rgba({_rgb_str(t.bg0)}, {win_alpha});\n"
        f"@define-color wl_fg            {t.fg};\n"
        f"@define-color wl_button        rgba({_rgb_str(t.bg1)}, 0.85);\n"
        f"@define-color wl_border        rgba({_rgb_str(t.bg3)}, 0.7);\n"
        f"@define-color wl_accent        {t.accent};\n"
        f"@define-color wl_hover         rgba({_rgb_str(t.accent)}, 0.92);\n"
        f"@define-color wl_on_accent     {t.on_accent};\n"
        f"@define-color wl_danger        rgba({_rgb_str(t.red)}, 0.92);\n"
        f"@define-color wl_danger_border {t.red};\n\n"
        f'#lock     {{ background-image: image(url("../icons/lock-{icon_variant}-fg.png")); }}\n'
        f'#logout   {{ background-image: image(url("../icons/logout-{icon_variant}-fg.png")); }}\n'
        f'#suspend  {{ background-image: image(url("../icons/suspend-{icon_variant}-fg.png")); }}\n'
        f'#reboot   {{ background-image: image(url("../icons/reboot-{icon_variant}-fg.png")); }}\n'
        f'#shutdown {{ background-image: image(url("../icons/shutdown-{icon_variant}-fg.png")); }}\n'
        f'#lock:hover     {{ background-image: image(url("../icons/lock-{icon_variant}-bg.png")); }}\n'
        f'#logout:hover   {{ background-image: image(url("../icons/logout-{icon_variant}-bg.png")); }}\n'
        f'#suspend:hover  {{ background-image: image(url("../icons/suspend-{icon_variant}-bg.png")); }}\n'
        f'#reboot:hover   {{ background-image: image(url("../icons/reboot-{icon_variant}-bg.png")); }}\n'
        f'#shutdown:hover {{ background-image: image(url("../icons/shutdown-{icon_variant}-bg.png")); }}\n'
    )


def render_hyprlock(t: Theme) -> str:
    if t.mode == "dark":
        shadow = "rgba(00000066)"
        shadow_soft = "rgba(00000040)"
        card_shadow = "rgba(00000050)"
        wall = "~/Pictures/wallpapers/forest-dark.png"
        wall_p = "~/Pictures/wallpapers/portrait/forest-dark-portrait.png"
        brightness = "0.85"
    else:
        shadow = _hyprlock_rgba(t.fg, "30")
        shadow_soft = _hyprlock_rgba(t.fg, "1a")
        card_shadow = _hyprlock_rgba(t.fg, "22")
        wall = "~/Pictures/wallpapers/forest-light.png"
        wall_p = "~/Pictures/wallpapers/portrait/forest-light-portrait.png"
        brightness = "0.95"
    if t.hyprlock_wall is not None:
        wall, wall_p = t.hyprlock_wall
    return (
        f"# hyprlock palette: {t.name}\n"
        f"$fg            = {_hyprlock_rgb(t.fg)}\n"
        f"$fg3           = {_hyprlock_rgb(t.subtext)}\n"
        f"$gray          = {_hyprlock_rgb(t.overlay)}\n"
        f"$gray_hex      = {t.overlay.lstrip('#')}\n"
        f"$accent        = {_hyprlock_rgb(t.accent)}\n"
        f"$orange        = {_hyprlock_rgb(t.orange)}\n"
        f"$red           = {_hyprlock_rgb(t.red)}\n"
        f"$yellow        = {_hyprlock_rgb(t.yellow)}\n"
        f"$shadow        = {shadow}\n"
        f"$shadow_soft   = {shadow_soft}\n"
        f"$card          = {_hyprlock_rgba(t.bg0, 'd9')}\n"
        f"$card_border   = {_hyprlock_rgba(t.bg3, '99')}\n"
        f"$card_shadow   = {card_shadow}\n"
        f"$on_accent     = {_hyprlock_rgba(t.on_accent, 'ff')}\n"
        f"$input_bg      = {_hyprlock_rgba(t.bg1, 'f2')}\n"
        f"$input_border  = {_hyprlock_rgba(t.bg3, 'ff')}\n"
        f"$wall            = {wall}\n"
        f"$wall_portrait   = {wall_p}\n"
        f"$wall_brightness = {brightness}\n"
    )


def render_hyprland(t: Theme) -> str:
    return (
        f"-- Hyprland palette: {t.name}\n"
        f"return {{\n"
        f'    border_active   = {{ "rgba({t.border_active[0]})", "rgba({t.border_active[1]})" }},\n'
        f'    border_inactive = "rgba({t.border_inactive})",\n'
        f"    shadow          = {t.shadow},\n"
        f"    shadow_inactive = {t.shadow_inactive},\n"
        f"}}\n"
    )


def render_kitty(t: Theme) -> str:
    lines = [
        f"# {t.name}",
        f"background {t.bg0}",
        f"foreground {t.fg}",
        f"cursor {t.cursor}",
        f"cursor_text_color {t.cursor_text}",
        f"selection_background {t.selection_bg}",
        f"selection_foreground {t.selection_fg}",
        f"url_color {t.url}",
        f"active_border_color {t.accent}",
        f"inactive_border_color {t.bg2}",
        f"active_tab_background {t.accent}",
        f"active_tab_foreground {t.on_accent}",
        f"inactive_tab_background {t.bg1}",
        f"inactive_tab_foreground {t.overlay}",
        f"tab_bar_background {t.tab_bar_bg}",
        "",
    ]
    for i, col in enumerate(t.ansi):
        lines.append(f"color{i} {col}")
    return "\n".join(lines) + "\n"


def render_tmux(t: Theme) -> str:
    soft_mix = 0.22 if t.mode == "dark" else 0.18
    accent = t.tmux_accent or t.blue
    return (
        f"# tmux palette: {t.name}\n"
        f'set -g @c_bg          "{t.bg0}"\n'
        f'set -g @c_fg          "{t.fg}"\n'
        f'set -g @c_surface     "{t.bg1}"\n'
        f'set -g @c_surface2    "{t.bg3}"\n'
        f'set -g @c_overlay     "{t.overlay}"\n'
        f'set -g @c_dim         "{t.overlay}"\n'
        f'set -g @c_on_accent   "{t.on_accent}"\n'
        f'set -g @c_accent      "{accent}"\n'
        f'set -g @c_accent_soft "{_blend(t.bg0, accent, soft_mix)}"\n'
        f'set -g @c_blue        "{t.blue}"\n'
        f'set -g @c_blue_soft   "{_blend(t.bg0, t.blue, soft_mix)}"\n'
        f'set -g @c_green       "{t.green}"\n'
        f'set -g @c_green_soft  "{_blend(t.bg0, t.green, soft_mix)}"\n'
        f'set -g @c_yellow      "{t.yellow}"\n'
        f'set -g @c_yellow_soft "{_blend(t.bg0, t.yellow, soft_mix)}"\n'
        f'set -g @c_purple      "{t.purple}"\n'
        f'set -g @c_purple_soft "{_blend(t.bg0, t.purple, soft_mix)}"\n'
        f'set -g @c_red         "{t.red}"\n'
        f'set -g @c_red_soft    "{_blend(t.bg0, t.red, soft_mix)}"\n'
        f'set -g @c_teal        "{t.teal}"\n'
        f'set -g @c_teal_soft   "{_blend(t.bg0, t.teal, soft_mix)}"\n'
        f'set -g @c_orange      "{t.orange}"\n'
        f'set -g @c_orange_soft "{_blend(t.bg0, t.orange, soft_mix)}"\n'
        f'setw -g clock-mode-colour           "{t.green}"\n'
        f'set  -g display-panes-colour        "{t.overlay}"\n'
        f'set  -g display-panes-active-colour "{t.orange}"\n'
        f'set  -g prompt-cursor-colour        "{t.accent}"\n'
    )


def render_gtk(t: Theme) -> str:
    shade = "rgba(0, 0, 0, 0.25)" if t.mode == "dark" else "rgba(0, 0, 0, 0.08)"
    return (
        f"/* {t.name} ({t.mode}) — adw-gtk3 / libadwaita colour overrides */\n"
        f"@define-color accent_color {t.accent};\n"
        f"@define-color accent_bg_color {t.accent};\n"
        f"@define-color accent_fg_color {t.on_accent};\n"
        f"@define-color destructive_color {t.red};\n"
        f"@define-color destructive_bg_color {t.red};\n"
        f"@define-color destructive_fg_color {t.on_accent};\n"
        f"@define-color success_color {t.green};\n"
        f"@define-color success_bg_color {t.green};\n"
        f"@define-color success_fg_color {t.on_accent};\n"
        f"@define-color warning_color {t.yellow};\n"
        f"@define-color warning_bg_color {t.yellow};\n"
        f"@define-color warning_fg_color {t.on_accent};\n"
        f"@define-color error_color {t.red};\n"
        f"@define-color error_bg_color {t.red};\n"
        f"@define-color error_fg_color {t.on_accent};\n"
        f"@define-color window_bg_color {t.bg1};\n"
        f"@define-color window_fg_color {t.fg};\n"
        f"@define-color view_bg_color {t.bg0};\n"
        f"@define-color view_fg_color {t.fg};\n"
        f"@define-color headerbar_bg_color {t.bg1};\n"
        f"@define-color headerbar_fg_color {t.fg};\n"
        f"@define-color headerbar_border_color {t.bg3};\n"
        f"@define-color headerbar_backdrop_color {t.bg0};\n"
        f"@define-color headerbar_shade_color {shade};\n"
        f"@define-color headerbar_darker_shade_color {shade};\n"
        f"@define-color sidebar_bg_color {t.bg1};\n"
        f"@define-color sidebar_fg_color {t.fg};\n"
        f"@define-color sidebar_backdrop_color {t.bg0};\n"
        f"@define-color sidebar_shade_color {shade};\n"
        f"@define-color sidebar_border_color {t.bg2};\n"
        f"@define-color card_bg_color {t.bg1};\n"
        f"@define-color card_fg_color {t.fg};\n"
        f"@define-color card_shade_color {shade};\n"
        f"@define-color dialog_bg_color {t.bg1};\n"
        f"@define-color dialog_fg_color {t.fg};\n"
        f"@define-color popover_bg_color {t.bg1};\n"
        f"@define-color popover_fg_color {t.fg};\n"
        f"@define-color popover_shade_color {shade};\n"
        f"@define-color thumbnail_bg_color {t.bg2};\n"
        f"@define-color thumbnail_fg_color {t.fg};\n"
        f"@define-color shade_color {shade};\n"
        f"@define-color scrollbar_outline_color {t.bg2};\n"
        f"@define-color theme_fg_color {t.fg};\n"
        f"@define-color theme_text_color {t.fg};\n"
        f"@define-color theme_bg_color {t.bg1};\n"
        f"@define-color theme_base_color {t.bg0};\n"
        f"@define-color theme_selected_bg_color {t.accent};\n"
        f"@define-color theme_selected_fg_color {t.on_accent};\n"
        f"@define-color insensitive_bg_color {t.bg1};\n"
        f"@define-color insensitive_fg_color {t.overlay};\n"
        f"@define-color insensitive_base_color {t.bg0};\n"
        f"@define-color borders {t.bg3};\n"
    )


def generate_all(config_root: Path) -> int:
    count = 0
    targets = [
        ("waybar/themes/{id}.css", render_waybar),
        ("rofi/themes/{id}.rasi", render_rofi),
        ("swaync/themes/{id}.css", render_swaync),
        ("swayosd/themes/{id}.css", render_swayosd),
        ("wlogout/themes/{id}.css", render_wlogout),
        ("hypr/themes/{id}-hyprlock.conf", render_hyprlock),
        ("hypr/themes/{id}-hyprland.lua", render_hyprland),
        ("kitty/themes/{id}.conf", render_kitty),
        ("tmux/themes/{id}.conf", render_tmux),
        ("gtk-3.0/themes/{id}.css", render_gtk),
        ("gtk-4.0/themes/{id}.css", render_gtk),
    ]
    for t in THEMES:
        for pattern, renderer in targets:
            out = config_root / pattern.format(id=t.id)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(renderer(t))
            count += 1
    return count


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    written = generate_all(root)
    print(f"Generated {written} theme files for {len(THEMES)} themes under {root}")
