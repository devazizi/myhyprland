#!/usr/bin/env python3
"""Jalali (Persian solar Hijri) date for waybar, plus a popup month calendar.

  calendar.py watch   waybar module: Jalali date + time, updated each minute
  calendar.py bar     the same JSON once (for testing)
  calendar.py toggle  switch the bar text between short and long date format
  calendar.py popup   open the calendar popup, or close it if it is open
  calendar.py test    self-check of the Jalali conversion

The popup is a GTK4 layer-shell surface (namespace "alihypr-calendar") under
the bar: a right-to-left Jalali month grid with the Gregorian day under each
day, Fridays and fixed official holidays in red, today highlighted.
Colours come from ~/.config/waybar/colors-<theme>.css, where <theme> is the
one saved by theme.py, so it follows the light/dark switch.

Conversion: the jalaali-js algorithm (33-year break table), valid for Jalali
years -61..3177. Lunar (Hijri) holidays are not included: they need the
announced moon sighting, so only the fixed solar holidays are marked.
"""
from __future__ import annotations

import json
import os
import re
import signal
import subprocess
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path

HOME = Path.home()
STATE_DIR = Path(os.environ.get("XDG_STATE_HOME", HOME / ".local" / "state")) / "alihypr"
FORMAT_STATE = STATE_DIR / "calendar-format"
WAYBAR_DIR = HOME / ".config" / "waybar"
LAYER_SHELL_LIB = "/usr/lib/libgtk4-layer-shell.so"
APP_ID = "ir.alihypr.Calendar"

# --------------------------------------------------------------------------
# Jalali conversion (jalaali-js, MIT). div/mod truncate towards zero like JS.
# --------------------------------------------------------------------------
BREAKS = [-61, 9, 38, 199, 426, 686, 756, 818, 1111, 1181, 1210, 1635, 2060,
          2097, 2192, 2262, 2324, 2394, 2456, 3178]


def _div(a: int, b: int) -> int:
    return int(a / b)


def _mod(a: int, b: int) -> int:
    return a - _div(a, b) * b


def _jal_cal(jy: int) -> tuple[int, int, int]:
    """Return (leap, gy, march): years since last leap (0 = jy is leap),
    the Gregorian year of Farvardin 1, and its day in March."""
    if not BREAKS[0] <= jy < BREAKS[-1]:
        raise ValueError(f"Jalali year out of range: {jy}")
    gy = jy + 621
    leap_j = -14
    jp = BREAKS[0]
    jump = 0
    for jm in BREAKS[1:]:
        jump = jm - jp
        if jy < jm:
            break
        leap_j += _div(jump, 33) * 8 + _div(_mod(jump, 33), 4)
        jp = jm
    n = jy - jp
    leap_j += _div(n, 33) * 8 + _div(_mod(n, 33) + 3, 4)
    if _mod(jump, 33) == 4 and jump - n == 4:
        leap_j += 1
    leap_g = _div(gy, 4) - _div((_div(gy, 100) + 1) * 3, 4) - 150
    march = 20 + leap_j - leap_g
    if jump - n < 6:
        n = n - jump + _div(jump + 4, 33) * 33
    leap = _mod(_mod(n + 1, 33) - 1, 4)
    if leap == -1:
        leap = 4
    return leap, gy, march


def is_leap(jy: int) -> bool:
    return _jal_cal(jy)[0] == 0


def month_length(jy: int, jm: int) -> int:
    if jm <= 6:
        return 31
    if jm <= 11:
        return 30
    return 30 if is_leap(jy) else 29


def to_gregorian(jy: int, jm: int, jd: int) -> date:
    _, gy, march = _jal_cal(jy)
    first = date(gy, 3, march).toordinal()
    return date.fromordinal(first + (jm - 1) * 31 - _div(jm, 7) * (jm - 7) + jd - 1)


def to_jalali(g: date) -> tuple[int, int, int]:
    jy = g.year - 621
    leap, gy, march = _jal_cal(jy)
    k = g.toordinal() - date(gy, 3, march).toordinal()
    if k >= 0:
        if k <= 185:
            return jy, 1 + _div(k, 31), _mod(k, 31) + 1
        k -= 186
    else:
        jy -= 1
        k += 179
        if leap == 1:
            k += 1
    return jy, 7 + _div(k, 30), _mod(k, 30) + 1


# --------------------------------------------------------------------------
# Names and formatting
# --------------------------------------------------------------------------
MONTHS_FA = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
             "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
# Index by date.weekday(): Monday = 0 ... Sunday = 6.
WEEKDAYS_FA = ["دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه", "یکشنبه"]
# Grid header, Saturday first (the grid itself is laid out right to left).
WEEK_HEADER_FA = ["ش", "ی", "د", "س", "چ", "پ", "ج"]
HOLIDAYS = {  # fixed official solar holidays: (month, day) -> name
    (1, 1): "نوروز", (1, 2): "نوروز", (1, 3): "نوروز", (1, 4): "نوروز",
    (1, 12): "روز جمهوری اسلامی", (1, 13): "روز طبیعت",
    (3, 14): "رحلت امام خمینی", (3, 15): "قیام ۱۵ خرداد",
    (11, 22): "پیروزی انقلاب اسلامی", (12, 29): "ملی شدن صنعت نفت",
}
FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa(n: int | str) -> str:
    return str(n).translate(FA_DIGITS)


def jalali_long(g: date) -> str:
    jy, jm, jd = to_jalali(g)
    return f"{WEEKDAYS_FA[g.weekday()]} {fa(jd)} {MONTHS_FA[jm - 1]} {fa(jy)}"


def jalali_short(g: date) -> str:
    jy, jm, jd = to_jalali(g)
    return f"{fa(jd)} {MONTHS_FA[jm - 1]} {fa(jy)}"


def holiday(g: date) -> str | None:
    _, jm, jd = to_jalali(g)
    return HOLIDAYS.get((jm, jd))


# --------------------------------------------------------------------------
# Waybar module
# --------------------------------------------------------------------------
CAL_ICON = "\U000F00F0"  # nf-md-calendar_clock


class _Wake(Exception):
    """Raised by the SIGUSR1 handler to cut the watch loop's sleep short."""


def payload(now: datetime) -> str:
    today = now.date()
    long_fmt = FORMAT_STATE.exists() and FORMAT_STATE.read_text().strip() == "long"
    day = jalali_long(today) if long_fmt else jalali_short(today)
    # The label is right to left (first strong character is Persian): logical
    # order date, time, icon is drawn as  icon  time · date  with the date on
    # the right, which is how it reads in Persian.
    text = f"{day}  ·  {fa(now.strftime('%H:%M:%S'))}  {CAL_ICON}"
    tip = [jalali_long(today), now.strftime("%A, %-d %B %Y  %H:%M:%S")]
    if h := holiday(today):
        tip.append(f"تعطیل: {h}")
    tip.append("\nClick: calendar   Right click: short/long date")
    classes = ["holiday"] if holiday(today) or today.weekday() == 4 else []
    return json.dumps({"text": text, "tooltip": "\n".join(tip), "class": classes}, ensure_ascii=False)


def bar() -> None:
    print(payload(datetime.now()), flush=True)


def watch() -> None:
    """Continuous waybar module: print every second and on SIGUSR1.

    Sleeps only to the next second boundary, so the clock ticks on time and
    is right straight after suspend.
    """
    def wake(_sig, _frame):
        raise _Wake

    signal.signal(signal.SIGUSR1, wake)
    last = None
    while True:
        try:
            now = datetime.now()
            key = now.strftime("%Y%m%d%H%M%S")
            if key != last:
                print(payload(now), flush=True)
                last = key
            time.sleep(1.005 - datetime.now().microsecond / 1e6)
        except _Wake:
            last = None  # format changed: print again right away


def toggle_format() -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    cur = FORMAT_STATE.read_text().strip() if FORMAT_STATE.exists() else "short"
    FORMAT_STATE.write_text(("short" if cur == "long" else "long") + "\n")
    subprocess.run(["pkill", "-USR1", "-f", "waybar/calendar.py watch"], check=False)


# --------------------------------------------------------------------------
# Self-check
# --------------------------------------------------------------------------
def selftest() -> None:
    known = {  # Gregorian -> Jalali, from published calendars
        date(1979, 2, 11): (1357, 11, 22),
        date(2024, 3, 20): (1403, 1, 1),
        date(2025, 3, 20): (1403, 12, 30),  # 1403 is a leap year
        date(2025, 3, 21): (1404, 1, 1),
        date(2026, 3, 21): (1405, 1, 1),
        date(2026, 12, 5): (1405, 9, 14),
    }
    for g, j in known.items():
        assert to_jalali(g) == j, (g, to_jalali(g), j)
        assert to_gregorian(*j) == g, (j, to_gregorian(*j), g)
    # Round trip and year lengths over 1300..1500.
    d = to_gregorian(1300, 1, 1)
    for jy in range(1300, 1501):
        days = sum(month_length(jy, m) for m in range(1, 13))
        assert days == (366 if is_leap(jy) else 365), jy
        for jm in range(1, 13):
            for jd in range(1, month_length(jy, jm) + 1):
                assert to_jalali(d) == (jy, jm, jd), (d, jy, jm, jd)
                d += timedelta(days=1)
    print("ok: known dates, round trip and leap years for 1300-1500")


# --------------------------------------------------------------------------
# Popup (GTK4 + layer shell)
# --------------------------------------------------------------------------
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


def popup_css(c: dict[str, str]) -> str:
    """Same design language as quicksettings.py: gradient accent, soft shadow."""
    accent, accent2 = c["mauve"], c.get("popup_accent2", c["green"])
    return f"""
    window.cal {{ background: transparent; }}
    @keyframes cal-pop {{
      from {{ opacity: 0; transform: translateY(-10px) scale(0.97); }}
      to   {{ opacity: 1; transform: none; }}
    }}
    .card {{
      background-color: {c['base']};  /* opaque: readable over busy windows */
      background-image: linear-gradient(160deg, alpha({accent}, 0.10), transparent 40%);
      color: {c['text']};
      border-radius: 26px; padding: 18px 16px 14px 16px;
      box-shadow: 0 18px 44px alpha(black, 0.35), 0 0 0 1px alpha({accent}, 0.22);
      margin: 6px 18px 30px 18px;   /* room for the shadow */
      font-family: "Vazirmatn", "JetBrainsMono Nerd Font", sans-serif;
      animation: cal-pop 220ms cubic-bezier(0.05, 0.7, 0.1, 1);
    }}
    button {{ background: none; border: none; box-shadow: none; outline: none; padding: 0;
              min-height: 0; min-width: 0; color: {c['text']}; transition: all 160ms ease; }}
    .title {{ font-size: 21px; font-weight: 800; color: {c['text']}; }}
    .subtitle {{ font-size: 11px; color: {c['overlay0']}; font-family: "JetBrainsMono Nerd Font"; }}
    button.nav {{ min-width: 34px; min-height: 34px; border-radius: 999px; background: {c['surface0']};
                  font-family: "JetBrainsMono Nerd Font"; font-size: 15px; }}
    button.nav:hover {{ background: {c['surface1']}; }}
    button.today-btn {{ padding: 4px 14px; border-radius: 999px; color: {c['base']}; font-weight: 800;
                        background-image: linear-gradient(135deg, {accent}, mix({accent}, {accent2}, 0.55));
                        box-shadow: 0 3px 10px alpha({accent}, 0.30); }}
    button.today-btn:hover {{ box-shadow: 0 4px 14px alpha({accent}, 0.45); }}
    .weekbar {{ background: alpha({c['surface0']}, 0.75); border-radius: 14px; padding: 6px 0; margin: 10px 0 4px 0; }}
    .wd {{ font-size: 12px; font-weight: 800; color: {c['overlay0']}; }}
    .wd.fri {{ color: {c['red']}; }}
    button.day {{ min-width: 46px; min-height: 48px; border-radius: 16px; }}
    button.day:hover {{ background: {c['surface0']}; }}
    button.day .num {{ font-size: 16px; font-weight: 700; }}
    button.day .greg {{ font-size: 9px; color: {c['overlay0']}; font-family: "JetBrainsMono Nerd Font"; }}
    button.day.off .num {{ color: {c['red']}; }}
    button.day.other .num, button.day.other .greg {{ color: alpha({c['overlay0']}, 0.55); }}
    button.day.other.off .num {{ color: alpha({c['red']}, 0.45); }}
    button.day.selected {{ box-shadow: inset 0 0 0 2px alpha({accent}, 0.75); }}
    button.day.today {{ background-image: linear-gradient(135deg, {accent}, mix({accent}, {accent2}, 0.55));
                        box-shadow: 0 4px 14px alpha({accent}, 0.40); }}
    button.day.today .num, button.day.today .greg {{ color: {c['base']}; }}
    .foot {{ background: alpha({c['surface0']}, 0.75); border-radius: 18px; padding: 10px 14px; margin-top: 8px; }}
    .foot-fa {{ font-size: 14px; font-weight: 800; }}
    .foot-en {{ font-size: 11px; color: {c['subtext']}; font-family: "JetBrainsMono Nerd Font"; }}
    .rel {{ font-size: 11px; font-weight: 800; color: {accent}; background: alpha({accent}, 0.14);
            border-radius: 999px; padding: 2px 10px; }}
    .foot-holiday {{ font-size: 11px; font-weight: 800; color: {c['base']}; background: {c['red']};
                     border-radius: 999px; padding: 2px 10px; }}
    """


def relative_day(g: date) -> str:
    n = (g - date.today()).days
    if n == 0:
        return "امروز"
    if n == 1:
        return "فردا"
    if n == -1:
        return "دیروز"
    return f"{fa(abs(n))} روز {'دیگر' if n > 0 else 'پیش'}"


def popup() -> None:
    # gtk4-layer-shell must be loaded before libwayland-client.
    if LAYER_SHELL_LIB not in os.environ.get("LD_PRELOAD", ""):
        env = dict(os.environ, LD_PRELOAD=f"{LAYER_SHELL_LIB} {os.environ.get('LD_PRELOAD', '')}".strip())
        os.execve(sys.executable, [sys.executable, os.path.abspath(__file__), "popup"], env)

    import gi
    gi.require_version("Gtk", "4.0")
    gi.require_version("Gdk", "4.0")
    gi.require_version("Gtk4LayerShell", "1.0")
    from gi.repository import Gdk, Gio, GLib, Gtk
    from gi.repository import Gtk4LayerShell as Layer

    card_width = 420

    def focused_monitor(win) -> tuple[int, int]:
        """Put win on Hyprland's focused monitor; return its x offset and width.
        (Same approach as quicksettings.py.)"""
        try:
            mons = json.loads(GLib.spawn_command_line_sync("hyprctl monitors -j")[1].decode())
            focused = next(m for m in mons if m.get("focused"))
        except Exception:
            return 0, 1920
        monitors = Gdk.Display.get_default().get_monitors()
        for i in range(monitors.get_n_items()):
            m = monitors.get_item(i)
            if m.get_connector() == focused["name"]:
                Layer.set_monitor(win, m)
                return focused["x"], m.get_geometry().width
        return focused["x"], focused["width"]

    def cursor_x() -> int:
        try:
            return int(float(GLib.spawn_command_line_sync("hyprctl cursorpos")[1].decode().split(",")[0]))
        except Exception:
            return 10_000

    class CalendarPopup(Gtk.Application):
        def __init__(self) -> None:
            super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.DEFAULT_FLAGS)
            self.win: Gtk.Window | None = None
            today = to_jalali(date.today())
            self.year, self.month = today[0], today[1]
            self.selected = date.today()

        # A second "calendar.py popup" activates this instance: close (toggle).
        def do_activate(self) -> None:
            if self.win is not None:
                self.quit()
                return
            provider = Gtk.CssProvider()
            provider.load_from_string(popup_css(theme_colors()))
            Gtk.StyleContext.add_provider_for_display(
                Gdk.Display.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

            # Full-screen transparent layer: a press outside the card closes it.
            win = Gtk.Window(application=self, css_classes=["cal"])
            Layer.init_for_window(win)
            Layer.set_namespace(win, "alihypr-calendar")
            Layer.set_layer(win, Layer.Layer.OVERLAY)
            for edge in (Layer.Edge.TOP, Layer.Edge.BOTTOM, Layer.Edge.LEFT, Layer.Edge.RIGHT):
                Layer.set_anchor(win, edge, True)
            Layer.set_exclusive_zone(win, -1)
            # ON_DEMAND: keys only after the calendar is clicked, never stolen.
            Layer.set_keyboard_mode(win, Layer.KeyboardMode.ON_DEMAND)
            mon_x, mon_w = focused_monitor(win)

            keys = Gtk.EventControllerKey()
            keys.connect("key-pressed", self.on_key)
            win.add_controller(keys)

            overlay = Gtk.Overlay()
            backdrop = Gtk.Box(hexpand=True, vexpand=True)
            click = Gtk.GestureClick()
            # "pressed", not "released": the release of the opening click lands here.
            click.connect("pressed", lambda *_: self.quit() if time.monotonic() - self.opened > 0.3 else None)
            backdrop.add_controller(click)
            overlay.set_child(backdrop)

            self.card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, css_classes=["card"],
                                halign=Gtk.Align.START, valign=Gtk.Align.START, width_request=card_width)
            scroll = Gtk.EventControllerScroll(flags=Gtk.EventControllerScrollFlags.VERTICAL)
            scroll.connect("scroll", lambda _c, _dx, dy: self.shift(1 if dy > 0 else -1) or True)
            self.card.add_controller(scroll)
            cx = cursor_x() - mon_x
            left = max(8, min(cx - card_width // 2, mon_w - card_width - 8))
            self.card.set_margin_start(max(0, left - 18))   # CSS margin = shadow room
            self.card.set_margin_top(44)
            overlay.add_overlay(self.card)
            win.set_child(overlay)
            self.win = win
            self.render()
            self.opened = time.monotonic()
            win.present()
            GLib.idle_add(lambda: win.set_focus(None) or False)

        def on_key(self, _ctl, keyval, _code, _state) -> bool:
            name = Gdk.keyval_name(keyval)
            if name == "Escape":
                self.quit()
            elif name in ("Left", "Page_Down"):   # right to left: left = forward
                self.shift(1)
            elif name in ("Right", "Page_Up"):
                self.shift(-1)
            elif name in ("Home", "t"):
                self.go_today()
            else:
                return False
            return True

        def shift(self, months: int) -> None:
            m = self.year * 12 + (self.month - 1) + months
            self.year, self.month = divmod(m, 12)
            self.month += 1
            self.render()

        def go_today(self) -> None:
            self.year, self.month, _ = to_jalali(date.today())
            self.selected = date.today()
            self.render()

        def select(self, g: date, jump: bool = False) -> None:
            self.selected = g
            if jump:
                self.year, self.month, _ = to_jalali(g)
            self.render()

        def render(self) -> None:
            for child in list(self.card):
                self.card.remove(child)
            today = date.today()
            first = to_gregorian(self.year, self.month, 1)
            days = month_length(self.year, self.month)
            last = first + timedelta(days=days - 1)

            # Header: [today]  title/subtitle  [prev][next], laid out RTL.
            head = Gtk.Box(spacing=8)
            head.set_direction(Gtk.TextDirection.RTL)
            titles = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, hexpand=True)
            titles.append(Gtk.Label(label=f"{MONTHS_FA[self.month - 1]} {fa(self.year)}",
                                    css_classes=["title"], xalign=1))
            span = (first.strftime("%B %Y") if first.month == last.month else
                    f"{first.strftime('%B')} - {last.strftime('%B %Y')}")
            titles.append(Gtk.Label(label=span, css_classes=["subtitle"], xalign=1))
            head.append(titles)
            for label, step in (("\U000F0142", -1), ("\U000F0141", 1)):  # chevron right / left
                b = Gtk.Button(label=label, css_classes=["nav"], valign=Gtk.Align.CENTER)
                b.connect("clicked", lambda _b, s=step: self.shift(s))
                head.append(b)
            tb = Gtk.Button(label="امروز", css_classes=["today-btn"], valign=Gtk.Align.CENTER)
            tb.connect("clicked", lambda _b: self.go_today())
            head.append(tb)
            self.card.append(head)

            # Weekday bar and grid: Saturday is column 0; RTL puts it on the right.
            weekbar = Gtk.Grid(column_homogeneous=True, css_classes=["weekbar"])
            weekbar.set_direction(Gtk.TextDirection.RTL)
            for col, wd in enumerate(WEEK_HEADER_FA):
                weekbar.attach(Gtk.Label(label=wd, css_classes=["wd"] + (["fri"] if col == 6 else [])),
                               col, 0, 1, 1)
            self.card.append(weekbar)
            grid = Gtk.Grid(column_spacing=4, row_spacing=4, column_homogeneous=True)
            grid.set_direction(Gtk.TextDirection.RTL)
            offset = (first.weekday() + 2) % 7  # Saturday = 0
            weeks = (offset + days + 6) // 7
            # Fill the whole grid; days of the previous/next month are faded and
            # clicking one moves to that month.
            for i in range(-offset, weeks * 7 - offset):
                g = first + timedelta(days=i)
                col, row = (offset + i) % 7, (offset + i) // 7
                other = not 0 <= i < days
                classes = ["day"] + (["other"] if other else [])
                if g.weekday() == 4 or holiday(g):
                    classes.append("off")
                if g == self.selected:
                    classes.append("selected")
                if g == today:
                    classes.append("today")
                cell = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, valign=Gtk.Align.CENTER)
                cell.append(Gtk.Label(label=fa(to_jalali(g)[2]), css_classes=["num"]))
                cell.append(Gtk.Label(label=str(g.day), css_classes=["greg"]))
                btn = Gtk.Button(child=cell, css_classes=classes)
                tip = f"{jalali_long(g)}\n{g.strftime('%A, %-d %B %Y')}"
                if h := holiday(g):
                    tip += f"\n{h}"
                btn.set_tooltip_text(tip)
                btn.connect("clicked", lambda _b, d=g, o=other: self.select(d, jump=o))
                grid.attach(btn, col, row, 1, 1)
            self.card.append(grid)

            # Footer card: selected day in both calendars, relative day, holiday.
            s = self.selected
            foot = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, css_classes=["foot"])
            top = Gtk.Box(spacing=8)
            top.set_direction(Gtk.TextDirection.RTL)
            top.append(Gtk.Label(label=jalali_long(s), css_classes=["foot-fa"], xalign=1, hexpand=True))
            top.append(Gtk.Label(label=relative_day(s), css_classes=["rel"], valign=Gtk.Align.CENTER))
            foot.append(top)
            bottom = Gtk.Box(spacing=8)
            bottom.set_direction(Gtk.TextDirection.RTL)
            bottom.append(Gtk.Label(label=s.strftime("%A, %-d %B %Y"), css_classes=["foot-en"], xalign=1, hexpand=True))
            if h := holiday(s):
                bottom.append(Gtk.Label(label=f"تعطیل رسمی: {h}", css_classes=["foot-holiday"], valign=Gtk.Align.CENTER))
            foot.append(bottom)
            self.card.append(foot)

    CalendarPopup().run([])


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "bar"
    actions = {"bar": bar, "watch": watch, "toggle": toggle_format, "popup": popup, "test": selftest}
    if cmd not in actions:
        print(__doc__, file=sys.stderr)
        return 2
    actions[cmd]()
    return 0


if __name__ == "__main__":
    sys.exit(main())
