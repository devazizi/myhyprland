#!/usr/bin/env python3
"""Install the alihypr dotfiles into the current user's home.

Dry run by default: prints what would change. Pass --apply to act.

  config/<app>/...       -> ~/.config/<app>/...   symlink (or copy with --copy)
  home/...               -> ~/...                 symlink (dotfiles outside ~/.config, e.g. .vimrc)
  config/hypr/machine/*  -> ~/.config/hypr/*      copied only if missing
                                                  (nwg-displays rewrites them)
  wallpapers/...         -> ~/Pictures/wallpapers  copied only if missing

Any existing file that would be replaced is moved to
~/.local/state/alihypr/backup-<timestamp>/ with its path relative to $HOME,
so rollback is a plain copy back. Packages are not installed by this script;
see README.md.
"""

from __future__ import annotations

import argparse
import filecmp
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent
HOME = Path.home()
CONFIG_SRC = REPO / "config"
HOME_SRC = REPO / "home"
MACHINE_SRC = CONFIG_SRC / "hypr" / "machine"
WALLPAPER_SRC = REPO / "wallpapers"
CONFIG_DST = HOME / ".config"
WALLPAPER_DST = HOME / "Pictures" / "wallpapers"


def plan() -> list[tuple[Path, Path, str]]:
    """Return (source, destination, mode) for every managed file."""
    items: list[tuple[Path, Path, str]] = []
    for src in sorted(CONFIG_SRC.rglob("*")):
        if not src.is_file() or "__pycache__" in src.parts:
            continue
        if MACHINE_SRC in src.parents:
            items.append((src, CONFIG_DST / "hypr" / src.name, "seed"))
        else:
            items.append((src, CONFIG_DST / src.relative_to(CONFIG_SRC), "link"))
    for src in sorted(HOME_SRC.rglob("*")):
        if src.is_file():
            items.append((src, HOME / src.relative_to(HOME_SRC), "link"))
    for src in sorted(WALLPAPER_SRC.rglob("*")):
        if src.is_file() and src.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            items.append((src, WALLPAPER_DST / src.relative_to(WALLPAPER_SRC), "seed"))
    return items


def up_to_date(src: Path, dst: Path, copy: bool) -> bool:
    if copy:
        return dst.is_file() and not dst.is_symlink() and filecmp.cmp(src, dst, shallow=False)
    return dst.is_symlink() and dst.resolve() == src


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--apply", action="store_true", help="make the changes (default: dry run)")
    parser.add_argument("--copy", action="store_true", help="copy files instead of symlinking them")
    args = parser.parse_args()

    backup = HOME / ".local" / "state" / "alihypr" / f"backup-{datetime.now():%Y%m%d-%H%M%S}"
    changed = backed_up = 0

    for src, dst, mode in plan():
        if mode == "seed":
            if dst.exists():
                continue
            action = "seed"
        elif up_to_date(src, dst, args.copy):
            continue
        else:
            action = "copy" if args.copy else "link"

        replace = dst.exists() or dst.is_symlink()
        print(f"{action:5} {dst}{'  (existing file backed up)' if replace else ''}")
        changed += 1
        if not args.apply:
            continue

        if replace:
            target = backup / dst.relative_to(HOME)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(dst), str(target))
            backed_up += 1
        dst.parent.mkdir(parents=True, exist_ok=True)
        if action == "link":
            dst.symlink_to(src)
        else:
            shutil.copy2(src, dst)

    if changed == 0:
        print("Nothing to do: everything is already installed.")
    elif not args.apply:
        print(f"\nDry run: {changed} change(s). Re-run with --apply to make them.")
    else:
        print(f"\nApplied {changed} change(s).")
        if backed_up:
            print(f"Backed up {backed_up} file(s) to {backup}")
        # Create the light/dark colour links (waybar/colors.css, ...) for the
        # saved theme; the styles import them and fail to load without them.
        theme = CONFIG_DST / "hypr" / "theme.py"
        if theme.exists():
            subprocess.run([sys.executable, str(theme), "ensure"], check=False)
        print("Reload with: hyprctl reload  (waybar/swaync: restart them or log out and in)")
        print("Switch light/dark with Super+T or: ~/.config/hypr/theme.py dark")
    return 0


if __name__ == "__main__":
    sys.exit(main())
