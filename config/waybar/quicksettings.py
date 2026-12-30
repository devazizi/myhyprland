#!/usr/bin/env python3
"""GNOME-style Quick Settings panel for Hyprland (GTK4 + gtk4-layer-shell).

  quicksettings.py         open the panel, or close it if it is already open
  quicksettings.py PAGE    open straight on a page: wifi, bt or audio

Opened from the waybar status pill (network, Bluetooth, volume, battery).
Covers the screen with a transparent layer so a click outside the card, Esc
(after the panel has been clicked; it never grabs the keyboard on its own),
or a second click on the pill closes it. Placed under the mouse cursor on the
focused monitor.

  top row     battery, screenshot, settings (KDE System Settings), lock, power
  sliders     output volume (icon mutes, arrow picks the output device),
              screen brightness
  tiles       Wi-Fi, Bluetooth (arrows open network / device lists),
              Power Mode, Night Light, Dark Style, Do Not Disturb,
              Microphone, Airplane Mode

Backends: nmcli, bluetoothctl, wpctl/pactl, brightnessctl,
power-profiles-daemon (D-Bus), rfkill, swaync-client, ~/.config/hypr/nightlight.sh
and theme.py. Every command runs asynchronously, so a slow scan or Bluetooth connect never
freezes the panel. Apps are started through Hyprland (hyprctl dispatch) so
they outlive the panel and run in the normal session.

Joining a secured network that has no saved profile closes the panel first:
NetworkManager then asks for the password through nm-applet's dialog, which
the panel would otherwise cover.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import sys
import time
from pathlib import Path

HOME = Path.home()
STATE_DIR = Path(os.environ.get("XDG_STATE_HOME", HOME / ".local" / "state")) / "alihypr"
WAYBAR_DIR = HOME / ".config" / "waybar"
HYPR_DIR = HOME / ".config" / "hypr"
LAYER_SHELL_LIB = "/usr/lib/libgtk4-layer-shell.so"
APP_ID = "ir.alihypr.QuickSettings"
CARD_WIDTH = 392
PPD_BUS = "org.freedesktop.UPower.PowerProfiles"
PPD_PATH = "/org/freedesktop/UPower/PowerProfiles"
DBUS_PROPS = "org.freedesktop.DBus.Properties"

# Nerd Font (Material Design) glyphs, written as escapes so editors keep them.
I = {
    "wifi": ["\U000F091F", "\U000F0922", "\U000F0925", "\U000F0928"], "wifi_off": "\U000F092D",
    "lock": "\U000F033E", "bt": "\U000F00AF", "bt_off": "\U000F00B2", "bt_on": "\U000F00B1",
    "vol": ["\U000F057F", "\U000F0580", "\U000F057E"], "mute": "\U000F075F",
    "bright": "\U000F00E0", "bright_ext": "\U000F0379", "night": "\U000F0594", "dark": "\U000F050E", "power_mode": "\U000F04C5",
    "dnd": "\U000F009B", "bell": "\U000F009A", "plane": "\U000F001D",
    "mic": "\U000F036C", "mic_off": "\U000F036D", "next": "\U000F0142", "back": "\U000F0141",
    "check": "\U000F012C", "camera": "\U000F0100", "cog": "\U000F0493", "power": "\U000F0425",
    "headphones": "\U000F02CB", "speaker": "\U000F04C3", "refresh": "\U000F0450",
    "bat": ["\U000F007A", "\U000F007B", "\U000F007C", "\U000F007D", "\U000F007E",
            "\U000F007F", "\U000F0080", "\U000F0081", "\U000F0082", "\U000F0079"],
    "bat_charge": "\U000F0084",
}
PROFILE_NAMES = {"power-saver": "Power Saver", "balanced": "Balanced", "performance": "Performance"}


def theme_colors() -> dict[str, str]:
    css = WAYBAR_DIR / "colors.css"
    if not css.exists():
        theme_file = STATE_DIR / "theme"
        theme = theme_file.read_text().strip() if theme_file.exists() else "gruvbox-light"
        if theme in ("light", "dark"):
            theme = f"gruvbox-{theme}"
        css = WAYBAR_DIR / "themes" / f"{theme}.css"
    if not css.exists():
        css = WAYBAR_DIR / "themes" / "gruvbox-light.css"
    return dict(re.findall(r"@define-color\s+(\w+)\s+(#[0-9a-fA-F]{6})", css.read_text()))


def battery() -> tuple[int, bool] | None:
    """(percent, charging) summed over every BAT*, or None without a battery."""
    now = full = 0
    charging = False
    for b in Path("/sys/class/power_supply").glob("BAT*"):
        try:
            n = int((b / "energy_now").read_text())
            f = int((b / "energy_full").read_text())
        except (OSError, ValueError):
            continue
        now, full = now + n, full + f
        charging |= (b / "status").read_text().strip() == "Charging"
    return (now * 100 // full, charging) if full else None


def uptime() -> str:
    try:
        secs = int(float(Path("/proc/uptime").read_text().split()[0]))
    except (OSError, ValueError):
        return ""
    d, rem = divmod(secs, 86400)
    h, m = divmod(rem // 60, 60)
    return "up " + (f"{d}d {h}h" if d else f"{h}h {m}m" if h else f"{m}m")


def _is_dark(hex_color: str) -> bool:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (0.299 * r + 0.587 * g + 0.114 * b) < 128


def css(c: dict[str, str]) -> str:
    dark = _is_dark(c["base"])
    base = c["base"]
    mantle = c["mantle"]
    surf0 = c["surface0"]
    surf1 = c["surface1"]
    muted = c["overlay0"]
    text = c["text"]
    subtext = c["subtext"]
    yellow = c["yellow"]
    peach = c["peach"]
    teal = c["teal"]
    blue = c["blue"]
    green = c["green"]
    pink = c["pink"]
    red = c["red"]

    card_bg = f"alpha({base}, 0.93)" if dark else f"alpha({base}, 0.95)"
    card_border = f"alpha({surf1}, 0.55)" if dark else f"alpha({muted}, 0.28)"
    card_shadow = "0 18px 44px alpha(black, 0.45)" if dark else "0 14px 34px alpha(black, 0.18)"
    surf_bg = f"alpha({mantle}, 0.85)" if dark else f"alpha({mantle}, 0.72)"
    surf_border = f"alpha({surf1}, 0.35)" if dark else f"alpha({muted}, 0.18)"
    tile_bg = f"alpha({mantle}, 0.72)" if dark else f"alpha({mantle}, 0.62)"
    tile_border = f"alpha({surf1}, 0.32)" if dark else f"alpha({muted}, 0.18)"
    tile_on_a = "0.20" if dark else "0.13"
    tile_on_border_a = "0.42" if dark else "0.34"
    tile_on_hover_a = "0.26" if dark else "0.19"
    btn_bg = f"alpha({mantle}, 0.90)" if dark else f"alpha({mantle}, 0.78)"
    track_bg = f"alpha({surf1}, 0.45)" if dark else f"alpha({muted}, 0.22)"

    def tile_accent(cls: str, color: str) -> str:
        return f"""
    .tile.{cls}.on {{
      background-color: alpha({color}, {tile_on_a});
      box-shadow: inset 0 0 0 1px alpha({color}, {tile_on_border_a});
    }}
    .tile.{cls}.on button.main:hover,
    .tile.{cls}.on button.tarrow:hover {{
      background-color: alpha({color}, {tile_on_hover_a});
    }}
    .tile.{cls}.on .badge {{
      background-color: {color};
      color: {base};
    }}
    .tile.{cls}.on .sub {{
      color: {color};
      font-weight: 600;
    }}"""

    tile_styles = "".join([
        tile_accent("wifi", blue),
        tile_accent("bt", teal),
        tile_accent("power", peach),
        tile_accent("power.saver", green),
        tile_accent("night", yellow),
        tile_accent("dark", pink),
        tile_accent("dnd", pink),
        tile_accent("mic", green),
        tile_accent("plane", peach),
    ])

    return f"""
    window.qs {{ background: transparent; }}
    @keyframes qs-pop {{
      from {{ opacity: 0; transform: translateY(-8px) scale(0.98); }}
      to   {{ opacity: 1; transform: none; }}
    }}
    .card {{
      background-color: {card_bg};
      color: {text};
      border-radius: 20px;
      padding: 16px;
      box-shadow: {card_shadow}, inset 0 0 0 1px {card_border};
      margin: 6px 18px 30px 18px;   /* room for the shadow */
      font-family: "Noto Sans", "Vazirmatn", sans-serif;
      font-size: 13px;
      animation: qs-pop 190ms cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .icon {{ font-family: "JetBrainsMono Nerd Font"; font-size: 15.5px; }}
    .muted {{ color: {muted}; }}
    .small {{ font-size: 11px; }}
    .title {{ font-weight: 650; font-size: 12.5px; color: {text}; }}
    button {{
      background: none; border: none; box-shadow: none; outline: none;
      color: {text}; padding: 0; min-height: 0; min-width: 0;
      transition: all 160ms cubic-bezier(0.22, 1, 0.36, 1);
    }}

    /* header */
    .avatar {{
      min-width: 38px; min-height: 38px; border-radius: 999px;
      background-color: alpha({yellow}, 0.18);
      box-shadow: inset 0 0 0 1px alpha({yellow}, 0.34);
      color: {yellow};
      font-size: 15px; font-weight: 800;
    }}
    .who {{ font-size: 14px; font-weight: 700; color: {text}; }}
    .meta {{ font-size: 11px; color: {subtext}; }}
    .meta .icon {{ font-size: 11.5px; color: {green}; }}
    button.round {{
      min-width: 32px; min-height: 32px; border-radius: 999px;
      background-color: {btn_bg};
      box-shadow: inset 0 0 0 1px {surf_border};
      color: {subtext};
    }}
    button.round:hover {{ background-color: {surf0}; color: {text}; }}
    button.round.danger:hover {{
      background-color: {red}; color: {base};
      box-shadow: inset 0 0 0 1px {red};
    }}

    /* slider section */
    .section {{
      background-color: {surf_bg};
      border-radius: 16px;
      padding: 8px 12px;
      box-shadow: inset 0 0 0 1px {surf_border};
    }}
    .slider-row {{ min-height: 36px; }}
    button.slider-icon {{
      min-width: 30px; min-height: 30px; border-radius: 999px;
      color: {subtext};
    }}
    button.slider-icon:hover, button.arrow:hover {{
      background-color: alpha({surf1}, 0.45);
      color: {text};
    }}
    button.slider-icon.vol {{ color: {teal}; }}
    button.slider-icon.bright {{ color: {yellow}; }}
    button.arrow {{ min-width: 28px; min-height: 28px; border-radius: 999px; color: {subtext}; }}
    .pct {{
      min-width: 38px; font-size: 11px; font-weight: 700; color: {subtext};
      font-feature-settings: "tnum";
    }}
    scale {{ padding: 0 8px; }}
    scale trough {{
      min-height: 6px; border-radius: 999px;
      background-color: {track_bg};
    }}
    scale.vol highlight {{ border-radius: 999px; background-color: {teal}; }}
    scale.bright highlight {{ border-radius: 999px; background-color: {yellow}; }}
    scale slider {{
      min-width: 15px; min-height: 15px; margin: -4.5px;
      border-radius: 999px;
      background-color: {base};
      border: 2px solid {muted};
      box-shadow: 0 1px 4px alpha(black, 0.24);
      transition: all 140ms ease;
    }}
    scale.vol slider {{ border-color: {teal}; }}
    scale.bright slider {{ border-color: {yellow}; }}
    scale slider:hover {{ min-width: 18px; min-height: 18px; margin: -6px; border-width: 2.5px; }}

    /* toggle tiles */
    .tile {{
      border-radius: 16px;
      background-color: {tile_bg};
      min-height: 56px;
      box-shadow: inset 0 0 0 1px {tile_border};
      transition: all 180ms cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .tile button.main {{ border-radius: 16px; padding: 0 6px 0 10px; }}
    .tile button.main:hover, .tile button.tarrow:hover {{
      background-color: alpha({text}, 0.05);
    }}
    .tile button.tarrow {{
      border-radius: 999px; min-width: 26px; min-height: 26px;
      margin: 0 8px 0 0; color: {subtext};
    }}
    .badge {{
      min-width: 34px; min-height: 34px; border-radius: 999px;
      background-color: alpha({muted}, 0.14);
      color: {subtext};
      font-size: 15px;
    }}
    .tile .sub {{ font-size: 11px; color: {muted}; }}
    {tile_styles}

    /* sub pages */
    .page-title {{ font-size: 15.5px; font-weight: 800; color: {text}; }}
    button.row {{ border-radius: 12px; padding: 7px 10px 7px 8px; }}
    button.row:hover {{ background-color: {surf_bg}; }}
    button.row.active {{ background-color: alpha({teal}, 0.14); }}
    button.row.active label {{ color: {teal}; font-weight: 700; }}
    .rowbadge {{
      min-width: 32px; min-height: 32px; border-radius: 999px;
      background-color: {surf_bg}; color: {subtext};
    }}
    button.row.active .rowbadge {{ background-color: {teal}; color: {base}; }}
    button.act {{
      border-radius: 12px; padding: 9px 12px;
      color: {blue}; font-weight: 700;
    }}
    button.act:hover {{ background-color: alpha({blue}, 0.10); }}
    .sep {{ background-color: {surf_border}; min-height: 1px; margin: 6px 0; }}
    switch {{
      border-radius: 999px; background-color: {track_bg};
      border: none; min-height: 24px;
    }}
    switch:checked {{ background-color: {teal}; }}
    switch slider {{
      border-radius: 999px; background-color: {base}; border: none;
      box-shadow: 0 1px 3px alpha(black, 0.25); min-width: 20px; min-height: 20px;
    }}
    .status {{ font-size: 11px; color: {muted}; }}
    """


def main() -> int:
    # gtk4-layer-shell must be loaded before libwayland-client.
    if LAYER_SHELL_LIB not in os.environ.get("LD_PRELOAD", ""):
        env = dict(os.environ, LD_PRELOAD=f"{LAYER_SHELL_LIB} {os.environ.get('LD_PRELOAD', '')}".strip())
        os.execve(sys.executable, [sys.executable, os.path.abspath(__file__), *sys.argv[1:]], env)

    import gi
    gi.require_version("Gtk", "4.0")
    gi.require_version("Gdk", "4.0")
    gi.require_version("Gtk4LayerShell", "1.0")
    gi.require_version("Pango", "1.0")
    from gi.repository import Gdk, Gio, GLib, Gtk, Pango
    from gi.repository import Gtk4LayerShell as Layer

    def label(text: str, *classes: str, xalign: float = 0, **kw) -> Gtk.Label:
        return Gtk.Label(label=text, css_classes=list(classes), xalign=xalign, **kw)

    def icon(glyph: str, *classes: str) -> Gtk.Label:
        return Gtk.Label(label=glyph, css_classes=["icon", *classes])

    class Tile(Gtk.Box):
        """GNOME-style pill toggle: icon + title/subtitle, optional arrow."""

        def __init__(self, glyph: str, title: str, on_toggle, on_arrow=None, kind: str = "") -> None:
            super().__init__(css_classes=["tile"] + ([kind] if kind else []), hexpand=True)
            inner = Gtk.Box(spacing=10)
            # The icon label is the circular badge itself (centred, fixed size).
            self.icon = icon(glyph, "badge")
            self.icon.set_valign(Gtk.Align.CENTER)
            inner.append(self.icon)
            texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, valign=Gtk.Align.CENTER)
            texts.append(label(title, "title", ellipsize=Pango.EllipsizeMode.END, max_width_chars=16))
            self.sub = label("", "sub", ellipsize=Pango.EllipsizeMode.END, max_width_chars=16)
            texts.append(self.sub)
            inner.append(texts)
            main_btn = Gtk.Button(child=inner, css_classes=["main"], hexpand=True)
            main_btn.connect("clicked", lambda _b: on_toggle())
            self.append(main_btn)
            if on_arrow:
                arrow = Gtk.Button(child=icon(I["next"]), css_classes=["tarrow"])
                arrow.connect("clicked", lambda _b: on_arrow())
                self.append(arrow)

        def set_state(self, on: bool, subtitle: str, glyph: str | None = None) -> None:
            (self.add_css_class if on else self.remove_css_class)("on")
            self.sub.set_text(subtitle)
            if glyph:
                self.icon.set_text(glyph)

    class Panel(Gtk.Application):
        def __init__(self) -> None:
            super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.DEFAULT_FLAGS)
            self.win: Gtk.Window | None = None
            self.provider = Gtk.CssProvider()
            self.touched: dict[str, float] = {}   # slider -> last user change
            self.pending: dict[str, int] = {}     # slider -> debounce source id
            self.updating = False
            self.state: dict = {}
            self.ppd_proxy = None
            self.ppd_loading = False
            self.power_seq = 0
            self.start_page = sys.argv[1] if len(sys.argv) > 1 else "main"

        # ---------------------------------------------------------- helpers
        def sh(self, argv: list[str], cb=None) -> None:
            """Run argv asynchronously; cb(ok, output) on completion."""
            try:
                p = Gio.Subprocess.new(argv, Gio.SubprocessFlags.STDOUT_PIPE | Gio.SubprocessFlags.STDERR_MERGE)
            except GLib.Error as e:
                if cb:
                    cb(False, str(e))
                return

            def done(proc, res):
                try:
                    _, out, _ = proc.communicate_utf8_finish(res)
                except GLib.Error as e:
                    out = str(e)
                if cb:
                    cb(proc.get_successful(), out or "")
            p.communicate_utf8_async(None, None, done)

        def launch(self, cmd: str) -> None:
            """Start an app through Hyprland and close the panel."""
            self.sh(["hyprctl", "dispatch", f"hl.dsp.exec_cmd({json.dumps(cmd)})"])
            self.quit()

        def load_css(self) -> None:
            self.provider.load_from_string(css(theme_colors()))

        # ---------------------------------------------------------- window
        def do_activate(self) -> None:
            if self.win is not None:   # second launch: toggle closed
                self.quit()
                return
            self.load_css()
            Gtk.StyleContext.add_provider_for_display(
                Gdk.Display.get_default(), self.provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

            win = Gtk.Window(application=self, css_classes=["qs"])
            Layer.init_for_window(win)
            Layer.set_namespace(win, "alihypr-quicksettings")
            Layer.set_layer(win, Layer.Layer.OVERLAY)
            for edge in (Layer.Edge.TOP, Layer.Edge.BOTTOM, Layer.Edge.LEFT, Layer.Edge.RIGHT):
                Layer.set_anchor(win, edge, True)
            Layer.set_exclusive_zone(win, -1)              # cover the bar too
            # ON_DEMAND, not EXCLUSIVE: the panel gets keys only after it is
            # clicked, so typing in another window can never press its buttons.
            Layer.set_keyboard_mode(win, Layer.KeyboardMode.ON_DEMAND)
            mon_x, mon_w = self.place_on_focused_monitor(win)

            keys = Gtk.EventControllerKey()
            keys.connect("key-pressed", self.on_key)
            win.add_controller(keys)

            overlay = Gtk.Overlay()
            backdrop = Gtk.Box(hexpand=True, vexpand=True)
            # Close on a press outside the card. Not on "released": the release
            # of the click that opened the panel lands on this backdrop.
            click = Gtk.GestureClick()
            click.connect("pressed", lambda *_: self.quit() if time.monotonic() - self.opened > 0.3 else None)
            backdrop.add_controller(click)
            overlay.set_child(backdrop)

            self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.SLIDE_LEFT_RIGHT,
                                   transition_duration=180, vhomogeneous=False, interpolate_size=True)
            self.card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, css_classes=["card"],
                                halign=Gtk.Align.START, valign=Gtk.Align.START, width_request=CARD_WIDTH)
            self.card.append(self.stack)
            # Under the cursor, kept inside the monitor; just below the bar.
            cx = self.cursor_x() - mon_x
            left = max(8, min(cx - CARD_WIDTH // 2, mon_w - CARD_WIDTH - 8))
            # The card's CSS margin (18 px sides, 6 px top) leaves room for its shadow.
            self.card.set_margin_start(max(0, left - 18))
            self.card.set_margin_top(44)
            overlay.add_overlay(self.card)
            win.set_child(overlay)

            self.stack.add_named(self.build_main(), "main")
            self.stack.add_named(self.build_wifi(), "wifi")
            self.stack.add_named(self.build_bt(), "bt")
            self.stack.add_named(self.build_audio(), "audio")
            self.win = win
            self.opened = time.monotonic()
            win.present()
            # No initial focus: Space/Enter must never hit the first button.
            GLib.idle_add(lambda: win.set_focus(None) or False)
            self.refresh(include_ext=True)
            if self.start_page in ("wifi", "bt", "audio"):
                self.stack.set_transition_type(Gtk.StackTransitionType.NONE)
                self.open_page(self.start_page)
                self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
            GLib.timeout_add_seconds(2, self.tick)

        def place_on_focused_monitor(self, win) -> tuple[int, int]:
            try:
                mons = json.loads(GLib.spawn_command_line_sync("hyprctl monitors -j")[1].decode())
                focused = next(m for m in mons if m.get("focused"))
            except Exception:
                return 0, 1920
            display = Gdk.Display.get_default()
            monitors = display.get_monitors()
            for i in range(monitors.get_n_items()):
                m = monitors.get_item(i)
                if m.get_connector() == focused["name"]:
                    Layer.set_monitor(win, m)
                    return focused["x"], m.get_geometry().width
            return focused["x"], focused["width"]

        @staticmethod
        def cursor_x() -> int:
            try:
                out = GLib.spawn_command_line_sync("hyprctl cursorpos")[1].decode()
                return int(float(out.split(",")[0]))
            except Exception:
                return 10_000   # far right: the clamp puts the card at the right edge

        def on_key(self, _ctl, keyval, _code, _state) -> bool:
            if Gdk.keyval_name(keyval) == "Escape":
                if self.stack.get_visible_child_name() != "main":
                    self.stack.set_visible_child_name("main")
                else:
                    self.quit()
                return True
            return False

        def tick(self) -> bool:
            if self.win is None:
                return False
            self.refresh()
            page = self.stack.get_visible_child_name()
            if page == "bt":
                self.load_bt_devices()
            return True

        # ---------------------------------------------------------- main page
        def build_main(self) -> Gtk.Widget:
            page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)

            top = Gtk.Box(spacing=10)
            user = os.environ.get("USER", "user")
            top.append(Gtk.Label(label=user[:1].upper(), css_classes=["avatar"], valign=Gtk.Align.CENTER))
            who = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, valign=Gtk.Align.CENTER, hexpand=True)
            who.append(label(user, "who"))
            self.batt_box = Gtk.Box(spacing=4, css_classes=["meta"])
            self.batt_icon = icon("")
            self.batt_label = label("")
            self.batt_box.append(self.batt_icon)
            self.batt_box.append(self.batt_label)
            who.append(self.batt_box)
            top.append(who)
            actions = Gtk.Box(spacing=6, valign=Gtk.Align.CENTER)
            for glyph, tip, action in (
                (I["camera"], "Screenshot (area)", lambda: self.launch(f"sleep 0.4; {HYPR_DIR}/screenshot.sh area")),
                (I["cog"], "Settings", lambda: self.launch("systemsettings")),
                (I["lock"], "Lock", lambda: self.launch("pidof hyprlock || hyprlock")),
                (I["power"], "Power off / log out", lambda: self.launch(f"{WAYBAR_DIR}/power-menu.sh")),
            ):
                b = Gtk.Button(child=icon(glyph), tooltip_text=tip,
                               css_classes=["round"] + (["danger"] if glyph == I["power"] else []))
                b.connect("clicked", lambda _b, a=action: a())
                actions.append(b)
            top.append(actions)
            page.append(top)

            # Sliders share one soft section. Volume: icon mutes, arrow = output list.
            section = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, css_classes=["section"])
            row = Gtk.Box(spacing=2, css_classes=["slider-row"])
            self.vol_btn = Gtk.Button(child=icon(I["vol"][2]), css_classes=["slider-icon", "vol"], tooltip_text="Mute")
            self.vol_btn.connect("clicked", lambda _b: self.sh(
                ["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "toggle"], lambda *_: self.refresh()))
            self.vol = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
            self.vol.add_css_class("vol")
            self.vol.set_hexpand(True)
            self.vol.set_draw_value(False)
            self.vol.connect("value-changed", lambda s: self.slider_changed("vol", s.get_value()))
            arrow = Gtk.Button(child=icon(I["next"]), css_classes=["arrow"], tooltip_text="Output device")
            arrow.connect("clicked", lambda _b: self.open_page("audio"))
            self.vol_pct = label("", "pct", xalign=1)
            row.append(self.vol_btn)
            row.append(self.vol)
            row.append(self.vol_pct)
            row.append(arrow)
            section.append(row)

            row = Gtk.Box(spacing=2, css_classes=["slider-row"])
            row.append(Gtk.Button(child=icon(I["bright"]), css_classes=["slider-icon", "bright"],
                                  tooltip_text="Laptop brightness", can_target=False))
            self.bright = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 1, 100, 1)
            self.bright.add_css_class("bright")
            self.bright.set_hexpand(True)
            self.bright.set_draw_value(False)
            self.bright.connect("value-changed", lambda s: self.slider_changed("bright", s.get_value()))
            self.bright_pct = label("", "pct", xalign=1)
            row.append(self.bright)
            row.append(self.bright_pct)
            row.append(Gtk.Box(width_request=28))  # match arrow button width
            section.append(row)

            # External monitor slider (DDC/CI via brightness.sh); shown when available.
            self.ext_row = Gtk.Box(spacing=2, css_classes=["slider-row"], visible=False)
            self.ext_row.append(Gtk.Button(child=icon(I["bright_ext"]), css_classes=["slider-icon", "bright"],
                                           tooltip_text="External monitor brightness", can_target=False))
            self.ext_bright = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 1, 100, 1)
            self.ext_bright.add_css_class("bright")
            self.ext_bright.set_hexpand(True)
            self.ext_bright.set_draw_value(False)
            self.ext_bright.connect("value-changed", lambda s: self.slider_changed("ext_bright", s.get_value()))
            self.ext_bright_pct = label("", "pct", xalign=1)
            self.ext_row.append(self.ext_bright)
            self.ext_row.append(self.ext_bright_pct)
            self.ext_row.append(Gtk.Box(width_request=28))  # match arrow button width
            section.append(self.ext_row)
            page.append(section)

            grid = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True)
            self.t_wifi = Tile(I["wifi"][3], "Wi-Fi", self.toggle_wifi, lambda: self.open_page("wifi"), kind="wifi")
            self.t_bt = Tile(I["bt"], "Bluetooth", self.toggle_bt, lambda: self.open_page("bt"), kind="bt")
            self.t_power = Tile(I["power_mode"], "Power Mode", self.cycle_power, kind="power")
            self.t_night = Tile(I["night"], "Night Light", lambda: self.sh(
                [str(HYPR_DIR / "nightlight.sh"), "toggle"], lambda *_: self.refresh()), kind="night")
            self.t_dark = Tile(I["dark"], "Dark Style", self.toggle_dark, kind="dark")
            self.t_dnd = Tile(I["dnd"], "Do Not Disturb", self.toggle_dnd, kind="dnd")
            self.t_mic = Tile(I["mic"], "Microphone", lambda: self.sh(
                ["wpctl", "set-mute", "@DEFAULT_AUDIO_SOURCE@", "toggle"], lambda *_: self.refresh()), kind="mic")
            self.t_plane = Tile(I["plane"], "Airplane Mode", self.toggle_airplane, kind="plane")
            tiles = [self.t_wifi, self.t_bt, self.t_power, self.t_night,
                     self.t_dark, self.t_dnd, self.t_mic, self.t_plane]
            for i, t in enumerate(tiles):
                grid.attach(t, i % 2, i // 2, 1, 1)
            page.append(grid)
            return page

        def slider_pct_label(self, name: str) -> Gtk.Label:
            if name == "vol":
                return self.vol_pct
            if name == "ext_bright":
                return self.ext_bright_pct
            return self.bright_pct

        def slider_changed(self, name: str, value: float) -> None:
            if self.updating:
                return
            self.slider_pct_label(name).set_text(f"{int(value)}%")
            self.touched[name] = time.monotonic()
            if name in self.pending:
                GLib.source_remove(self.pending[name])

            def apply() -> bool:
                self.pending.pop(name, None)
                v = int(value)
                if name == "vol":
                    self.sh(["wpctl", "set-volume", "-l", "1.0", "@DEFAULT_AUDIO_SINK@", f"{v / 100:.2f}"])
                    self.vol_btn.get_child().set_text(self.vol_glyph(v, False))
                elif name == "ext_bright":
                    self.sh([str(HYPR_DIR / "brightness.sh"), "--target", "external", "set", str(max(v, 1))])
                else:
                    self.sh(["brightnessctl", "-q", "set", f"{max(v, 1)}%"])
                return False
            delay = 220 if name == "ext_bright" else 60
            self.pending[name] = GLib.timeout_add(delay, apply)

        def set_slider(self, name: str, widget, value: float) -> None:
            if time.monotonic() - self.touched.get(name, 0) < 1.5:
                return   # the user is dragging it
            self.updating = True
            widget.set_value(value)
            self.slider_pct_label(name).set_text(f"{int(value)}%")
            self.updating = False

        @staticmethod
        def vol_glyph(v: int, muted: bool) -> str:
            if muted or v == 0:
                return I["mute"]
            return I["vol"][0 if v < 34 else 1 if v < 67 else 2]

        # ---------------------------------------------------------- state
        def refresh(self, include_ext: bool = False) -> None:
            b = battery()
            if b:
                pct, charging = b
                self.batt_icon.set_text(I["bat_charge"] if charging else I["bat"][min(pct // 10, 9)])
                self.batt_label.set_text(f"{pct}%  ·  {uptime()}")
            else:
                self.batt_icon.set_visible(False)
                self.batt_label.set_text(uptime())

            def vol(ok, out):
                m = re.search(r"Volume:\s*([\d.]+)", out)
                if not m:
                    return
                v = round(float(m.group(1)) * 100)
                muted = "MUTED" in out
                self.set_slider("vol", self.vol, v)
                self.vol_btn.get_child().set_text(self.vol_glyph(v, muted))
            self.sh(["wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@"], vol)

            def bright(ok, out):
                parts = out.strip().split(",")
                if ok and len(parts) >= 4:
                    self.set_slider("bright", self.bright, int(parts[3].rstrip("%")))
            self.sh(["brightnessctl", "-m"], bright)

            if include_ext:
                def ext_bright(ok, out):
                    val = out.strip()
                    if ok and val.isdigit():
                        self.set_slider("ext_bright", self.ext_bright, int(val))
                        self.ext_row.set_visible(True)
                    else:
                        self.ext_row.set_visible(False)
                self.sh([str(HYPR_DIR / "brightness.sh"), "--target", "external", "get"], ext_bright)

            def wifi(ok, out):
                radio = None
                ssid, signal = "", 0
                for line in out.splitlines():
                    if line in ("enabled", "disabled"):
                        radio = line == "enabled"
                    elif line.startswith("yes:"):
                        _, sig, name = line.split(":", 2)
                        ssid, signal = name.replace("\\:", ":"), int(sig or 0)
                self.state["wifi"] = bool(radio)
                if not radio:
                    self.t_wifi.set_state(False, "Off", I["wifi_off"])
                elif ssid:
                    self.t_wifi.set_state(True, ssid, I["wifi"][min(signal // 25, 3)])
                else:
                    self.t_wifi.set_state(True, "Not connected", I["wifi"][0])
                self.wifi_switch_set(bool(radio))
            self.sh(["sh", "-c", "nmcli -t radio wifi; nmcli -t -f ACTIVE,SIGNAL,SSID device wifi list --rescan no"], wifi)

            def bt(ok, out):
                powered = "Powered: yes" in out
                names = re.findall(r"^Device \S+ (.+)$", out, re.M)
                self.state["bt"] = powered
                sub = names[0] if powered and names else ("On" if powered else "Off")
                if powered and len(names) > 1:
                    sub = f"{len(names)} devices"
                self.t_bt.set_state(powered, sub, I["bt_on"] if names else I["bt"] if powered else I["bt_off"])
                self.bt_switch_set(powered)
            self.sh(["sh", "-c", "bluetoothctl show; bluetoothctl devices Connected"], bt)

            self.refresh_power()

            def night(ok, out):
                on = '"class":"on"' in out.replace(" ", "")
                self.t_night.set_state(on, "On" if on else "Off")
            self.sh([str(HYPR_DIR / "nightlight.sh"), "status"], night)

            mode_file = STATE_DIR / "theme-mode"
            theme_file = STATE_DIR / "theme"
            if mode_file.exists():
                dark = mode_file.read_text().strip() == "dark"
            else:
                dark = theme_file.exists() and "dark" in theme_file.read_text().strip()
            self.t_dark.set_state(dark, "On" if dark else "Off")

            def dnd(ok, out):
                on = out.strip() == "true"
                self.state["dnd"] = on
                self.t_dnd.set_state(on, "On" if on else "Off", I["dnd"] if on else I["bell"])
            self.sh(["swaync-client", "-D"], dnd)

            def mic(ok, out):
                muted = "MUTED" in out
                self.t_mic.set_state(not muted, "Muted" if muted else "On", I["mic_off"] if muted else I["mic"])
            self.sh(["wpctl", "get-volume", "@DEFAULT_AUDIO_SOURCE@"], mic)

            def plane(ok, out):
                try:
                    devs = json.loads(out)["rfkilldevices"]
                except (ValueError, KeyError):
                    return
                on = bool(devs) and all(d["soft"] == "blocked" for d in devs)
                self.state["plane"] = on
                self.t_plane.set_state(on, "On" if on else "Off")
            self.sh(["rfkill", "-J"], plane)

        # ---------------------------------------------------------- toggles
        def toggle_wifi(self) -> None:
            self.sh(["nmcli", "radio", "wifi", "off" if self.state.get("wifi") else "on"], lambda *_: self.refresh())

        def toggle_bt(self) -> None:
            on = self.state.get("bt")
            cmds = ["bluetoothctl power off"] if on else ["rfkill unblock bluetooth", "sleep 0.5", "bluetoothctl power on"]
            self.sh(["sh", "-c", "; ".join(cmds)], lambda *_: self.refresh())

        def apply_power_ui(self, cur: str, profiles: list[str] | None = None) -> None:
            if profiles is not None:
                self.state["profiles"] = profiles
            self.state["profile"] = cur
            (self.t_power.add_css_class if cur == "power-saver" else self.t_power.remove_css_class)("saver")
            self.t_power.set_state(bool(cur) and cur != "balanced", PROFILE_NAMES.get(cur, cur or "Unavailable"))

        def refresh_power(self) -> None:
            seq = self.power_seq

            def query() -> None:
                def done(proxy, res):
                    try:
                        props = proxy.call_finish(res).unpack()[0]
                    except GLib.Error:
                        if seq == self.power_seq:
                            self.apply_power_ui("", [])
                        return
                    if seq != self.power_seq:
                        return
                    cur = props.get("ActiveProfile", "")
                    profs = [p["Profile"] for p in props.get("Profiles", []) if "Profile" in p]
                    self.apply_power_ui(cur, profs)
                self.ppd_proxy.call(
                    "GetAll", GLib.Variant("(s)", (PPD_BUS,)),
                    Gio.DBusCallFlags.NONE, 3000, None, done)

            if self.ppd_proxy is not None:
                query()
                return
            if self.ppd_loading:
                return
            self.ppd_loading = True

            def ready(_obj, res):
                self.ppd_loading = False
                try:
                    self.ppd_proxy = Gio.DBusProxy.new_for_bus_finish(res)
                except GLib.Error:
                    if seq == self.power_seq:
                        self.apply_power_ui("", [])
                    return
                self.refresh_power()
            Gio.DBusProxy.new_for_bus(
                Gio.BusType.SYSTEM, Gio.DBusProxyFlags.NONE, None,
                PPD_BUS, PPD_PATH, DBUS_PROPS, None, ready)

        def cycle_power(self) -> None:
            order = [p for p in ("power-saver", "balanced", "performance") if p in self.state.get("profiles", [])]
            if not order or self.ppd_proxy is None:
                return
            cur = self.state.get("profile")
            nxt = order[(order.index(cur) + 1) % len(order)] if cur in order else "balanced"
            self.power_seq += 1
            seq = self.power_seq
            self.apply_power_ui(nxt)

            def done(proxy, res):
                try:
                    proxy.call_finish(res)
                except GLib.Error as e:
                    print(f"quicksettings: failed to set power profile {nxt!r}: {e}", file=sys.stderr)
                if seq == self.power_seq:
                    self.refresh_power()
            self.ppd_proxy.call(
                "Set", GLib.Variant("(ssv)", (PPD_BUS, "ActiveProfile", GLib.Variant("s", nxt))),
                Gio.DBusCallFlags.ALLOW_INTERACTIVE_AUTHORIZATION, 3000, None, done)

        def toggle_dark(self) -> None:
            self.t_dark.sub.set_text("Switching…")

            def done(ok, out):
                self.load_css()   # recolour the panel itself
                self.refresh()
            self.sh([str(HYPR_DIR / "theme.py"), "toggle"], done)

        def toggle_dnd(self) -> None:
            self.sh(["swaync-client", "-df" if self.state.get("dnd") else "-dn"], lambda *_: self.refresh())

        def toggle_airplane(self) -> None:
            self.sh(["rfkill", "unblock" if self.state.get("plane") else "block", "all"], lambda *_: self.refresh())

        # ---------------------------------------------------------- sub pages
        def page_header(self, title: str, switch_cb=None):
            head = Gtk.Box(spacing=8)
            back = Gtk.Button(child=icon(I["back"]), css_classes=["round"])
            back.connect("clicked", lambda _b: self.stack.set_visible_child_name("main"))
            head.append(back)
            head.append(label(title, "page-title", hexpand=True, valign=Gtk.Align.CENTER))
            sw = None
            if switch_cb:
                sw = Gtk.Switch(valign=Gtk.Align.CENTER)
                sw.connect("state-set", lambda _s, st: (None if self.updating else switch_cb(st), False)[1])
                head.append(sw)
            return head, sw

        def open_page(self, name: str) -> None:
            self.stack.set_visible_child_name(name)
            {"wifi": self.load_wifi, "bt": self.load_bt_devices, "audio": self.load_sinks}[name]()

        def list_box(self) -> tuple[Gtk.Widget, Gtk.Box]:
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            sc = Gtk.ScrolledWindow(child=box, hscrollbar_policy=Gtk.PolicyType.NEVER,
                                    propagate_natural_height=True, max_content_height=330)
            return sc, box

        @staticmethod
        def clear(box: Gtk.Box) -> None:
            while (c := box.get_first_child()) is not None:
                box.remove(c)

        def row(self, glyph: str, text: str, detail: str = "", active: bool = False, cb=None) -> Gtk.Button:
            inner = Gtk.Box(spacing=10)
            badge = icon(glyph, "rowbadge")
            badge.set_valign(Gtk.Align.CENTER)
            inner.append(badge)
            inner.append(label(text, hexpand=True, ellipsize=Pango.EllipsizeMode.END, valign=Gtk.Align.CENTER))
            if detail:
                inner.append(label(detail, "small", "muted"))
            if active:
                inner.append(icon(I["check"]))
            b = Gtk.Button(child=inner, css_classes=["row"] + (["active"] if active else []))
            if cb:
                b.connect("clicked", lambda _b: cb())
            return b

        def link(self, text: str, cb) -> Gtk.Button:
            b = Gtk.Button(label=text, css_classes=["act"], halign=Gtk.Align.FILL)
            b.get_child().set_xalign(0)
            b.connect("clicked", lambda _b: cb())
            return b

        # Wi-Fi ------------------------------------------------------------
        def build_wifi(self) -> Gtk.Widget:
            page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            head, self.wifi_sw = self.page_header("Wi-Fi", lambda on: self.sh(
                ["nmcli", "radio", "wifi", "on" if on else "off"], lambda *_: (self.refresh(), self.load_wifi())))
            page.append(head)
            self.wifi_status = label("", "status")
            page.append(self.wifi_status)
            sc, self.wifi_list = self.list_box()
            page.append(sc)
            page.append(Gtk.Box(css_classes=["sep"]))
            page.append(self.link("Rescan", lambda: self.load_wifi(rescan=True)))
            page.append(self.link("All Networks / Wi-Fi Settings", lambda: self.launch("nm-connection-editor")))
            return page

        def wifi_switch_set(self, on: bool) -> None:
            if self.wifi_sw.get_active() != on:
                self.updating = True
                self.wifi_sw.set_state(on)
                self.wifi_sw.set_active(on)
                self.updating = False

        def load_wifi(self, rescan: bool = False) -> None:
            self.wifi_status.set_text("Scanning…" if rescan else "")
            fmt = "nmcli -t -f IN-USE,SIGNAL,SECURITY,SSID device wifi list --rescan " + ("yes" if rescan else "auto")
            saved_cmd = "nmcli -t -f NAME,TYPE connection show"

            def done(ok, out):
                radio, _, out = out.partition("\n")
                self.state["wifi"] = radio.strip() == "enabled"
                nets, saved, seen = [], set(), set()
                section = "nets"
                for line in out.splitlines():
                    if line == "--saved--":
                        section = "saved"
                        continue
                    if section == "saved":
                        name, _, typ = line.rpartition(":")
                        if typ == "802-11-wireless":
                            saved.add(name.replace("\\:", ":"))
                        continue
                    parts = line.split(":", 3)
                    if len(parts) != 4:
                        continue
                    inuse, sig, sec, ssid = parts
                    ssid = ssid.replace("\\:", ":")
                    if not ssid or ssid in seen:
                        continue
                    seen.add(ssid)
                    nets.append((inuse == "*", int(sig or 0), sec not in ("", "--"), ssid))
                self.clear(self.wifi_list)
                if not self.state.get("wifi"):
                    self.wifi_status.set_text("Wi-Fi is off")
                    return
                self.wifi_status.set_text("" if nets else "No networks found")
                for active, sig, secure, ssid in sorted(nets, key=lambda n: (not n[0], -n[1])):
                    detail = I["lock"] if secure else ""
                    self.wifi_list.append(self.row(
                        I["wifi"][min(sig // 25, 3)], ssid, detail, active,
                        lambda s=ssid, sec=secure, known=ssid in saved, act=active: self.connect_wifi(s, sec, known, act)))
            self.sh(["sh", "-c", f"nmcli -t radio wifi; {fmt}; echo --saved--; {saved_cmd}"], done)

        def connect_wifi(self, ssid: str, secure: bool, known: bool, active: bool) -> None:
            if active:
                return
            if secure and not known:
                # nm-applet's password dialog must not end up under the panel.
                self.launch(f"nmcli device wifi connect {shlex.quote(ssid)}")
                return
            self.wifi_status.set_text(f"Connecting to {ssid}…")

            def done(ok, out):
                self.wifi_status.set_text(f"Connected to {ssid}" if ok else
                                          f"Could not connect: {out.strip().splitlines()[-1] if out.strip() else 'error'}")
                self.refresh()
                self.load_wifi()
            self.sh(["nmcli", "device", "wifi", "connect", ssid], done)

        # Bluetooth --------------------------------------------------------
        def build_bt(self) -> Gtk.Widget:
            page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            head, self.bt_sw = self.page_header("Bluetooth", lambda on: (
                self.state.__setitem__("bt", not on), self.toggle_bt()))
            page.append(head)
            self.bt_status = label("", "status")
            page.append(self.bt_status)
            sc, self.bt_list = self.list_box()
            page.append(sc)
            page.append(Gtk.Box(css_classes=["sep"]))
            page.append(self.link("Bluetooth Settings", lambda: self.launch("blueman-manager")))
            self.bt_busy: set[str] = set()
            return page

        def bt_switch_set(self, on: bool) -> None:
            if self.bt_sw.get_active() != on:
                self.updating = True
                self.bt_sw.set_state(on)
                self.bt_sw.set_active(on)
                self.updating = False

        def load_bt_devices(self) -> None:
            script = ('bluetoothctl show | grep -q "Powered: yes" && echo on || echo off; '
                      'for d in $(bluetoothctl devices Paired | cut -d" " -f2); do '
                      'echo "@@ $d"; bluetoothctl info "$d"; done')

            def done(ok, out):
                power, _, out = out.partition("\n")
                self.state["bt"] = power.strip() == "on"
                devices = []
                for block in out.split("@@ ")[1:]:
                    mac = block.split("\n", 1)[0].strip()
                    name = re.search(r"^\s*Alias:\s*(.+)$", block, re.M)
                    kind = re.search(r"^\s*Icon:\s*(.+)$", block, re.M)
                    batt = re.search(r"Battery Percentage:.*\((\d+)\)", block)
                    conn = re.search(r"^\s*Connected:\s*yes", block, re.M) is not None
                    devices.append((conn, name.group(1) if name else mac, kind.group(1) if kind else "", batt, mac))
                self.clear(self.bt_list)
                if not self.state.get("bt"):
                    self.bt_status.set_text("Bluetooth is off")
                    return
                self.bt_status.set_text("" if devices else "No paired devices. Pair one in Bluetooth Settings.")
                for conn, name, kind, batt, mac in sorted(devices, key=lambda d: (not d[0], d[1].lower())):
                    glyph = I["headphones"] if "audio" in kind or "headset" in kind else I["bt"]
                    if mac in self.bt_busy:
                        detail = "Connecting…" if not conn else "Disconnecting…"
                    else:
                        detail = (f"{batt.group(1)}%  " if batt else "") + ("Connected" if conn else "")
                    self.bt_list.append(self.row(glyph, name, detail.strip(), conn,
                                                 lambda m=mac, c=conn: self.bt_connect(m, c)))
            self.sh(["sh", "-c", script], done)

        def bt_connect(self, mac: str, connected: bool) -> None:
            if mac in self.bt_busy:
                return
            self.bt_busy.add(mac)
            self.load_bt_devices()

            def done(ok, out):
                self.bt_busy.discard(mac)
                if not ok:
                    self.bt_status.set_text("Failed: " + (out.strip().splitlines() or ["error"])[-1])
                self.refresh()
                self.load_bt_devices()
            self.sh(["bluetoothctl", "disconnect" if connected else "connect", mac], done)

        # Sound output -----------------------------------------------------
        def build_audio(self) -> Gtk.Widget:
            page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            head, _ = self.page_header("Sound Output")
            page.append(head)
            sc, self.sink_list = self.list_box()
            page.append(sc)
            page.append(Gtk.Box(css_classes=["sep"]))
            page.append(self.link("Sound Settings", lambda: self.launch("pavucontrol")))
            return page

        def load_sinks(self) -> None:
            def done(ok, out):
                default, _, data = out.partition("\n")
                try:
                    sinks = json.loads(data)
                except ValueError:
                    return
                self.clear(self.sink_list)
                for s in sinks:
                    name, desc = s.get("name", ""), s.get("description", s.get("name", ""))
                    glyph = I["headphones"] if "bluez" in name or "headphone" in desc.lower() else I["speaker"]
                    self.sink_list.append(self.row(glyph, desc, "", name == default.strip(),
                                                   lambda n=name: self.sh(["pactl", "set-default-sink", n],
                                                                          lambda *_: (self.load_sinks(), self.refresh()))))
            self.sh(["sh", "-c", "pactl get-default-sink; pactl --format=json list sinks"], done)

    Panel().run([])
    return 0


if __name__ == "__main__":
    sys.exit(main())
