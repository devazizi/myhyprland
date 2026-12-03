#!/usr/bin/env python3
"""Switch the alihypr desktop between Everforest Light and Everforest Dark.

  theme.py menu      rofi picker (Super+T)
  theme.py light     switch to light
  theme.py dark      switch to dark
  theme.py toggle    switch to the other theme
  theme.py ensure    make the per-app colour links match the saved theme,
                     without reloading anything (run at login and by install.py)
  theme.py current   print the saved theme

The choice is saved in ~/.local/state/alihypr/theme. Each themed app has a
small colour file per theme next to its config (e.g. waybar/colors-dark.css)
and a relative symlink (waybar/colors.css) that this script points at the
active one. Hyprland itself reads the state file when its config is loaded.

Also switched: GTK (adw-gtk3 / adw-gtk3-dark and the freedesktop colour
scheme, which kitty and Vim follow), KDE/Qt colours for Dolphin and other Qt
apps (if plasma-apply-colorscheme exists), the running tmux server, and the
wallpaper (wallpaper.sh picks images tagged for the theme).
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", HOME / ".config"))
STATE_DIR = Path(os.environ.get("XDG_STATE_HOME", HOME / ".local" / "state")) / "alihypr"
STATE = STATE_DIR / "theme"
KDE_LIGHT_STATE = STATE_DIR / "kde-light-scheme"
THEMES = ("light", "dark")

# (config dir, link name, target pattern): link -> pattern.format(theme)
LINKS = [
    (CONFIG / "waybar", "colors.css", "colors-{}.css"),
    (CONFIG / "rofi", "colors.rasi", "colors-{}.rasi"),
    (CONFIG / "swaync", "colors.css", "colors-{}.css"),
    (CONFIG / "swayosd", "colors.css", "colors-{}.css"),
    (CONFIG / "wlogout", "theme.css", "theme-{}.css"),
    (CONFIG / "hypr", "hyprlock-colors.conf", "hyprlock-colors-{}.conf"),
]

GTK_THEME = {"light": "adw-gtk3", "dark": "adw-gtk3-dark"}
COLOR_SCHEME = {"light": "prefer-light", "dark": "prefer-dark"}
KDE_DARK_SCHEME = "BreezeDark"
KDE_LIGHT_DEFAULT = "BreezeLight"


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


def saved_theme() -> str:
    try:
        t = STATE.read_text().strip()
    except FileNotFoundError:
        return "light"
    return t if t in THEMES else "light"


def link_colors(theme: str) -> None:
    """Point every app's colour link at the theme's file (atomic replace)."""
    for directory, name, pattern in LINKS:
        target = pattern.format(theme)
        if not (directory / target).exists():
            log(f"missing {directory / target}; run install.py --apply")
            continue
        link = directory / name
        if link.exists() and not link.is_symlink():
            raise SystemExit(f"theme: {link} is a regular file, refusing to replace it")
        tmp = directory / f".{name}.tmp"
        tmp.unlink(missing_ok=True)
        tmp.symlink_to(target)  # relative: sibling file in the same directory
        os.replace(tmp, link)


def set_desktop_scheme(theme: str) -> None:
    run("gsettings", "set", "org.gnome.desktop.interface", "gtk-theme", GTK_THEME[theme], check=True)
    run("gsettings", "set", "org.gnome.desktop.interface", "color-scheme", COLOR_SCHEME[theme], check=True)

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
    if theme == "dark":
        if current and current != KDE_DARK_SCHEME:
            KDE_LIGHT_STATE.write_text(current + "\n")
        scheme = KDE_DARK_SCHEME
    else:
        scheme = KDE_LIGHT_STATE.read_text().strip() if KDE_LIGHT_STATE.exists() else KDE_LIGHT_DEFAULT
    if scheme != current:
        run("plasma-apply-colorscheme", scheme, check=True)


def reload_apps(theme: str) -> None:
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
    # The tmux server's process is named "tmux: server", so ask tmux itself.
    if shutil.which("tmux") and run("tmux", "list-sessions").returncode == 0:
        run("tmux", "set", "-g", "@theme", theme)
        run("tmux", "source-file", str(CONFIG / "tmux" / "tmux.conf"))
    wallpaper = CONFIG / "hypr" / "wallpaper.sh"
    if wallpaper.exists() and running("awww-daemon"):
        subprocess.Popen([str(wallpaper)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)


def apply(theme: str) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    STATE.write_text(theme + "\n")
    link_colors(theme)
    set_desktop_scheme(theme)
    reload_apps(theme)
    run("notify-send", "-a", "Theme", "-i",
        "weather-clear-night" if theme == "dark" else "weather-clear",
        "Theme", f"Everforest {theme.capitalize()}")


def menu() -> None:
    current = saved_theme()
    options = [("light", "󰖨  Light"), ("dark", "󰖔  Dark")]
    lines = [f"{label}{'   (current)' if key == current else ''}" for key, label in options]
    res = subprocess.run(
        ["rofi", "-dmenu", "-i", "-p", "Theme", "-format", "i",
         "-selected-row", str(THEMES.index(current)),
         "-theme-str", "window {width: 320px;} listview {lines: 2;}"],
        input="\n".join(lines) + "\n", capture_output=True, text=True)
    if res.returncode != 0 or not res.stdout.strip():
        return  # cancelled
    choice = options[int(res.stdout.strip())][0]
    if choice != current:
        apply(choice)


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "menu"
    if cmd in THEMES:
        apply(cmd)
    elif cmd == "toggle":
        apply("dark" if saved_theme() == "light" else "light")
    elif cmd == "ensure":
        link_colors(saved_theme())
    elif cmd == "current":
        print(saved_theme())
    elif cmd == "menu":
        menu()
    else:
        print(__doc__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
