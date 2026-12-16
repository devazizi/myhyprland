"""Generate additional 4K procedural wallpapers (landscape + portrait, light + dark).

Styles:
  - topo:    Topographic contour map over a soft radial/diagonal gradient
  - dunes:   Layered sweeping sand/silk dunes with soft rim lighting
  - horizon: Calm archipelago sunset (light) or moonlit night (dark) with water reflection
  - prism:   Layered translucent organic gradient waves with soft shadows

All outputs are deterministic (fixed seed) and written in both landscape
(3840x2160) and portrait (2160x3840) resolutions.

Usage: python gen_more_wallpapers.py OUT_DIR [topo|dunes|horizon|prism|all]
Requires: Pillow
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SEED = 42


def lerp_color(c0: tuple[int, int, int], c1: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        round(c0[0] + (c1[0] - c0[0]) * t),
        round(c0[1] + (c1[1] - c0[1]) * t),
        round(c0[2] + (c1[2] - c0[2]) * t),
    )


def vertical_gradient(w: int, h: int, top: tuple[int, int, int], bottom: tuple[int, int, int], power: float = 1.0) -> Image.Image:
    strip = Image.new("RGB", (1, h))
    px = strip.load()
    for y in range(h):
        t = (y / max(h - 1, 1)) ** power
        px[0, y] = lerp_color(top, bottom, t)
    return strip.resize((w, h), Image.Resampling.BILINEAR)


def diagonal_gradient(w: int, h: int, c0: tuple[int, int, int], c1: tuple[int, int, int]) -> Image.Image:
    sw, sh = max(64, w // 16), max(64, h // 16)
    small = Image.new("RGB", (sw, sh))
    px = small.load()
    for y in range(sh):
        ty = y / max(sh - 1, 1)
        for x in range(sw):
            tx = x / max(sw - 1, 1)
            px[x, y] = lerp_color(c0, c1, 0.55 * tx + 0.45 * ty)
    return small.resize((w, h), Image.Resampling.BICUBIC)


def add_grain(img: Image.Image, strength: float = 0.025, sigma: int = 16) -> Image.Image:
    noise = Image.effect_noise(img.size, sigma).convert("RGB")
    return Image.blend(img, noise, strength)


def sine_wave_fn(width: int, base: float, amp: float, rng: random.Random, waves: int = 5):
    comps = [
        (
            rng.uniform(0.65, 1.35) * (k + 1) * 2 * math.pi / width,
            rng.uniform(0, 2 * math.pi),
            amp / (k + 1) ** 1.15,
        )
        for k in range(waves)
    ]
    return lambda x: base + sum(a * math.sin(f * x + p) for f, p, a in comps)


# ---------------------------------------------------------------------------
# 1. Topographic Contours (topo)
# ---------------------------------------------------------------------------
TOPO_PALETTES = {
    "light": {
        "bg0": (253, 246, 227),  # Everforest light bg0
        "bg1": (239, 235, 212),
        "line": (147, 159, 145),
        "major": (92, 106, 114),
        "accent": (53, 167, 124),
    },
    "dark": {
        "bg0": (30, 36, 42),
        "bg1": (20, 25, 30),
        "line": (68, 80, 86),
        "major": (118, 134, 130),
        "accent": (131, 192, 146),
    },
}


def make_topo(w: int, h: int, out: Path, mode: str) -> None:
    pal = TOPO_PALETTES[mode]
    rng = random.Random(SEED + 10)
    img = diagonal_gradient(w, h, pal["bg0"], pal["bg1"]).convert("RGBA")

    # Build smooth 2D elevation field on a coarse grid, then trace marching-squares
    # iso-contours directly into high-res vector lines.
    gw, gh = 160, int(160 * h / w)
    peaks = [
        (rng.uniform(0.15, 0.85) * gw, rng.uniform(0.15, 0.85) * gh, rng.uniform(18, 36), rng.choice((-1, 1)))
        for _ in range(7)
    ]
    field = [[0.0] * gw for _ in range(gh)]
    for y in range(gh):
        for x in range(gw):
            v = 0.35 * math.sin(x * 0.045) * math.cos(y * 0.045)
            for px, py, rad, sign in peaks:
                dx, dy = x - px, y - py
                v += sign * math.exp(-(dx * dx + dy * dy) / (2 * rad * rad))
            field[y][x] = v

    vmin = min(min(r) for r in field)
    vmax = max(max(r) for r in field)
    levels = 22
    sx = w / (gw - 1)
    sy = h / (gh - 1)

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    for lvl in range(1, levels):
        iso = vmin + (vmax - vmin) * (lvl / levels)
        is_major = lvl % 4 == 0
        is_accent = lvl in (8, 16)
        color = pal["accent"] if is_accent else (pal["major"] if is_major else pal["line"])
        alpha = 135 if is_accent else (110 if is_major else 65)
        width = max(2, int(min(w, h) * (0.0022 if is_major else 0.0012)))
        col_rgba = color + (alpha,)

        for y in range(gh - 1):
            r0, r1 = field[y], field[y + 1]
            for x in range(gw - 1):
                v00, v10, v11, v01 = r0[x], r0[x + 1], r1[x + 1], r1[x]
                pts = []
                edges = (
                    (v00, v10, (x, y), (x + 1, y)),
                    (v10, v11, (x + 1, y), (x + 1, y + 1)),
                    (v11, v01, (x + 1, y + 1), (x, y + 1)),
                    (v01, v00, (x, y + 1), (x, y)),
                )
                for a, b, (x0, y0), (x1, y1) in edges:
                    if (a < iso <= b) or (b < iso <= a):
                        t = (iso - a) / (b - a)
                        pts.append(((x0 + (x1 - x0) * t) * sx, (y0 + (y1 - y0) * t) * sy))
                if len(pts) == 2:
                    draw.line(pts, fill=col_rgba, width=width)
                elif len(pts) == 4:
                    draw.line(pts[:2], fill=col_rgba, width=width)
                    draw.line(pts[2:], fill=col_rgba, width=width)

    img = Image.alpha_composite(img, overlay).convert("RGB")
    img = add_grain(img, 0.022)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, optimize=True)
    print(f"wrote {out} ({w}x{h})")


# ---------------------------------------------------------------------------
# 2. Layered Silk Dunes (dunes)
# ---------------------------------------------------------------------------
DUNES_PALETTES = {
    "light": {
        "sky_top": (244, 232, 214),
        "sky_bot": (252, 245, 230),
        "sun": (255, 244, 220),
        "layers": [
            (236, 210, 178),
            (226, 192, 154),
            (212, 172, 130),
            (194, 150, 108),
            (170, 126, 88),
        ],
        "rim": (250, 234, 206),
    },
    "dark": {
        "sky_top": (18, 22, 34),
        "sky_bot": (44, 48, 66),
        "sun": (228, 224, 208),
        "layers": [
            (50, 52, 72),
            (40, 42, 60),
            (32, 34, 50),
            (24, 26, 40),
            (16, 18, 28),
        ],
        "rim": (110, 108, 138),
    },
}


def make_dunes(w: int, h: int, out: Path, mode: str) -> None:
    pal = DUNES_PALETTES[mode]
    rng = random.Random(SEED + 20)
    m = min(w, h)

    img = vertical_gradient(w, h, pal["sky_top"], pal["sky_bot"], power=0.85).convert("RGBA")

    # Soft sun / moon glow
    sx, sy, sr = w * 0.28, h * 0.28, m * 0.065
    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).ellipse((sx - sr * 3.5, sy - sr * 3.5, sx + sr * 3.5, sy + sr * 3.5), fill=130)
    glow = glow.filter(ImageFilter.GaussianBlur(sr * 1.5))
    img.paste(Image.new("RGB", (w, h), pal["sun"]), (0, 0), glow)

    disk = Image.new("L", (w, h), 0)
    ImageDraw.Draw(disk).ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=225)
    img.paste(Image.new("RGB", (w, h), pal["sun"]), (0, 0), disk)

    # Sweeping dune ridges with soft shadow underlap + subtle sunlit rim
    bases = [0.48, 0.57, 0.67, 0.78, 0.89]
    amps = [0.06, 0.07, 0.08, 0.09, 0.07]
    for base, amp, col in zip(bases, amps, pal["layers"]):
        fn = sine_wave_fn(w, base * h, amp * m, rng, waves=4)
        pts = [(x, fn(x)) for x in range(0, w + 16, 16)]

        # Soft drop shadow above the dune ridge
        sh = Image.new("L", (w, h), 0)
        ImageDraw.Draw(sh).polygon(pts + [(w, h), (0, h)], fill=90)
        sh = sh.filter(ImageFilter.GaussianBlur(m * 0.018))
        img.paste(Image.new("RGB", (w, h), (10, 10, 16)), (0, 0), sh)

        # Solid dune layer
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.polygon(pts + [(w, h), (0, h)], fill=col + (255,))
        # Crisp rim highlight along crest
        ld.line(pts, fill=pal["rim"] + (95,), width=max(2, int(m * 0.0022)))
        img = Image.alpha_composite(img, layer)

    img = add_grain(img.convert("RGB"), 0.025)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, optimize=True)
    print(f"wrote {out} ({w}x{h})")


# ---------------------------------------------------------------------------
# 3. Minimalist Archipelago Horizon (horizon)
# ---------------------------------------------------------------------------
HORIZON_PALETTES = {
    "light": {
        "sky_top": (198, 218, 224),
        "sky_bot": (252, 232, 206),
        "water_top": (236, 218, 198),
        "water_bot": (132, 164, 174),
        "sun": (255, 244, 214),
        "islands": [(148, 170, 172), (108, 134, 138), (70, 96, 102)],
    },
    "dark": {
        "sky_top": (14, 18, 28),
        "sky_bot": (44, 58, 74),
        "water_top": (38, 52, 68),
        "water_bot": (12, 16, 26),
        "sun": (228, 232, 220),
        "islands": [(34, 46, 58), (24, 34, 44), (16, 22, 30)],
    },
}


def make_horizon(w: int, h: int, out: Path, mode: str) -> None:
    pal = HORIZON_PALETTES[mode]
    rng = random.Random(SEED + 30)
    m = min(w, h)
    hy = int(h * 0.56)

    sky = vertical_gradient(w, hy, pal["sky_top"], pal["sky_bot"], power=0.9)
    water = vertical_gradient(w, h - hy, pal["water_top"], pal["water_bot"], power=1.1)
    img = Image.new("RGB", (w, h))
    img.paste(sky, (0, 0))
    img.paste(water, (0, hy))

    # Stars at night
    if mode == "dark":
        sd = ImageDraw.Draw(img)
        for _ in range(280):
            x = rng.uniform(0, w)
            y = rng.uniform(0, hy * 0.85)
            r = rng.choice((0.8, 1.1, 1.5)) * m / 2160
            b = rng.randint(120, 235)
            sd.ellipse((x - r, y - r, x + r, y + r), fill=(b, b, b))

    # Sun/moon + water reflection shimmer
    sx, sy, sr = w * 0.62, hy - m * 0.14, m * 0.065
    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).ellipse((sx - sr * 3, sy - sr * 3, sx + sr * 3, sy + sr * 3), fill=115)
    glow = glow.filter(ImageFilter.GaussianBlur(sr * 1.3))
    img.paste(Image.new("RGB", (w, h), pal["sun"]), (0, 0), glow)

    disk = Image.new("L", (w, h), 0)
    ImageDraw.Draw(disk).ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=235)
    img.paste(Image.new("RGB", (w, h), pal["sun"]), (0, 0), disk)

    # Shimmering reflection column on water
    refl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rd = ImageDraw.Draw(refl)
    for y in range(hy + 4, h, max(4, int(m * 0.004))):
        t = (y - hy) / max(h - hy, 1)
        half_w = sr * (0.9 - 0.55 * t) * rng.uniform(0.6, 1.35)
        alpha = int(115 * (1 - t) ** 1.4)
        rd.line((sx - half_w, y, sx + half_w, y), fill=pal["sun"] + (alpha,), width=max(2, int(m * 0.0025)))
    img = Image.alpha_composite(img.convert("RGBA"), refl).convert("RGB")

    # Distant islands & headlands sitting on the horizon
    for idx, col in enumerate(pal["islands"]):
        amp = (0.045 + idx * 0.02) * m
        fn = sine_wave_fn(w, hy - amp * 0.25, amp, rng, waves=5)
        pts = [(x, min(hy + 2, fn(x))) for x in range(0, w + 12, 12)]
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(layer).polygon(pts + [(w, hy + 2), (0, hy + 2)], fill=col + (255,))
        img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")

    img = add_grain(img, 0.022)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, optimize=True)
    print(f"wrote {out} ({w}x{h})")


# ---------------------------------------------------------------------------
# 4. Translucent Geometric Waves (prism)
# ---------------------------------------------------------------------------
PRISM_PALETTES = {
    "light": {
        "bg0": (239, 241, 245),  # Catppuccin Latte base
        "bg1": (230, 233, 239),
        "waves": [
            (114, 135, 253, 75),   # lavender
            (30, 102, 245, 70),    # blue
            (23, 146, 153, 70),    # teal
            (136, 57, 239, 65),    # mauve
            (223, 142, 29, 55),    # yellow/peach
        ],
    },
    "dark": {
        "bg0": (24, 24, 37),     # Catppuccin Mocha mantle
        "bg1": (30, 30, 46),     # Mocha base
        "waves": [
            (137, 180, 250, 70),   # blue
            (203, 166, 247, 65),   # mauve
            (148, 226, 213, 60),   # teal
            (245, 194, 231, 50),   # pink
            (250, 179, 135, 45),   # peach
        ],
    },
}


def make_prism(w: int, h: int, out: Path, mode: str) -> None:
    pal = PRISM_PALETTES[mode]
    rng = random.Random(SEED + 40)
    m = min(w, h)

    img = diagonal_gradient(w, h, pal["bg0"], pal["bg1"]).convert("RGBA")
    for idx, col in enumerate(pal["waves"]):
        base = h * (0.32 + idx * 0.13)
        fn = sine_wave_fn(w, base, m * 0.09, rng, waves=3)
        pts = [(x, fn(x)) for x in range(0, w + 16, 16)]

        sh = Image.new("L", (w, h), 0)
        ImageDraw.Draw(sh).polygon(pts + [(w, h), (0, h)], fill=55)
        sh = sh.filter(ImageFilter.GaussianBlur(m * 0.025))
        img.paste(Image.new("RGB", (w, h), (0, 0, 0)), (0, 0), sh)

        wave = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(wave).polygon(pts + [(w, h), (0, h)], fill=col)
        img = Image.alpha_composite(img, wave)

    img = add_grain(img.convert("RGB"), 0.022)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, optimize=True)
    print(f"wrote {out} ({w}x{h})")


def save_wallpaper(img: Image.Image, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() in (".jpg", ".jpeg"):
        img.save(out, quality=95, subsampling=0)
    else:
        img.save(out, compress_level=1)
    print(f"wrote {out} ({img.width}x{img.height})")


# ---------------------------------------------------------------------------
# 5. Aurora / Misty Peaks (aurora)
# ---------------------------------------------------------------------------
AURORA_PALETTES = {
    "light": {
        "sky_top": (213, 226, 234),
        "sky_bot": (248, 236, 224),
        "ribbons": [(142, 198, 186, 85), (168, 188, 224, 75), (234, 196, 168, 65)],
        "peaks": [(166, 184, 192), (128, 148, 158), (92, 112, 124), (58, 76, 88)],
    },
    "dark": {
        "sky_top": (14, 18, 30),
        "sky_bot": (26, 36, 54),
        "ribbons": [(86, 206, 172, 95), (122, 162, 247, 80), (187, 154, 247, 65)],
        "peaks": [(36, 46, 66), (26, 34, 50), (18, 24, 36), (12, 16, 24)],
    },
}


def make_aurora(w: int, h: int, out: Path, mode: str) -> None:
    pal = AURORA_PALETTES[mode]
    rng = random.Random(SEED + 50)
    m = min(w, h)
    img = vertical_gradient(w, h, pal["sky_top"], pal["sky_bot"], power=0.9).convert("RGBA")

    if mode == "dark":
        stars = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sd = ImageDraw.Draw(stars)
        for _ in range(320):
            x, y = rng.uniform(0, w), rng.uniform(0, h * 0.65)
            r = rng.choice((0.7, 1.0, 1.4)) * m / 2160
            sd.ellipse((x - r, y - r, x + r, y + r), fill=(220, 230, 250, rng.randint(100, 220)))
        img = Image.alpha_composite(img, stars)

    # Flowing aurora / mist ribbons
    for idx, col in enumerate(pal["ribbons"]):
        fn = sine_wave_fn(w, h * (0.26 + idx * 0.08), m * 0.07, rng, waves=4)
        ribbon = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ribbon)
        top_pts = [(x, fn(x) - m * 0.05) for x in range(0, w + 24, 24)]
        bot_pts = [(x, fn(x) + m * 0.07) for x in range(w, -1, -24)]
        rd.polygon(top_pts + bot_pts, fill=col)
        ribbon = ribbon.filter(ImageFilter.GaussianBlur(m * 0.045))
        img = Image.alpha_composite(img, ribbon)

    # Jagged mountain silhouettes
    for idx, col in enumerate(pal["peaks"]):
        base = h * (0.56 + idx * 0.10)
        amp = m * (0.09 - idx * 0.012)
        fn = sine_wave_fn(w, base, amp, rng, waves=6)
        pts = [(x, fn(x) + rng.uniform(-0.008, 0.008) * m) for x in range(0, w + 16, 16)]
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(layer).polygon(pts + [(w, h), (0, h)], fill=col + (255,))
        img = Image.alpha_composite(img, layer)

    img = add_grain(img.convert("RGB"), 0.022)
    save_wallpaper(img, out)


# ---------------------------------------------------------------------------
# 6. Desert Canyon Mesas (canyon)
# ---------------------------------------------------------------------------
CANYON_PALETTES = {
    "light": {
        "sky_top": (251, 241, 199),  # Gruvbox light bg0
        "sky_bot": (245, 220, 178),
        "sun": (254, 236, 192),
        "mesas": [(214, 158, 108), (192, 126, 82), (164, 96, 62), (124, 68, 46)],
    },
    "dark": {
        "sky_top": (29, 32, 33),     # Gruvbox dark hard
        "sky_bot": (60, 56, 54),
        "sun": (235, 219, 178),
        "mesas": [(80, 68, 60), (62, 52, 46), (46, 38, 34), (30, 26, 24)],
    },
}


def make_canyon(w: int, h: int, out: Path, mode: str) -> None:
    pal = CANYON_PALETTES[mode]
    rng = random.Random(SEED + 60)
    m = min(w, h)
    img = vertical_gradient(w, h, pal["sky_top"], pal["sky_bot"], power=0.85).convert("RGBA")

    sx, sy, sr = w * 0.74, h * 0.27, m * 0.07
    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).ellipse((sx - sr * 3.2, sy - sr * 3.2, sx + sr * 3.2, sy + sr * 3.2), fill=115)
    glow = glow.filter(ImageFilter.GaussianBlur(sr * 1.4))
    img.paste(Image.new("RGB", (w, h), pal["sun"]), (0, 0), glow)

    disk = Image.new("L", (w, h), 0)
    ImageDraw.Draw(disk).ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=230)
    img.paste(Image.new("RGB", (w, h), pal["sun"]), (0, 0), disk)

    # Stepped flat-top mesa silhouettes
    for idx, col in enumerate(pal["mesas"]):
        y_base = h * (0.52 + idx * 0.11)
        pts = [(0, y_base)]
        x = 0.0
        while x < w:
            step_w = rng.uniform(0.08, 0.22) * w
            plateau_y = y_base + rng.uniform(-0.07, 0.07) * m
            pts.append((x + step_w * 0.15, plateau_y))
            pts.append((x + step_w * 0.85, plateau_y))
            x += step_w
        pts.append((w, y_base))
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(layer).polygon(pts + [(w, h), (0, h)], fill=col + (255,))
        img = Image.alpha_composite(img, layer)

    img = add_grain(img.convert("RGB"), 0.025)
    save_wallpaper(img, out)


# ---------------------------------------------------------------------------
# 7. Minimalist Concentric Rings & Orbs (rings)
# ---------------------------------------------------------------------------
RINGS_PALETTES = {
    "light": {
        "bg0": (250, 244, 237),  # Rose Pine Dawn
        "bg1": (242, 233, 225),
        "orb0": (234, 157, 52, 65),
        "orb1": (215, 130, 126, 55),
        "ring": (87, 82, 121),
    },
    "dark": {
        "bg0": (35, 33, 54),     # Rose Pine Moon
        "bg1": (25, 23, 36),
        "orb0": (196, 167, 231, 55),
        "orb1": (235, 111, 146, 45),
        "ring": (224, 222, 244),
    },
}


def make_rings(w: int, h: int, out: Path, mode: str) -> None:
    pal = RINGS_PALETTES[mode]
    m = min(w, h)
    img = diagonal_gradient(w, h, pal["bg0"], pal["bg1"]).convert("RGBA")

    for (cx, cy, r, col) in (
        (w * 0.34, h * 0.42, m * 0.34, pal["orb0"]),
        (w * 0.68, h * 0.58, m * 0.30, pal["orb1"]),
    ):
        orb = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(orb).ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
        orb = orb.filter(ImageFilter.GaussianBlur(m * 0.09))
        img = Image.alpha_composite(img, orb)

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    cx, cy = w * 0.5, h * 0.5
    lw = max(2, int(m * 0.0022))
    for i in range(1, 7):
        r = m * (0.12 * i)
        alpha = max(18, 75 - i * 9)
        od.ellipse((cx - r, cy - r, cx + r, cy + r), outline=pal["ring"] + (alpha,), width=lw)
    img = Image.alpha_composite(img, overlay).convert("RGB")
    img = add_grain(img, 0.022)
    save_wallpaper(img, out)


# ---------------------------------------------------------------------------
# 8. Smooth Ambient Mesh Gradient (mesh)
# ---------------------------------------------------------------------------
MESH_PALETTES = {
    "light": {
        "bg": (242, 236, 188),  # Kanagawa Lotus
        "blobs": [
            (0.20, 0.25, 0.45, (181, 210, 214)),
            (0.80, 0.30, 0.42, (230, 198, 178)),
            (0.48, 0.80, 0.50, (202, 216, 176)),
            (0.85, 0.82, 0.40, (214, 194, 218)),
        ],
    },
    "dark": {
        "bg": (22, 22, 29),     # Kanagawa Wave sumiInk0
        "blobs": [
            (0.22, 0.28, 0.48, (45, 79, 103)),
            (0.78, 0.26, 0.44, (84, 58, 92)),
            (0.45, 0.78, 0.52, (42, 74, 68)),
            (0.82, 0.76, 0.40, (98, 66, 52)),
        ],
    },
}


def make_mesh(w: int, h: int, out: Path, mode: str) -> None:
    pal = MESH_PALETTES[mode]
    sw, sh = max(120, w // 12), max(120, h // 12)
    sm = min(sw, sh)
    img = Image.new("RGB", (sw, sh), pal["bg"]).convert("RGBA")
    for fx, fy, fr, col in pal["blobs"]:
        blob = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        cx, cy, r = fx * sw, fy * sh, fr * sm
        ImageDraw.Draw(blob).ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (185,))
        blob = blob.filter(ImageFilter.GaussianBlur(sm * 0.22))
        img = Image.alpha_composite(img, blob)
    img = img.convert("RGB").resize((w, h), Image.Resampling.BICUBIC)
    img = add_grain(img, 0.025)
    save_wallpaper(img, out)


GENERATORS = {
    "topo": make_topo,
    "dunes": make_dunes,
    "horizon": make_horizon,
    "prism": make_prism,
    "aurora": make_aurora,
    "canyon": make_canyon,
    "rings": make_rings,
    "mesh": make_mesh,
}
PNG_STYLES = {"topo", "dunes", "horizon", "prism"}


def main() -> None:
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    out_dir = Path(sys.argv[1]).expanduser()
    kind = sys.argv[2] if len(sys.argv) == 3 else "all"
    if kind != "all" and kind not in GENERATORS:
        sys.exit(f"Unknown style {kind!r}. Choose from: {', '.join(GENERATORS)}, all")
    styles = list(GENERATORS) if kind == "all" else [kind]

    for name in styles:
        fn = GENERATORS[name]
        ext = ".png" if name in PNG_STYLES else ".jpg"
        for mode in ("light", "dark"):
            fn(3840, 2160, out_dir / f"{name}-{mode}{ext}", mode)
            fn(2160, 3840, out_dir / "portrait" / f"{name}-{mode}-portrait{ext}", mode)


if __name__ == "__main__":
    main()
