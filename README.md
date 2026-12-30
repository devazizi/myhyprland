# alihypr

A Gruvbox Light/Dark Hyprland desktop for Manjaro/Arch (switch with `Super+T`), built around a layered forest wallpaper: floating pill waybar, frosted-glass
rofi/swaync/OSD, KDE-style keybindings, EN/FA keyboard layouts with Persian fonts, a
scheduled night light, and animated wallpaper transitions.

Written for **Hyprland 0.57** with the **Lua config** (`hyprland.lua`, `hl.*` API).
It does not work with the older `hyprland.conf` syntax, and it runs side by side with
KDE Plasma on the same machine (Dolphin, Breeze icons, KDE portal).

## Repository layout

```
alihypr/
├── install.py              # dry-run-by-default installer (symlinks + backups)
├── packages/
│   ├── pacman.txt          # official repo packages (required)
│   ├── aur.txt             # AUR packages
│   └── optional.txt        # nice-to-have, all have fallbacks
├── config/                 # mirrors ~/.config
│   ├── hypr/
│   │   ├── hyprland.lua    # main compositor config
│   │   ├── hyprlock.conf   # lock screen (colours: themes/gruvbox-{light,dark}-hyprlock.conf)
│   │   ├── theme.py        # light/dark switcher (see "Theme")
│   │   ├── hyprsunset.conf # night light schedule
│   │   ├── *.sh            # helper scripts (see "Scripts")
│   │   └── machine/        # per-machine files, seeded once, owned by nwg-displays
│   ├── waybar/             # bar config, style + themes/gruvbox-{light,dark}.css, power menu
│   ├── rofi/               # launcher theme + themes/gruvbox-{light,dark}.rasi
│   ├── swaync/             # notification center colours (themes/gruvbox-{light,dark}.css)
│   ├── swayosd/            # volume/brightness popup style + themes/gruvbox-{light,dark}.css
│   ├── wlogout/            # logout grid (layout, style, themes/gruvbox-{light,dark}.css, recoloured icons)
│   ├── kitty/              # terminal + light/dark auto themes
│   ├── tmux/               # tmux.conf + status/popup scripts (see "tmux")
│   ├── nvim/               # init.vim: Neovim reuses ~/.vimrc (see "Vim")
│   ├── cliphist/           # clipboard history size (max-items 5000)
│   ├── nwg-displays/       # display layout GUI settings
│   ├── gtk-3.0/ gtk-4.0/   # settings.ini only (adw-gtk3, breeze icons, Bibata cursor)
│   └── fontconfig/         # Noto + Vazirmatn fallback for Persian
├── home/                   # mirrors ~ (dotfiles outside ~/.config)
│   ├── .vimrc              # Vim + Neovim config (see "Vim")
│   ├── .vim/colors/        # kitty-gruvbox (active)
│   └── .local/share/applications/  # "Light theme" / "Dark theme" / "Theme switcher" launcher entries
└── wallpapers/
    ├── forest-light.png              # light theme: layered misty pine forest (day)
    ├── forest-dark.png               # dark theme: same forest at night (moon, stars)
    ├── portrait/forest-{light,dark}-portrait.png
    ├── gen_forest_wallpaper.py       # regenerates the forest images, day and night (Pillow)
    ├── old/devops-light*.png         # previous DevOps wallpapers (not rotated)
    └── gen_devops_wallpaper.py       # regenerates the DevOps images
```

## Components

| Role | Tool | Config |
|---|---|---|
| Compositor | Hyprland 0.57 (Lua) | `hypr/hyprland.lua` |
| Bar | waybar | `waybar/config.jsonc`, `waybar/style.css` |
| Launcher, menus, emoji, calculator | rofi + rofi-emoji + rofi-calc | `rofi/config.rasi` |
| Notifications | swaync | `swaync/style.css` (colors over the stock style) |
| Volume/brightness OSD | swayosd | `swayosd/style.css` |
| Lock screen | hyprlock | `hypr/hyprlock.conf` |
| Idle: dim, lock, screen off, suspend | hypridle | `hypr/hypridle.conf` |
| Night light | hyprsunset | `hypr/hyprsunset.conf`, `hypr/nightlight.sh` |
| Wallpaper | awww (swww fork) | `hypr/wallpaper.sh` |
| Clipboard history | cliphist + wl-clip-persist | `hypr/clipboard.sh`, `cliphist/config` (keeps 5000 entries) |
| Screenshots | grim + slurp | `hypr/screenshot.sh` |
| Polkit agent | hyprpolkitagent (systemd user unit) | started from autostart |
| Network / Bluetooth tray | nm-applet, blueman-applet | waybar modules + `hypr/wifi-menu.sh` |
| Monitor layout | nwg-displays | writes `hypr/monitors.lua`, `hypr/workspaces.lua` |
| Terminal / files | kitty / dolphin | `kitty/` |
| Multiplexer | tmux 3.6+ | `tmux/tmux.conf`, `tmux/scripts/` |
| Logout grid | wlogout | `wlogout/` (styled, not bound by default) |

### Autostart (`hl.on("hyprland.start")`)

hyprpolkitagent, waybar, swaync, nm-applet, blueman-applet, two cliphist watchers
(text and images), wl-clip-persist, awww-daemon, swayosd-server, hyprsunset, hypridle, then
`wallpaper.sh` after one second.

## Install

Prerequisites: Manjaro/Arch, a display manager that lists Hyprland sessions (SDDM here),
and an AUR helper (`yay`) for the AUR list.

1. Clone:

   ```bash
   git clone <remote-url> ~/Workspace/alihypr
   ```

2. Install packages:

   ```bash
   sed -e 's/#.*//' -e '/^\s*$/d' ~/Workspace/alihypr/packages/pacman.txt | sudo pacman -S --needed -
   ```

   ```bash
   sed -e 's/#.*//' -e '/^\s*$/d' ~/Workspace/alihypr/packages/aur.txt | yay -S --needed -
   ```

   ```bash
   sed -e 's/#.*//' -e '/^\s*$/d' ~/Workspace/alihypr/packages/optional.txt | sudo pacman -S --needed -
   ```

3. Preview, then apply the dotfiles:

   ```bash
   python3 ~/Workspace/alihypr/install.py
   ```

   ```bash
   python3 ~/Workspace/alihypr/install.py --apply
   ```

   - Files under `config/` are **symlinked** into `~/.config`, so editing either side edits
     the repo. Use `--copy` for plain copies instead.
   - `config/hypr/machine/*` and the wallpapers are **copied only if missing**: nwg-displays
     rewrites the monitor files and they differ per machine.
   - Every file that gets replaced is moved to `~/.local/state/alihypr/backup-<timestamp>/`.
   - Re-running is idempotent (`Nothing to do` when everything is in place).

4. Log out and pick **Hyprland** in the display manager, or run `hyprctl reload` in a running
   session (restart waybar/swaync for their changes).

### Verify

```bash
hyprctl version | head -1
```

```bash
hyprctl configerrors
```

Expected: Hyprland 0.57.x and no config errors. Then check that waybar, the tray icons and
notifications (`notify-send test`) show up.

### Rollback

Remove the symlinks the installer created and copy the backup back:

```bash
find ~/.config -type l -lname "$HOME/Workspace/alihypr/*" -print -delete
```

```bash
cp -a ~/.local/state/alihypr/backup-<timestamp>/. ~/
```

## Keybindings

`SUPER` is the main modifier.

### Apps and menus

| Keys | Action |
|---|---|
| `SUPER + Q` | kitty |
| `SUPER + E` | dolphin |
| `SUPER + R` | rofi app launcher |
| `SUPER + V` | clipboard history (cliphist) |
| `SUPER + TAB` | window overview, grouped by workspace (`overview.sh`) |
| `SUPER + .` | emoji picker |
| `SUPER + =` | calculator (rofi-calc) |
| `SUPER + N` | toggle night light |
| `SUPER + T` | light/dark theme picker (rofi) |
| `SUPER + W` | next random wallpaper |
| `SUPER + ESC` | power menu (lock / logout / suspend / reboot / shutdown) |
| `SUPER + M` | exit Hyprland (`hyprshutdown` if installed) |
| `CTRL + ALT + L`, `XF86ScreenSaver` | lock (hyprlock, never stacked twice) |
| `ALT + SHIFT` / `SHIFT + ALT` | switch EN/FA on all keyboards |

### Windows

| Keys | Action |
|---|---|
| `SUPER + C` | close window |
| `SUPER + F` | fullscreen |
| `SUPER + SHIFT + V` | toggle floating |
| `SUPER + P` | pseudo-tile |
| `SUPER + I / J / K / L` | focus up / left / down / right |
| `SUPER + arrows` | focus in direction |
| `SUPER + SHIFT + arrows` | move window |
| `SUPER + CTRL + arrows` | resize by 40 px (repeats) |
| `SUPER + LMB / RMB drag` | move / resize |
| `ALT + TAB` | cycle windows and raise |

### Workspaces and monitors

| Keys | Action |
|---|---|
| `SUPER + 1..5` | go to workspace (five only) |
| `SUPER + SHIFT + 1..5` | move window to workspace |
| `SUPER + ALT + left/right`, `SUPER + scroll` | previous / next workspace |
| `SUPER + S` / `SUPER + SHIFT + S` | toggle / send to scratchpad `special:magic` |
| `SUPER + SHIFT + < / >` | move current workspace to previous / next monitor |
| 3-finger horizontal swipe | switch workspace |

### Screenshots (saved to `~/Pictures/Screenshots` and copied)

| Keys | Capture |
|---|---|
| `Print` | focused monitor |
| `SUPER + Print` | active window |
| `SHIFT + Print`, `SUPER + SHIFT + Print` | select region (Esc cancels) |
| `CTRL + Print` | all monitors |

Media keys: volume/mute/mic-mute go through swayosd (with `wpctl` fallback); brightness keys
go through `hypr/brightness.sh` (controls the focused monitor — laptop via swayosd/`brightnessctl`,
external monitors via `ddcutil` DDC/CI; `SUPER + brightness` targets the external monitor). All
work on the lock screen; play/pause/next/prev use `playerctl`.

## Scripts

All in `config/hypr/` unless noted, all `set -euo pipefail` bash.

| Script | Usage | Notes |
|---|---|---|
| `wallpaper.sh` | no args | Random image per monitor from `$WALLPAPER_DIR` (default `~/Pictures/wallpapers`), portrait monitors use `portrait/`. Files named `lock*` are skipped. Grow transition from the cursor on the focused monitor. Falls back to `/usr/share/hypr`. |
| `screenshot.sh` | `screen\|window\|area\|all` | `$SCREENSHOT_DIR` overrides the output folder. |
| `clipboard.sh` | `copy\|delete\|wipe` | rofi picker over cliphist. |
| `overview.sh` | no args | All mapped windows with app icons; picking one focuses it across workspaces/monitors. |
| `nightlight.sh` | `toggle\|status` | Toggles 4800 K via `hyprctl hyprsunset`; `status` prints JSON for waybar and refreshes it with `SIGRTMIN+9`. |
| `wifi-menu.sh` | no args | rofi + nmcli network picker. Never handles passwords; nm-applet's secret agent asks for them. |
| `lock-status.sh` | no args | Battery text for the hyprlock corner; sums all `BAT*`, prints nothing without a battery. |
| `brightness.sh` | `[--target focused\|internal\|external] up\|down\|set\|get\|bus` | Laptop backlight (`swayosd`/`brightnessctl`) and external monitor DDC/CI (`ddcutil`). |
| `waybar/power-menu.sh` | no args | rofi power menu used by the bar button and `SUPER + ESC`. |

## Jalali calendar

`config/waybar/calendar.py` (Python, stdlib only for the bar; GTK4 + gtk4-layer-shell
for the popup).

- **Bar pill** (`custom/jalali`, replaces waybar's clock): Jalali date and 24 h time in
  Persian, e.g. `۱۴ آذر ۱۴۰۵ · ۱۳:۴۸:۰۵`. `calendar.py watch` runs continuously and prints
  every second, sleeping only to the next second boundary (so it is right straight after
  suspend); tabular digits keep the pill width steady. Red on Fridays and fixed holidays. Hover: full date in both calendars plus
  the time. Right click toggles the date between short and long
  (`شنبه ۱۴ آذر ۱۴۰۵`); the choice is saved in `~/.local/state/alihypr/calendar-format`.
- **Popup** (left click; close with a click outside, a second click on the pill, or
  `Esc` once it has been clicked): Jalali month grid laid out right to left (Saturday
  on the right) with Persian numerals and the Gregorian day under each date, Fridays
  and fixed official holidays in red, today in the accent gradient. Days of the
  neighbouring months fill the grid faded; clicking one moves to that month. The footer
  card shows the selected day in both calendars, how far it is from today
  (`امروز`, `فردا`, `۳ روز دیگر`) and the holiday name. Navigate with the arrow buttons,
  mouse wheel, `Left`/`Right` or `PageUp`/`PageDown`; `Home` or `امروز` jumps back to
  today. Same look as Quick Settings (gradient accent, shadow, pop-in), placed under
  the cursor; colours come from `waybar/themes/gruvbox-*.css`, so it follows the
  light/dark switch.
- **Conversion:** the jalaali-js algorithm. `calendar.py test` checks known dates and a
  day-by-day round trip for 1300-1500; it was also compared with ICU's Persian calendar
  for every day from 1950 to 2100 (no differences).
- **Limits:** only the fixed solar holidays are marked (Nowruz, 12-13 Farvardin,
  14-15 Khordad, 22 Bahman, 29 Esfand). Lunar holidays depend on the announced moon
  sighting and are not included.
- Requires `gtk4`, `gtk4-layer-shell`, `python-gobject` and the Vazirmatn font.

## Quick Settings (GNOME-style)

`config/waybar/quicksettings.py` (GTK4 + gtk4-layer-shell, same approach and theme
colours as the calendar).

- **Status pill** (`group/quick`): network, Bluetooth, volume and battery icons share one
  pill. Click any of them to open the panel. Right click: network opens the Wi-Fi list,
  Bluetooth the device list, volume mutes; scrolling on the volume icon still changes it.
  The separate brightness and night-light pills are gone (both are in the panel).
- **Panel**, under the cursor on the focused monitor:
  - top row: battery, screenshot (area), Settings (KDE System Settings), lock, power menu
  - sliders: output volume (icon = mute, arrow = choose output device), screen brightness
    (plus an external monitor slider when `ddcutil` detects a DDC/CI display)
  - tiles: Wi-Fi and Bluetooth (arrow opens the network / device list), Power Mode
    (cycles power-saver / balanced / performance), Night Light, Dark Style (`theme.py`),
    Do Not Disturb (swaync), Microphone mute, Airplane Mode (`rfkill block all`)
  - Wi-Fi page: networks by signal, click to join; Rescan; nm-connection-editor link.
    Joining a *new secured* network closes the panel first so nm-applet's password
    dialog is not hidden under it. Bluetooth page: paired devices with battery level,
    click to connect / disconnect; blueman-manager link. Sound page: output devices.
- Closes on a click outside the card, a second click on the pill, or `Esc` (once the
  panel has been clicked). It never grabs the keyboard on its own (`ON_DEMAND`) and
  starts with no button focused, so typing in another window cannot press its buttons.
- `quicksettings.py wifi|bt|audio` opens straight on that page. All commands run
  asynchronously; apps are started through `hyprctl dispatch` so they outlive the panel.
- Opens in about one second (Python + GTK start-up).

## tmux

`config/tmux/tmux.conf` is the only tmux config (tmux reads `~/.config/tmux/tmux.conf`;
do not keep a `~/.tmux.conf`). Needs tmux 3.6+ (tested on 3.8) and a Nerd Font.

- **Theme:** Gruvbox Light (default) or Gruvbox Dark, toggled with
  `prefix + T`. Colors live in `@c_*` options; the scripts read them via `scripts/_palette.sh`
  so status pills and fzf popups follow the theme.
- **Status bar:** bottom, transparent, pill style. Session badge changes color by mode
  (normal green, prefix yellow, copy purple, synced panes red). Git branch pill on clients
  wider than 150 columns, then date/time.
- **Prefixes:** `C-b` and `C-a`. Reload with `prefix + r`.
- **Copy mode:** vi keys; everything copies to the Wayland clipboard with `wl-copy`
  (and OSC 52). Double/triple click copies a word/line.
- **Plugins:** TPM with tmux-resurrect and tmux-continuum, loaded only if TPM is cloned:

  ```bash
  git clone https://github.com/tmux-plugins/tpm ~/.config/tmux/plugins/tpm
  ```

  then `prefix + I`. `plugins/` is not tracked.

| Keys | Action |
|---|---|
| `prefix + c` / `M-n` | new window in the current directory |
| `prefix + \|` `%` / `-` `"` | split side by side / stacked (keeps directory) |
| `prefix + \` / `_` | full-height / full-width split |
| `prefix + h j k l`, `M-h j k l` | select pane |
| `C-h j k l` | move between panes and vim splits (vim-tmux-navigator; no wrap) |
| `prefix + H J K L` | resize pane by 5 |
| `M-z` | zoom pane |
| `M-1..9`, `M-H` / `M-L` | select window / previous / next |
| `prefix + Tab` / `BSpace` | last window / last session |
| `prefix + y` | toggle synchronize-panes |
| `prefix + f` | fuzzy session picker; creates sessions for `~/Workspace/*` (`$TMUX_PROJECT_ROOTS`) |
| `prefix + t` | persistent scratch terminal popup |
| `prefix + e` | yazi popup in the current directory |
| `prefix + u` | pick URLs from the pane (enter opens, `C-y` copies) |
| `prefix + C-k` / `C-n` | switch kube context / namespace (fzf) |
| `prefix + Enter` / `/` | copy mode / incremental search |
| `prefix + Q` | kill session (with confirmation) |

`scripts/kube-status.sh` and `scripts/battery-status.sh` are ready-made status pills that
are not wired into `status-right` by default; contexts matching `@kube_danger_regex`
(`prod`) render red.

## Vim

`home/.vimrc` is shared by Vim and Neovim (`config/nvim/init.vim` just sources it).
Plugins are managed by [vim-plug](https://github.com/junegunn/vim-plug), which the vimrc
downloads on first start and then runs `:PlugInstall`; nothing under `~/.vim/plugged`,
`~/.vim/autoload`, `~/.vim/undo` or `~/.vim/swaps` is tracked.

- Theme: `kitty-gruvbox` (matches the kitty themes), following the desktop light/dark
  preference over D-Bus on focus; `:ToggleTheme` flips it manually.
- Leader is `Space`: `<leader>w` save, `q` quit, `h` clear search, `f` files (fzf), `b` buffers.
- `C-h/j/k/l` move across Vim splits and tmux panes (vim-tmux-navigator).

Verify after install (prints `kitty-gruvbox`):

```bash
vim -Nu ~/.vimrc -es -c 'redir! > /dev/stdout | echo g:colors_name | redir END' -c 'qa!'
```

## Theme

Gruvbox Light or Dark everywhere.

### Switching light/dark

`Super + T` opens a rofi picker; the app launcher (`Super + R`) also has "Light theme",
"Dark theme" and "Theme switcher" entries. From a shell:

```bash
~/.config/hypr/theme.py dark      # or: light | toggle | menu | current
```

The choice is saved in `~/.local/state/alihypr/theme` and survives logout. `theme.py`:

| Part | How it switches |
|---|---|
| waybar, rofi, swaync, swayosd, wlogout, hyprlock, kitty, tmux, gtk-3.0, gtk-4.0 | relative symlink next to the config (`waybar/colors.css` -> `themes/gruvbox-dark.css`, `rofi/colors.rasi`, `swaync/colors.css`, `swayosd/colors.css`, `wlogout/theme.css`, `hypr/hyprlock-colors.conf`, `hypr/hyprland-colors.lua`, `kitty/current-theme.conf`, `tmux/colors.conf`, `gtk-3.0/colors.css`, `gtk-4.0/colors.css`) that the main style imports; the links live only in `~/.config`, not in the repo |
| Hyprland borders and shadows | `hyprland.lua` reads the state file on load; `theme.py` runs `hyprctl reload` |
| GTK apps | `gsettings` `gtk-theme` (`adw-gtk3` / `adw-gtk3-dark`) and `color-scheme` |
| kitty, Vim | follow the freedesktop colour scheme on their own (auto themes, `FocusGained`) |
| Qt/KDE apps (Dolphin) | `plasma-apply-colorscheme BreezeDark`; going back to light restores the scheme you had (remembered in `~/.local/state/alihypr/kde-light-scheme`). This also changes Plasma's colours when you log into KDE. |
| tmux | sets `@theme` on the running server and re-sources `tmux.conf` |
| wallpaper | `wallpaper.sh` only uses images tagged for the theme (`*-light*` / `*-dark*`; untagged images are used in both) |

At login, autostart runs `theme.py ensure` before waybar and swaync so the links match the
saved theme; `install.py --apply` runs it too. To add a third theme, add
`colors-<name>.*` files next to each link and a palette in `hyprland.lua`.

### Light palette

| Role | Colour | Used for |
|---|---|---|
| bg0 / bg1 / bg2 / bg3 | `#fbf1c7` / `#ebdbb2` / `#d5c4a1` / `#bdae93` | surfaces, bar pills, cards |
| text | `#3c3836` (dimmed `#665c54`) | labels, clock |
| accent | yellow `#b57614` | focused border, selections, bar border, lock avatar |
| accent 2 | orange `#af3a03` | border gradient end |
| warning / error | orange `#af3a03` / red `#9d0006` | Caps Lock, low battery / failures |
| info | blue `#076678`, green `#79740e`, purple `#8f3f71` | workspace pill, brightness, clock |

### Dark palette

| Role | Colour | Used for |
|---|---|---|
| bg0 / bg1 / bg2 / bg3 | `#282828` / `#3c3836` / `#504945` / `#665c54` | surfaces, bar pills, cards |
| text | `#ebdbb2` (dimmed `#bdae93`) | labels, clock |
| accent | yellow `#fabd2f` | focused border, selections, bar border, lock avatar |
| accent 2 | orange `#fe8019` | border gradient end |
| warning / error | orange `#fe8019` / red `#fb4934` | Caps Lock, low battery / failures |
| info | blue `#83a598`, green `#b8bb26`, purple `#d3869b` | workspace pill, brightness, clock |

tmux can still be toggled on its own with `prefix + T`. wlogout icons are recoloured per
theme (`icons/*-gruvbox-light-{fg,bg}.png` and `icons/*-gruvbox-dark-{fg,bg}.png`).

- Windows: 2 px gaps, 8 px rounding, aqua-to-green gradient border on focus, soft shadow.
- Blur: on for waybar, rofi, swaync, swayosd and wlogout layers (`ignore_alpha = 0.2`).
- Animations: spring-based window motion, popin open/close, sliding workspaces.
- Fonts: JetBrainsMono Nerd Font (bar, rofi, lock), ComicShannsMono Nerd Font (kitty),
  Vazirmatn (GTK UI and Persian fallback), Noto for Latin.
- Cursor: Bibata-Modern-Classic 24. GTK theme: adw-gtk3 / adw-gtk3-dark. Icons: Breeze.
- Kitty uses `current-theme.conf` (symlinked to `themes/<id>.conf` by `theme.py` and reloaded via `SIGUSR1`).
- Lock screen: blurred wallpaper, date and large clock (Noto Sans), a frosted login card
  with an avatar circle, user name, password field (orange outline on Caps Lock, attempt
  counter on failure) and a clickable EN/FA layout switch; host in the bottom-left corner,
  battery bottom-right. Replace the avatar glyph with a photo via an `image` widget
  (`path = ~/.face`, `rounding = -1`).
- Wallpaper: a flat, layered forest (warm sky, soft sun, misty mountains, five pine
  layers darkening towards the viewer). `wallpaper.sh` picks only from the top level of
  `~/Pictures/wallpapers` (and `portrait/`), so images in `old/` are kept but not shown;
  move one back up to put it in the rotation. The lock screen uses the same image.
- Regenerate the wallpapers (deterministic, 3840x2160 + 2160x3840; the forest takes
  about two minutes):

  ```bash
  python3 ~/Workspace/alihypr/wallpapers/gen_forest_wallpaper.py ~/Pictures/wallpapers
  ```

  ```bash
  python3 ~/Workspace/alihypr/wallpapers/gen_devops_wallpaper.py ~/Pictures/wallpapers/old
  ```

## Machine-specific settings

Adjust these on a new machine:

| Where | Value | What to change |
|---|---|---|
| `hypr/monitors.lua`, `hypr/workspaces.lua` | eDP-1 + HDMI-A-2 side by side | Run `nwg-displays` and apply; it rewrites both files. |
| `hypr/hyprlock.conf` | `background { monitor = eDP-1 / HDMI-A-2 }` | Your output names (`hyprctl monitors`). |
| `waybar/config.jsonc` | `network.interface = wlp58s0` | Your Wi-Fi interface (`ip link`). |
| `waybar/config.jsonc` | `backlight.device = intel_backlight` | `ls /sys/class/backlight`. |
| `hypr/hypridle.conf` | `tpacpi::kbd_backlight` (ThinkPad) | `ls /sys/class/leds \| grep kbd`; drop that listener if none. |
| `hypr/hyprland.lua` | `hl.device({ name = "epic-mouse-v1" })` | Example from upstream; harmless if absent. |
| `hypr/hyprland.lua` | `kb_layout = "us,ir"` | Your layouts. |
| `hypr/hyprsunset.conf` | on 19:30, off 07:00, 4800 K | Schedule and temperature. |

## Known quirks

- Idle timeline (hypridle): 4:00 dim screen and keyboard light, 5:00 lock, 5:30 screen
  off, 15:00 suspend on battery only. Lid close and manual suspend lock first. Video
  players and fullscreen browser video pause the timers (idle inhibitors).
- KDE Plasma owns the cursor for GTK and X11 apps: it rewrites `gtk-*/settings.ini` and
  `xsettingsd.conf` from `kcminputrc`. Keep `kcminputrc` `[Mouse] cursorTheme` set to
  `Bibata-Modern-Classic`, or Plasma puts `breeze_cursors` back. `xsettingsd.conf` is not
  tracked because only the Plasma session uses it.
- `ALT + TAB` is bound twice on purpose: cycle to the next window, then raise it.
- Old `hyprctl dispatch <name>` syntax is parsed as Lua in 0.57; dispatches from scripts
  use the `hyprctl dispatch 'hl.dsp.…'` form.
- GTK `gtk.css`/`colors.css` and `gtkrc*` are generated by KDE Plasma and are deliberately
  not tracked; only `settings.ini` is.

## Troubleshooting

| Symptom | Check |
|---|---|
| Black background, no wallpaper | `pgrep awww-daemon`; run `~/.config/hypr/wallpaper.sh` in a terminal for errors; make sure `~/Pictures/wallpapers` has images. |
| Waybar network shows offline on Wi-Fi | Wrong `network.interface`; see machine-specific table. |
| Clipboard history empty | `pgrep -af "cliphist store"` should show two watchers. |
| Night light icon stale | `pkill -RTMIN+9 waybar`; `hyprctl hyprsunset temperature`. |
| Config errors after edits | `hyprctl configerrors`; Lua errors name the line in `hyprland.lua`. |
| Polkit prompts never appear | `systemctl --user status hyprpolkitagent`. |
