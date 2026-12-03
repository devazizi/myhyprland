"""Generate a light DevOps / hacker wallpaper in the Gruvbox Light palette.

Generic content only: no real hostnames, users, paths or org names.
Writes a landscape (3840x2160) and a portrait (2160x3840) version.
Deterministic (fixed seed).
Usage: python gen_devops_wallpaper.py OUT_DIR
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_DIR = Path("/usr/share/fonts/TTF")
F_REG = str(FONT_DIR / "JetBrainsMonoNerdFont-Regular.ttf")
F_BOLD = str(FONT_DIR / "JetBrainsMonoNerdFont-Bold.ttf")
F_LIGHT = str(FONT_DIR / "JetBrainsMonoNerdFont-Light.ttf")

# Gruvbox Light
BG0 = (251, 241, 199)
BG0_S = (242, 229, 188)
BG1 = (235, 219, 178)
BG2 = (213, 196, 161)
BG3 = (189, 174, 147)
FG = (60, 56, 54)
FG3 = (102, 92, 84)
GRAY = (146, 131, 116)
RED = (157, 0, 6)
RED_L = (204, 36, 29)
GREEN = (121, 116, 14)
GREEN_L = (152, 151, 26)
YELLOW = (181, 118, 20)
YELLOW_L = (215, 153, 33)
BLUE = (7, 102, 120)
AQUA = (66, 123, 88)
ORANGE = (175, 58, 3)
PURPLE = (143, 63, 113)

RAIN = "01{}[]<>/|=+-*#$;:"


def font(path, size):
    return ImageFont.truetype(path, max(8, int(size)))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def background(w, h):
    """Diagonal gradient bg0 -> bg0_s, built small and upscaled (smooth, fast)."""
    sw, sh = w // 8, h // 8
    img = Image.new("RGB", (sw, sh))
    px = img.load()
    for y in range(sh):
        for x in range(sw):
            px[x, y] = lerp(BG0, BG0_S, x / sw * 0.55 + y / sh * 0.45)
    return img.resize((w, h), Image.BICUBIC).convert("RGBA")


def dot_grid(img, u):
    d = ImageDraw.Draw(img, "RGBA")
    step, r = u, max(2, u // 24)
    for y in range(step // 2, img.height, step):
        for x in range(step // 2, img.width, step):
            d.ellipse((x - r, y - r, x + r, y + r), fill=BG2 + (120,))


def circuit_traces(img, u, rng, count):
    """PCB-style traces snapped to the dot grid, ending in pads."""
    d = ImageDraw.Draw(img, "RGBA")
    w, h = img.size
    lw = max(3, u // 22)
    for _ in range(count):
        x = (rng.randrange(w // u)) * u + u // 2
        y = (rng.randrange(h // u)) * u + u // 2
        pts = [(x, y)]
        horiz = rng.random() < 0.6
        for _ in range(rng.randint(2, 4)):
            n = rng.randint(2, 6) * u * rng.choice((-1, 1))
            x, y = (x + n, y) if horiz else (x, y + n)
            pts.append((x, y))
            horiz = not horiz
        col = rng.choice((BG3, BG3, AQUA, ORANGE))
        alpha = 110 if col == BG3 else 70
        d.line(pts, fill=col + (alpha,), width=lw, joint="curve")
        for px_, py_ in (pts[0], pts[-1]):
            r = lw * 2.2
            d.ellipse((px_ - r, py_ - r, px_ + r, py_ + r), outline=col + (alpha + 30,), width=lw, fill=BG0 + (255,))


def code_rain(img, u, rng):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    size = int(u * 0.36)
    f = font(F_REG, size)
    for x in range(0, img.width, int(size * 0.95)):
        if rng.random() > 0.22:
            continue
        length = rng.randint(5, 18)
        head = rng.randint(0, img.height // size)
        for i in range(length):
            row = head - i
            if row < 0:
                break
            fade = 1 - i / length
            col = AQUA if i == 0 else GRAY
            d.text((x, row * size), rng.choice(RAIN), font=f, fill=col + (int(60 * fade) + (35 if i == 0 else 0),))
    img.alpha_composite(layer)


def card(img, box, u, title, accent):
    """Window-like card with soft shadow and title bar. Returns content box."""
    x0, y0, x1, y1 = map(int, box)
    radius = int(u * 0.4)
    blur = int(u * 0.55)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + blur // 2, x1, y1 + blur), radius, fill=FG + (60,))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))

    d = ImageDraw.Draw(img, "RGBA")
    bar = int(u * 0.85)
    d.rounded_rectangle((x0, y0, x1, y1), radius, fill=BG0 + (255,), outline=BG2 + (255,), width=max(2, u // 32))
    d.rounded_rectangle((x0, y0, x1, y0 + bar), radius, fill=BG1 + (255,))
    d.rectangle((x0 + 2, y0 + bar - radius, x1 - 2, y0 + bar), fill=BG1 + (255,))
    d.line((x0, y0 + bar, x1, y0 + bar), fill=BG2 + (255,), width=max(2, u // 40))
    # accent strip on the left of the title bar
    d.rectangle((x0 + radius, y0 + bar - max(3, u // 18), x0 + radius + u * 1.6, y0 + bar), fill=accent + (255,))

    r = int(bar * 0.16)
    for i, c in enumerate((RED_L, YELLOW_L, GREEN_L)):
        cx = x0 + u * 0.55 + i * r * 3.2
        d.ellipse((cx - r, y0 + bar / 2 - r, cx + r, y0 + bar / 2 + r), fill=c + (255,))
    f = font(F_REG, u * 0.3)
    tw = d.textlength(title, font=f)
    d.text(((x0 + x1) / 2 - tw / 2, y0 + bar / 2), title, font=f, fill=FG3 + (255,), anchor="lm")
    pad = u * 0.55
    return x0 + pad, y0 + bar + pad, x1 - pad, y1 - pad


def segments(d, x, y, segs, f, fb):
    for text, col in segs:
        ff = fb if col in (ORANGE, GREEN, RED) else f
        d.text((x, y), text, font=ff, fill=col + (255,))
        x += d.textlength(text, font=ff)
    return x


TERMINAL = [
    [("~/infra ", BLUE), ("main ", PURPLE), ("❯ ", GREEN), ("kubectl get pods -n prod", FG)],
    [("NAME                      READY  STATUS            AGE", GRAY)],
    [("api-gateway-7d9f8-x2k4p   1/1    ", FG3), ("Running", GREEN), ("           42d", FG3)],
    [("auth-svc-5c6b9-mq8zt      1/1    ", FG3), ("Running", GREEN), ("           42d", FG3)],
    [("postgres-0                1/1    ", FG3), ("Running", GREEN), ("           97d", FG3)],
    [("redis-master-0            1/1    ", FG3), ("Running", GREEN), ("           97d", FG3)],
    [("worker-6f7c4-jj9wd        0/1    ", FG3), ("CrashLoopBackOff", RED), ("  3m", FG3)],
    [],
    [("~/infra ", BLUE), ("main ", PURPLE), ("❯ ", GREEN), ("terraform apply -auto-approve", FG)],
    [("Apply complete! ", GREEN), ("Resources: 12 added, 0 changed, 0 destroyed.", FG3)],
    [],
    [("~/infra ", BLUE), ("main ", PURPLE), ("❯ ", GREEN), ("git push origin main", FG)],
    [("  pipeline #4096  ", FG3), ("lint ✓  test ✓  build ✓  deploy ✓", GREEN)],
    [],
    [("~/infra ", BLUE), ("main ", PURPLE), ("❯ ", GREEN)],
]


def terminal(img, x0, y0, width, u):
    fs = u * 0.34
    lh = fs * 1.6
    height = u * 0.85 + u * 1.1 + lh * len(TERMINAL)
    cx0, cy0, _, _ = card(img, (x0, y0, x0 + width, y0 + height), u, "ops@mainframe: ~/infra", ORANGE)
    d = ImageDraw.Draw(img, "RGBA")
    f, fb = font(F_REG, fs), font(F_BOLD, fs)
    y = cy0
    x = cx0
    for row in TERMINAL:
        x = segments(d, cx0, y, row, f, fb)
        y += lh
    # block cursor after the last prompt
    d.rectangle((x + 3, y - lh + fs * 0.12, x + fs * 0.62, y - lh + fs * 1.22), fill=FG + (230,))
    return y0 + height


def metrics(img, box, u, rng):
    cx0, cy0, cx1, cy1 = card(img, box, u, "grafana  //  api p99 latency  //  24h", AQUA)
    d = ImageDraw.Draw(img, "RGBA")

    # stat tiles
    stats = [("uptime", "99.98%", GREEN), ("req/s", "12.4k", BLUE), ("errors", "0.02%", ORANGE), ("p99", "84ms", PURPLE)]
    gap = u * 0.3
    tw = (cx1 - cx0 - gap * (len(stats) - 1)) / len(stats)
    th = u * 1.5
    fl, fv = font(F_REG, u * 0.24), font(F_BOLD, u * 0.48)
    for i, (label, value, col) in enumerate(stats):
        tx = cx0 + i * (tw + gap)
        d.rounded_rectangle((tx, cy0, tx + tw, cy0 + th), int(u * 0.2), fill=BG0_S + (255,), outline=BG2 + (255,), width=2)
        d.rectangle((tx, cy0 + u * 0.2, tx + max(4, u // 14), cy0 + th - u * 0.2), fill=col + (255,))
        d.text((tx + u * 0.3, cy0 + u * 0.18), label, font=fl, fill=GRAY + (255,))
        d.text((tx + u * 0.3, cy0 + u * 0.55), value, font=fv, fill=col + (255,))

    # chart area
    gx0, gy0, gx1, gy1 = cx0 + u * 0.9, cy0 + th + u * 0.45, cx1, cy1 - u * 0.35
    fa = font(F_LIGHT, u * 0.22)
    for i in range(5):
        gy = gy0 + (gy1 - gy0) * i / 4
        d.line((gx0, gy, gx1, gy), fill=BG2 + (255,), width=2)
        d.text((cx0, gy), f"{200 - i * 50}", font=fa, fill=GRAY + (255,), anchor="lm")
    for i, lab in enumerate(("00:00", "06:00", "12:00", "18:00", "now")):
        d.text((gx0 + (gx1 - gx0) * i / 4, gy1 + u * 0.1), lab, font=fa, fill=GRAY + (255,), anchor="mt")

    n = 160
    vals = []
    v = 80.0
    for i in range(n):
        v += rng.uniform(-6, 6) + (80 - v) * 0.12
        spike = 95 * math.exp(-((i - 0.62 * n) / 3.2) ** 2)  # one incident, then recovery
        vals.append(min(195, max(20, v + spike)))
    pts = [(gx0 + (gx1 - gx0) * i / (n - 1), gy1 - (gy1 - gy0) * val / 200) for i, val in enumerate(vals)]

    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.polygon(pts + [(gx1, gy1), (gx0, gy1)], fill=AQUA + (45,))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img, "RGBA")
    # alert threshold
    ty = gy1 - (gy1 - gy0) * 150 / 200
    x = gx0
    while x < gx1:
        d.line((x, ty, min(x + u * 0.25, gx1), ty), fill=RED_L + (200,), width=max(2, u // 40))
        x += u * 0.45
    d.text((gx1, ty - u * 0.08), "alert > 150ms", font=fa, fill=RED_L + (255,), anchor="rb")
    d.line(pts, fill=AQUA + (255,), width=max(3, u // 22), joint="curve")
    px_, py_ = pts[int(0.62 * n)]
    d.ellipse((px_ - u * 0.12, py_ - u * 0.12, px_ + u * 0.12, py_ + u * 0.12), fill=ORANGE + (255,))
    d.text((px_ + u * 0.2, py_ - u * 0.05), "incident #42 resolved", font=fa, fill=ORANGE + (255,), anchor="lm")


def topology(img, box, u):
    cx0, cy0, cx1, cy1 = card(img, box, u, "topology  //  prod", BLUE)
    d = ImageDraw.Draw(img, "RGBA")
    W, H = cx1 - cx0, cy1 - cy0
    nw, nh = W * 0.15, u * 0.78
    f = font(F_BOLD, u * 0.26)

    def pos(fx, fy):
        return cx0 + W * fx, cy0 + H * fy

    nodes = {
        "internet": (pos(0.08, 0.5), GRAY),
        "lb": (pos(0.29, 0.5), ORANGE),
        "ingress": (pos(0.5, 0.5), BLUE),
        "api": (pos(0.71, 0.16), GREEN),
        "auth": (pos(0.71, 0.5), GREEN),
        "worker": (pos(0.71, 0.84), RED),
        "postgres": (pos(0.92, 0.3), PURPLE),
        "redis": (pos(0.92, 0.72), YELLOW),
    }
    edges = [("internet", "lb"), ("lb", "ingress"), ("ingress", "api"), ("ingress", "auth"), ("ingress", "worker"),
             ("api", "postgres"), ("auth", "postgres"), ("api", "redis"), ("worker", "redis")]
    lw = max(3, u // 24)
    for a, b in edges:
        (ax, ay), _ = nodes[a]
        (bx, by), _ = nodes[b]
        sx, ex = ax + nw / 2, bx - nw / 2
        mx = (sx + ex) / 2
        col = RED_L if "worker" in (a, b) else BG3
        d.line([(sx, ay), (mx, ay), (mx, by), (ex, by)], fill=col + (255,), width=lw, joint="curve")
        d.polygon([(ex, by), (ex - u * 0.16, by - u * 0.1), (ex - u * 0.16, by + u * 0.1)], fill=col + (255,))
    for name, ((x, y), col) in nodes.items():
        d.rounded_rectangle((x - nw / 2, y - nh / 2, x + nw / 2, y + nh / 2), int(u * 0.18),
                            fill=BG0_S + (255,), outline=col + (255,), width=max(3, u // 26))
        r = u * 0.08
        d.ellipse((x - nw / 2 + u * 0.2 - r, y - r, x - nw / 2 + u * 0.2 + r, y + r), fill=col + (255,))
        d.text((x + u * 0.08, y), name, font=f, fill=FG + (255,), anchor="mm")


def tagline(img, cx, y, u):
    d = ImageDraw.Draw(img, "RGBA")
    f = font(F_LIGHT, u * 0.36)
    segs = [("build", FG3), ("  ·  ", ORANGE), ("ship", FG3), ("  ·  ", ORANGE),
            ("observe", FG3), ("  ·  ", ORANGE), ("break", FG3), ("  ·  ", ORANGE), ("fix", FG3)]
    total = sum(d.textlength(t, font=f) for t, _ in segs)
    f2 = font(F_LIGHT, u * 0.26)
    quote = "there is no cloud, it's just someone else's computer"
    pw = max(total, d.textlength(quote, font=f2)) / 2 + u * 0.8
    # soft backing so circuit traces never cross the text
    back = Image.new("RGBA", img.size, BG0 + (0,))
    ImageDraw.Draw(back).rounded_rectangle((cx - pw, y - u * 0.45, cx + pw, y + u * 1.4), int(u * 0.5), fill=BG0 + (235,))
    img.alpha_composite(back.filter(ImageFilter.GaussianBlur(u * 0.12)))
    d = ImageDraw.Draw(img, "RGBA")
    x = cx - total / 2
    for t, c in segs:
        d.text((x, y), t, font=f, fill=c + (255,))
        x += d.textlength(t, font=f)
    d.text((cx, y + u * 0.75), quote, font=f2, fill=GRAY + (255,), anchor="mt")


def make(w, h, out, seed=11):
    rng = random.Random(seed)
    u = min(w, h) // 22
    img = background(w, h)
    dot_grid(img, u)
    circuit_traces(img, u, rng, count=int(w * h / (u * u) / 40))
    code_rain(img, u, rng)

    if w >= h:  # landscape: terminal left, metrics + topology stacked right
        top, bottom = u * 2.2, h - u * 3.4
        term_w = u * 17.5
        right_x0 = u * 2.6 + term_w + u * 1.1
        right_x1 = w - u * 2.6
        gap = u * 0.9
        ph = (bottom - top - gap) / 2
        # measure terminal height, then center it in the same band
        term_h = u * 0.85 + u * 1.1 + u * 0.34 * 1.6 * len(TERMINAL)
        terminal(img, u * 2.6, top + (bottom - top - term_h) / 2, term_w, u)
        metrics(img, (right_x0, top, right_x1, top + ph), u, rng)
        topology(img, (right_x0, top + ph + gap, right_x1, bottom), u)
        tagline(img, w / 2, h - u * 2.35, u)
    else:  # portrait: stack everything
        x0, x1 = u * 2.2, w - u * 2.2
        term_h = u * 0.85 + u * 1.1 + u * 0.34 * 1.6 * len(TERMINAL)
        ph = u * 7.8
        gap = u * 1.0
        total = term_h + ph * 2 + gap * 2
        y = (h - total) / 2 - u * 0.6
        terminal(img, x0, y, x1 - x0, u)
        y += term_h + gap
        metrics(img, (x0, y, x1, y + ph), u, rng)
        y += ph + gap
        topology(img, (x0, y, x1, y + ph), u)
        tagline(img, w / 2, y + ph + u * 1.4, u)

    img.convert("RGB").save(out, optimize=True)
    print(f"wrote {out} ({w}x{h})")


if __name__ == "__main__":
    out_dir = Path(sys.argv[1]).expanduser()
    (out_dir / "portrait").mkdir(parents=True, exist_ok=True)
    make(3840, 2160, out_dir / "devops-light.png")
    make(2160, 3840, out_dir / "portrait" / "devops-light-portrait.png")
