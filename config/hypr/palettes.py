#!/usr/bin/env python3
"""Curated dark & light theme palettes for alihypr and per-app file generator.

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


THEMES: tuple[Theme, ...] = (
    # ------------------------------------------------------------------
    # 1. Everforest (Dark & Light)
    # ------------------------------------------------------------------
    Theme(
        id="everforest-dark",
        name="Everforest Dark",
        mode="dark",
        pair="everforest-light",
        bg0="#2d353b",
        bg1="#343f44",
        bg2="#3d484d",
        bg3="#475258",
        fg="#d3c6aa",
        subtext="#9da9a0",
        overlay="#859289",
        on_accent="#2d353b",
        accent="#83c092",
        blue="#7fbbb3",
        green="#a7c080",
        yellow="#dbbc7f",
        orange="#e69875",
        red="#e67e80",
        purple="#d699b6",
        teal="#83c092",
        border_active=("83c092ee", "a7c080ee"),
        border_inactive="4f585e99",
        shadow="0x66000000",
        shadow_inactive="0x33000000",
        cursor="#d3c6aa",
        cursor_text="#2d353b",
        selection_bg="#475258",
        selection_fg="#d3c6aa",
        url="#7fbbb3",
        tab_bar_bg="#232a2e",
        ansi=(
            "#475258", "#e67e80", "#a7c080", "#dbbc7f", "#7fbbb3", "#d699b6", "#83c092", "#d3c6aa",
            "#859289", "#e67e80", "#a7c080", "#dbbc7f", "#7fbbb3", "#d699b6", "#83c092", "#e4e1cd",
        ),
    ),
    Theme(
        id="everforest-light",
        name="Everforest Light",
        mode="light",
        pair="everforest-dark",
        bg0="#fdf6e3",
        bg1="#efebd4",
        bg2="#e6e2cc",
        bg3="#bdc3af",
        fg="#5c6a72",
        subtext="#708089",
        overlay="#939f91",
        on_accent="#fdf6e3",
        accent="#35a77c",
        blue="#3a94c5",
        green="#8da101",
        yellow="#dfa000",
        orange="#f57d26",
        red="#f85552",
        purple="#df69ba",
        teal="#35a77c",
        border_active=("35a77cee", "8da101ee"),
        border_inactive="bdc3af66",
        shadow="0x2a4f5b62",
        shadow_inactive="0x124f5b62",
        cursor="#5c6a72",
        cursor_text="#fdf6e3",
        selection_bg="#eaedc8",
        selection_fg="#4f5b62",
        url="#3a94c5",
        tab_bar_bg="#f4f0d9",
        ansi=(
            "#5c6a72", "#f85552", "#8da101", "#dfa000", "#3a94c5", "#df69ba", "#35a77c", "#939f91",
            "#829181", "#f85552", "#8da101", "#dfa000", "#3a94c5", "#df69ba", "#35a77c", "#a6b0a0",
        ),
    ),
    # ------------------------------------------------------------------
    # 2. Catppuccin (Mocha & Latte)
    # ------------------------------------------------------------------
    Theme(
        id="catppuccin-mocha",
        name="Catppuccin Mocha",
        mode="dark",
        pair="catppuccin-latte",
        bg0="#1e1e2e",
        bg1="#181825",
        bg2="#313244",
        bg3="#45475a",
        fg="#cdd6f4",
        subtext="#a6adc8",
        overlay="#7f849c",
        on_accent="#1e1e2e",
        accent="#cba6f7",
        blue="#89b4fa",
        green="#a6e3a1",
        yellow="#f9e2af",
        orange="#fab387",
        red="#f38ba8",
        purple="#f5c2e7",
        teal="#94e2d5",
        border_active=("cba6f7ee", "89b4faee"),
        border_inactive="45475a99",
        shadow="0x66000000",
        shadow_inactive="0x33000000",
        cursor="#f5e0dc",
        cursor_text="#1e1e2e",
        selection_bg="#585b70",
        selection_fg="#cdd6f4",
        url="#89b4fa",
        tab_bar_bg="#11111b",
        ansi=(
            "#45475a", "#f38ba8", "#a6e3a1", "#f9e2af", "#89b4fa", "#f5c2e7", "#94e2d5", "#bac2de",
            "#585b70", "#f38ba8", "#a6e3a1", "#f9e2af", "#89b4fa", "#f5c2e7", "#94e2d5", "#a6adc8",
        ),
    ),
    Theme(
        id="catppuccin-latte",
        name="Catppuccin Latte",
        mode="light",
        pair="catppuccin-mocha",
        bg0="#eff1f5",
        bg1="#e6e9ef",
        bg2="#ccd0da",
        bg3="#bcc0cc",
        fg="#4c4f69",
        subtext="#6c6f85",
        overlay="#8c8fa1",
        on_accent="#eff1f5",
        accent="#8839ef",
        blue="#1e66f5",
        green="#40a02b",
        yellow="#df8e1d",
        orange="#fe640b",
        red="#d20f39",
        purple="#ea76cb",
        teal="#179299",
        border_active=("8839efee", "1e66f5ee"),
        border_inactive="bcc0cc88",
        shadow="0x2a4c4f69",
        shadow_inactive="0x124c4f69",
        cursor="#dc8a78",
        cursor_text="#eff1f5",
        selection_bg="#acb0be",
        selection_fg="#4c4f69",
        url="#1e66f5",
        tab_bar_bg="#dce0e8",
        ansi=(
            "#5c5f77", "#d20f39", "#40a02b", "#df8e1d", "#1e66f5", "#ea76cb", "#179299", "#acb0be",
            "#6c6f85", "#d20f39", "#40a02b", "#df8e1d", "#1e66f5", "#ea76cb", "#179299", "#9ca0b0",
        ),
    ),
    # ------------------------------------------------------------------
    # 3. Tokyo Night (Night & Day)
    # ------------------------------------------------------------------
    Theme(
        id="tokyonight-night",
        name="Tokyo Night",
        mode="dark",
        pair="tokyonight-day",
        bg0="#1a1b26",
        bg1="#16161e",
        bg2="#292e42",
        bg3="#3b4261",
        fg="#c0caf5",
        subtext="#a9b1d6",
        overlay="#565f89",
        on_accent="#1a1b26",
        accent="#7aa2f7",
        blue="#7aa2f7",
        green="#9ece6a",
        yellow="#e0af68",
        orange="#ff9e64",
        red="#f7768e",
        purple="#bb9af7",
        teal="#73daca",
        border_active=("7aa2f7ee", "bb9af7ee"),
        border_inactive="3b426199",
        shadow="0x66000000",
        shadow_inactive="0x33000000",
        cursor="#c0caf5",
        cursor_text="#1a1b26",
        selection_bg="#283457",
        selection_fg="#c0caf5",
        url="#73daca",
        tab_bar_bg="#16161e",
        ansi=(
            "#15161e", "#f7768e", "#9ece6a", "#e0af68", "#7aa2f7", "#bb9af7", "#7dcfff", "#a9b1d6",
            "#414868", "#f7768e", "#9ece6a", "#e0af68", "#7aa2f7", "#bb9af7", "#7dcfff", "#c0caf5",
        ),
    ),
    Theme(
        id="tokyonight-day",
        name="Tokyo Night Day",
        mode="light",
        pair="tokyonight-night",
        bg0="#e1e2e7",
        bg1="#d5d6db",
        bg2="#c4c8da",
        bg3="#a8aecb",
        fg="#3760bf",
        subtext="#6172b0",
        overlay="#848cb5",
        on_accent="#e1e2e7",
        accent="#2e7de9",
        blue="#2e7de9",
        green="#587539",
        yellow="#8c6c3e",
        orange="#b15c00",
        red="#f52a65",
        purple="#9854f1",
        teal="#118c74",
        border_active=("2e7de9ee", "9854f1ee"),
        border_inactive="a8aecb88",
        shadow="0x2a3760bf",
        shadow_inactive="0x123760bf",
        cursor="#3760bf",
        cursor_text="#e1e2e7",
        selection_bg="#b7c1e3",
        selection_fg="#3760bf",
        url="#118c74",
        tab_bar_bg="#d0d5e3",
        ansi=(
            "#b4b5b9", "#f52a65", "#587539", "#8c6c3e", "#2e7de9", "#9854f1", "#007197", "#6172b0",
            "#a1a6c5", "#f52a65", "#587539", "#8c6c3e", "#2e7de9", "#9854f1", "#007197", "#3760bf",
        ),
    ),
    # ------------------------------------------------------------------
    # 4. Gruvbox (Dark & Light)
    # ------------------------------------------------------------------
    Theme(
        id="gruvbox-dark",
        name="Gruvbox Dark",
        mode="dark",
        pair="gruvbox-light",
        bg0="#282828",
        bg1="#32302f",
        bg2="#3c3836",
        bg3="#504945",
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
        border_inactive="50494599",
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
    ),
    Theme(
        id="gruvbox-light",
        name="Gruvbox Light",
        mode="light",
        pair="gruvbox-dark",
        bg0="#fbf1c7",
        bg1="#f2e5bc",
        bg2="#ebdbb2",
        bg3="#d5c4a1",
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
        border_inactive="d5c4a188",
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
    ),
    # ------------------------------------------------------------------
    # 5. Rose Pine (Moon & Dawn)
    # ------------------------------------------------------------------
    Theme(
        id="rose-pine-moon",
        name="Rosé Pine Moon",
        mode="dark",
        pair="rose-pine-dawn",
        bg0="#232136",
        bg1="#2a273f",
        bg2="#393552",
        bg3="#44415a",
        fg="#e0def4",
        subtext="#908caa",
        overlay="#6e6a86",
        on_accent="#232136",
        accent="#ea9a97",
        blue="#3e8fb0",
        green="#9ccfd8",
        yellow="#f6c177",
        orange="#ea9a97",
        red="#eb6f92",
        purple="#c4a7e7",
        teal="#9ccfd8",
        border_active=("ea9a97ee", "c4a7e7ee"),
        border_inactive="44415a99",
        shadow="0x66000000",
        shadow_inactive="0x33000000",
        cursor="#e0def4",
        cursor_text="#232136",
        selection_bg="#44415a",
        selection_fg="#e0def4",
        url="#9ccfd8",
        tab_bar_bg="#1f1d30",
        ansi=(
            "#393552", "#eb6f92", "#9ccfd8", "#f6c177", "#3e8fb0", "#c4a7e7", "#ea9a97", "#e0def4",
            "#6e6a86", "#eb6f92", "#9ccfd8", "#f6c177", "#3e8fb0", "#c4a7e7", "#ea9a97", "#e0def4",
        ),
    ),
    Theme(
        id="rose-pine-dawn",
        name="Rosé Pine Dawn",
        mode="light",
        pair="rose-pine-moon",
        bg0="#faf4ed",
        bg1="#fffaf3",
        bg2="#f2e9e1",
        bg3="#dfdad9",
        fg="#575279",
        subtext="#797593",
        overlay="#9893a5",
        on_accent="#faf4ed",
        accent="#d7827e",
        blue="#286983",
        green="#56949f",
        yellow="#ea9d34",
        orange="#d7827e",
        red="#b4637a",
        purple="#907aa9",
        teal="#56949f",
        border_active=("d7827eee", "907aa9ee"),
        border_inactive="dfdad988",
        shadow="0x2a575279",
        shadow_inactive="0x12575279",
        cursor="#575279",
        cursor_text="#faf4ed",
        selection_bg="#dfdad9",
        selection_fg="#575279",
        url="#56949f",
        tab_bar_bg="#f2e9e1",
        ansi=(
            "#575279", "#b4637a", "#56949f", "#ea9d34", "#286983", "#907aa9", "#d7827e", "#797593",
            "#9893a5", "#b4637a", "#56949f", "#ea9d34", "#286983", "#907aa9", "#d7827e", "#6e6a86",
        ),
    ),
    # ------------------------------------------------------------------
    # 6. Kanagawa (Wave & Lotus)
    # ------------------------------------------------------------------
    Theme(
        id="kanagawa-wave",
        name="Kanagawa Wave",
        mode="dark",
        pair="kanagawa-lotus",
        bg0="#1f1f28",
        bg1="#2a2a37",
        bg2="#363646",
        bg3="#54546d",
        fg="#dcd7ba",
        subtext="#c8c093",
        overlay="#727169",
        on_accent="#1f1f28",
        accent="#7e9cd8",
        blue="#7e9cd8",
        green="#98bb6c",
        yellow="#e6c384",
        orange="#ffa066",
        red="#e46876",
        purple="#957fb8",
        teal="#7aa89f",
        border_active=("7e9cd8ee", "957fb8ee"),
        border_inactive="54546d99",
        shadow="0x66000000",
        shadow_inactive="0x33000000",
        cursor="#c8c093",
        cursor_text="#1f1f28",
        selection_bg="#2d4f67",
        selection_fg="#c8c093",
        url="#7aa89f",
        tab_bar_bg="#16161d",
        ansi=(
            "#16161d", "#c34043", "#76946a", "#c0a36e", "#7e9cd8", "#957fb8", "#6a9589", "#c8c093",
            "#727169", "#e82424", "#98bb6c", "#e6c384", "#7fb4ca", "#938aa9", "#7aa89f", "#dcd7ba",
        ),
    ),
    Theme(
        id="kanagawa-lotus",
        name="Kanagawa Lotus",
        mode="light",
        pair="kanagawa-wave",
        bg0="#f2ecbc",
        bg1="#e7dba0",
        bg2="#dcd5ac",
        bg3="#c9cbd1",
        fg="#545464",
        subtext="#6f6f7f",
        overlay="#8a8980",
        on_accent="#f2ecbc",
        accent="#4d699b",
        blue="#4d699b",
        green="#6f894e",
        yellow="#77713f",
        orange="#cc6d00",
        red="#c84053",
        purple="#b35b79",
        teal="#597b75",
        border_active=("4d699bee", "b35b79ee"),
        border_inactive="c9cbd188",
        shadow="0x2a545464",
        shadow_inactive="0x12545464",
        cursor="#43436c",
        cursor_text="#f2ecbc",
        selection_bg="#c9cbd1",
        selection_fg="#545464",
        url="#597b75",
        tab_bar_bg="#e5ddb0",
        ansi=(
            "#545464", "#c84053", "#6f894e", "#77713f", "#4d699b", "#b35b79", "#597b75", "#716e61",
            "#8a8980", "#d7474b", "#6e915f", "#836f4a", "#6693bf", "#624c83", "#5e857a", "#43436c",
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
    icon_variant = "night" if t.mode == "dark" else "day"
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
    return (
        f"# hyprlock palette: {t.name}\n"
        f"$fg            = {_hyprlock_rgb(t.fg)}\n"
        f"$fg3           = {_hyprlock_rgb(t.subtext)}\n"
        f"$gray          = {_hyprlock_rgb(t.overlay)}\n"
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
    return (
        f"# tmux palette: {t.name}\n"
        f'set -g @c_bg          "{t.bg0}"\n'
        f'set -g @c_fg          "{t.fg}"\n'
        f'set -g @c_surface     "{t.bg1}"\n'
        f'set -g @c_surface2    "{t.bg3}"\n'
        f'set -g @c_overlay     "{t.overlay}"\n'
        f'set -g @c_dim         "{t.overlay}"\n'
        f'set -g @c_on_accent   "{t.on_accent}"\n'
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
