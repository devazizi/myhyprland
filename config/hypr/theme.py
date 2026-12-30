#!/usr/bin/env python3
"""Switch the alihypr desktop between Gruvbox dark and light themes.

  theme.py menu          rofi picker (Super+T)
  theme.py <theme-id>    switch to a specific theme (e.g. gruvbox-dark)
  theme.py light         switch to gruvbox-light
  theme.py dark          switch to gruvbox-dark
  theme.py toggle        switch between the current theme and its light/dark pair
  theme.py list          list available theme IDs and names
  theme.py ensure        make the per-app colour links match the saved theme,
                         without reloading anything (run at login and by install.py)
  theme.py current       print the saved theme ID

The choice is saved in ~/.local/state/alihypr/theme (and light/dark mode in
~/.local/state/alihypr/theme-mode). Each themed app has a colour file per theme
under ~/.config/<app>/themes/ and a relative symlink that this script points at
the active one.

Also switched: Hyprland borders/shadows, Kitty (live SIGUSR1 reload), tmux,
GTK (adw-gtk3 / adw-gtk3-dark and freedesktop color-scheme), KDE/Qt colours,
waybar, rofi, swaync, swayosd, wlogout, hyprlock, and the wallpaper.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

# Allow importing sibling palettes.py even when invoked via ~/.config/hypr/theme.py
sys.path.insert(0, str(Path(__file__).resolve().parent))
from palettes import THEME_BY_ID, THEMES, Theme  # noqa: E402

HOME = Path.home()
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", HOME / ".config"))
STATE_DIR = Path(os.environ.get("XDG_STATE_HOME", HOME / ".local" / "state")) / "alihypr"
STATE = STATE_DIR / "theme"
MODE_STATE = STATE_DIR / "theme-mode"
KDE_LIGHT_STATE = STATE_DIR / "kde-light-scheme"

ALIASES = {
    "light": "gruvbox-light",
    "dark": "gruvbox-dark",
}

# (config dir, link name, target pattern): link -> pattern.format(id=theme.id)
LINKS = [
    (CONFIG / "waybar", "colors.css", "themes/{id}.css"),
    (CONFIG / "rofi", "colors.rasi", "themes/{id}.rasi"),
    (CONFIG / "swaync", "colors.css", "themes/{id}.css"),
    (CONFIG / "swayosd", "colors.css", "themes/{id}.css"),
    (CONFIG / "wlogout", "theme.css", "themes/{id}.css"),
    (CONFIG / "hypr", "hyprlock-colors.conf", "themes/{id}-hyprlock.conf"),
    (CONFIG / "hypr", "hyprland-colors.lua", "themes/{id}-hyprland.lua"),
    (CONFIG / "kitty", "current-theme.conf", "themes/{id}.conf"),
    (CONFIG / "tmux", "colors.conf", "themes/{id}.conf"),
    (CONFIG / "gtk-3.0", "colors.css", "themes/{id}.css"),
    (CONFIG / "gtk-4.0", "colors.css", "themes/{id}.css"),
]

GTK_THEME = {"light": "adw-gtk3", "dark": "adw-gtk3-dark"}
COLOR_SCHEME = {"light": "prefer-light", "dark": "prefer-dark"}
KDE_DARK_SCHEME = "BreezeDark"
KDE_LIGHT_DEFAULT = "BreezeLight"
KDE_THEME_SCHEMES = {
    "gruvbox-dark": "GruvboxDark",
    "gruvbox-light": "GruvboxLight",
}


def log(msg: str) -> None:
    print(f"theme: {msg}", file=sys.stderr)


def run(*cmd: str, check: bool = False) -> subprocess.CompletedProcess:
    """Run a helper command; a missing program is reported, not fatal."""
    if shutil.which(cmd[0]) is None:
        log(f"skipped {cmd[0]} (not installed)")
        return subprocess.CompletedProcess(cmd, 127, "", "")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if check and res.returncode != 0:
        log(f"{' '.join(cmd)} failed: {res.stderr.strip()}")
    return res


def running(name: str) -> bool:
    return subprocess.run(["pgrep", "-x", name], capture_output=True).returncode == 0


def resolve_theme(name: str) -> Theme | None:
    key = ALIASES.get(name, name)
    return THEME_BY_ID.get(key)


def saved_theme() -> Theme:
    try:
        raw = STATE.read_text().strip()
    except FileNotFoundError:
        return THEME_BY_ID["gruvbox-light"]
    return resolve_theme(raw) or THEME_BY_ID["gruvbox-light"]


def link_colors(theme: Theme) -> None:
    """Point every app's colour link at the theme's file (atomic replace)."""
    for directory, name, pattern in LINKS:
        target = pattern.format(id=theme.id)
        if not (directory / target).exists():
            log(f"missing {directory / target}; run install.py --apply")
            continue
        link = directory / name
        if link.exists() and not link.is_symlink():
            raise SystemExit(f"theme: {link} is a regular file, refusing to replace it")
        tmp = directory / f".{name}.{os.getpid()}.tmp"
        tmp.unlink(missing_ok=True)
        try:
            tmp.symlink_to(target)  # relative: sibling or child under the same directory
            os.replace(tmp, link)
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise


def _kde_scheme_installed(name: str) -> bool:
    for root in (HOME / ".local" / "share" / "color-schemes", Path("/usr/share/color-schemes")):
        if (root / f"{name}.colors").exists():
            return True
    return False


def set_desktop_scheme(theme: Theme) -> None:
    mode = theme.mode
    run("gsettings", "set", "org.gnome.desktop.interface", "gtk-theme", GTK_THEME[mode], check=True)
    run("gsettings", "set", "org.gnome.desktop.interface", "color-scheme", COLOR_SCHEME[mode], check=True)

    # Qt/KDE apps (Dolphin, ...). Remember the light scheme in use so going
    # back to light restores it instead of a hard-coded default.
    if shutil.which("plasma-apply-colorscheme") is None:
        return
    kdeglobals = CONFIG / "kdeglobals"
    current = ""
    if kdeglobals.exists():
        for line in kdeglobals.read_text(errors="replace").splitlines():
            if line.startswith("ColorScheme="):
                current = line.split("=", 1)[1].strip()
                break
    per_theme = KDE_THEME_SCHEMES.get(theme.id)
    if per_theme and _kde_scheme_installed(per_theme):
        if mode == "dark" and current and current != KDE_DARK_SCHEME and current not in KDE_THEME_SCHEMES.values():
            KDE_LIGHT_STATE.write_text(current + "\n")
        scheme = per_theme
    elif mode == "dark":
        if current and current != KDE_DARK_SCHEME and current not in KDE_THEME_SCHEMES.values():
            KDE_LIGHT_STATE.write_text(current + "\n")
        scheme = KDE_DARK_SCHEME
    else:
        scheme = KDE_LIGHT_STATE.read_text().strip() if KDE_LIGHT_STATE.exists() else KDE_LIGHT_DEFAULT
    if scheme != current:
        run("plasma-apply-colorscheme", scheme, check=True)


def reload_apps(theme: Theme) -> None:
    run("hyprctl", "reload", check=True)
    if running("waybar"):
        run("pkill", "-SIGUSR2", "-x", "waybar")
    if running("swaync"):
        run("swaync-client", "--reload-css", check=True)
    if running("swayosd-server"):
        # swayosd only reads its style at start. Restart it through Hyprland
        # so it stays in the session, not as a child of this script.
        run("pkill", "-x", "swayosd-server")
        run("hyprctl", "dispatch", 'hl.dsp.exec_cmd("swayosd-server")')
    if running("kitty"):
        run("pkill", "-SIGUSR1", "-x", "kitty")
    # The tmux server's process is named "tmux: server", so ask tmux itself.
    if shutil.which("tmux") and run("tmux", "list-sessions").returncode == 0:
        run("tmux", "set", "-g", "@theme", theme.mode)
        run("tmux", "source-file", str(CONFIG / "tmux" / "tmux.conf"))
    wallpaper = CONFIG / "hypr" / "wallpaper.sh"
    if wallpaper.exists() and running("awww-daemon"):
        subprocess.Popen([str(wallpaper)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)


def apply(theme: Theme) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    STATE.write_text(theme.id + "\n")
    MODE_STATE.write_text(theme.mode + "\n")
    link_colors(theme)
    set_desktop_scheme(theme)
    reload_apps(theme)
    run("notify-send", "-a", "Theme", "-i",
        "weather-clear-night" if theme.mode == "dark" else "weather-clear",
        "Theme", f"{theme.name} ({theme.mode})")


def menu() -> None:
    current = saved_theme()
    selected_idx = next((i for i, t in enumerate(THEMES) if t.id == current.id), 0)
    lines = []
    for t in THEMES:
        icon = "󰖔" if t.mode == "dark" else "󰖨"
        badge = "Dark" if t.mode == "dark" else "Light"
        marker = "   ●" if t.id == current.id else ""
        lines.append(f"{icon}  {t.name:<20} [{badge}]{marker}")

    visible_lines = min(len(THEMES), 12)
    res = subprocess.run(
        ["rofi", "-dmenu", "-i", "-p", "Theme", "-format", "i",
         "-selected-row", str(selected_idx),
         "-theme-str", f"window {{width: 420px;}} listview {{lines: {visible_lines};}}"],
        input="\n".join(lines) + "\n", capture_output=True, text=True)
    if res.returncode != 0 or not res.stdout.strip():
        return  # cancelled
    try:
        idx = int(res.stdout.strip())
        choice = THEMES[idx]
    except (ValueError, IndexError):
        return
    if choice.id != current.id:
        apply(choice)


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "menu"
    if cmd == "menu":
        menu()
    elif cmd == "list":
        cur = saved_theme().id
        for t in THEMES:
            mark = "*" if t.id == cur else " "
            print(f"{mark} {t.id:<20} {t.mode:<6} {t.name}")
    elif cmd == "toggle":
        cur = saved_theme()
        apply(THEME_BY_ID[cur.pair])
    elif cmd == "ensure":
        cur = saved_theme()
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        MODE_STATE.write_text(cur.mode + "\n")
        link_colors(cur)
    elif cmd == "current":
        print(saved_theme().id)
    elif (target := resolve_theme(cmd)) is not None:
        apply(target)
    else:
        print(__doc__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
