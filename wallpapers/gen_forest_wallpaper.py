"""Generate a modern layered forest wallpaper in a light (day) or dark (night) palette.

Flat, layered style: sky with a soft sun (day) or moon and stars (night),
misty mountains and five pine-forest layers that darken towards the viewer,
with mist between them. Deterministic (fixed seed), so both variants share
the same landscape. Writes a landscape (3840x2160) and a portrait (2160x3840)
version of each requested variant.

Usage: python gen_forest_wallpaper.py OUT_DIR [light|dark|all]   (default: all)
Requires: Pillow
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

SEED = 7
SS = 2  # supersampling factor for anti-aliased silhouettes

# Sizes are fractions of m = min(W, H) so portrait and landscape look alike.
# MOUNTAINS: (base y as fraction of H, amplitude, colour)
# FORESTS:   (base y, hill amplitude, tree height min/max, spacing, gap chance, colour)
PALETTES = {
    "light": {
        "sky_top": (226, 236, 224), "sky_horizon": (251, 241, 214),
        "sun": (253, 236, 196), "sun_glow": (250, 214, 160), "glow_alpha": 150,
        "mist": (243, 239, 220), "mist_scale": 1.0,
        "birds": (70, 84, 74), "stars": 0,
        "mountains": [(186, 204, 196), (164, 187, 176)],
        "forests": [(138, 165, 148), (108, 142, 122), (78, 115, 95), (52, 86, 68), (33, 58, 45)],
    },
    # Everforest-dark night: deep blue-green sky, pale moon, stars, cool mist.
    "dark": {
        "sky_top": (20, 27, 32), "sky_horizon": (58, 72, 74),
        "sun": (226, 222, 196), "sun_glow": (110, 132, 124), "glow_alpha": 110,
        "mist": (66, 80, 80), "mist_scale": 0.75,
        "birds": None, "stars": 420,
        "mountains": [(56, 70, 72), (47, 61, 62)],
        "forests": [(42, 57, 55), (35, 49, 47), (29, 41, 39), (23, 33, 31), (16, 24, 23)],
    },
}
MOUNTAIN_SHAPE = [(0.50, 0.13), (0.56, 0.09)]
FOREST_SHAPE = [
    (0.61, 0.025, (0.05, 0.08), 0.020, 0.10),
    (0.68, 0.030, (0.07, 0.12), 0.034, 0.18),
    (0.76, 0.035, (0.10, 0.17), 0.055, 0.25),
    (0.86, 0.040, (0.14, 0.24), 0.085, 0.35),
    (0.97, 0.025, (0.22, 0.36), 0.160, 0.45),
]


def ridge(width, base, amp, rng, waves=5):
    """Smooth ridge: y(x) as a sum of sines with random phases."""
    comps = [(rng.uniform(0.6, 1.4) * (k + 1) * 2 * math.pi / width,
              rng.uniform(0, 2 * math.pi),
              amp / (k + 1) ** 1.1) for k in range(waves)]
    return lambda x: base + sum(a * math.sin(f * x + p) for f, p, a in comps)


def pine(cx, base, h, rng):
    """Jagged pine silhouette polygon, apex at the top."""
    w = h * rng.uniform(0.28, 0.34)
    tiers = rng.randint(5, 7)
    top = base - h
    crown = h * 0.88
    left, right = [(cx, top)], []
    for i in range(1, tiers + 1):
        t = i / tiers
        y_out = top + crown * t
        out = w / 2 * t ** 0.85
        inner = out * 0.55
        left += [(cx - out, y_out), (cx - inner, y_out - crown / tiers * 0.25)]
        right += [(cx + out, y_out), (cx + inner, y_out - crown / tiers * 0.25)]
    trunk = max(w * 0.06, 1.5)
    left += [(cx - trunk, top + crown - crown / tiers * 0.2), (cx - trunk, base + h * 0.04)]
    right += [(cx + trunk, top + crown - crown / tiers * 0.2), (cx + trunk, base + h * 0.04)]
    return left + [(cx + trunk, base + h * 0.04)] + list(reversed(right))


def paint(img, mask_ss, color):
    mask = mask_ss.resize(img.size, Image.LANCZOS)
    img.paste(Image.new("RGB", img.size, color), (0, 0), mask)


def mist(img, y0, y1, max_alpha, color):
    """Vertical mist ramp: transparent at y0, max_alpha at y1 and below."""
    w, h = img.size
    ramp = Image.new("L", (1, h))
    for y in range(h):
        t = min(max((y - y0) / max(y1 - y0, 1), 0), 1)
        ramp.putpixel((0, y), int(max_alpha * t * t * (3 - 2 * t)))
    img.paste(Image.new("RGB", img.size, color), (0, 0), ramp.resize((w, h)))


def make(W, H, out, pal):
    rng = random.Random(SEED)
    m = min(W, H)

    # Sky gradient down to the horizon.
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    horizon = 0.62 * H
    for y in range(H):
        t = min(y / horizon, 1) ** 0.8
        d.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(pal["sky_top"], pal["sky_horizon"])))

    # Stars (night only), on their own RNG so the landscape stays identical.
    if pal["stars"]:
        srng = random.Random(SEED + 1)
        stars = Image.new("L", (W * SS, H * SS), 0)
        sd = ImageDraw.Draw(stars)
        for _ in range(int(pal["stars"] * W * H / (3840 * 2160))):
            x, y = srng.uniform(0, W), srng.uniform(0, 0.55 * H) ** 1.0
            r = srng.choice((0.6, 0.8, 1.0, 1.0, 1.4, 2.0)) * m / 2160
            sd.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=srng.randint(90, 230))
        paint(img, stars, (236, 232, 214))

    # Sun (day) or moon (night) with a wide soft glow.
    sx, sy, sr = W * 0.70, H * 0.33, m * 0.085
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([sx - sr * 3, sy - sr * 3, sx + sr * 3, sy + sr * 3], fill=pal["glow_alpha"])
    glow = glow.filter(ImageFilter.GaussianBlur(sr * 1.4))
    glow = Image.blend(glow, Image.effect_noise((W, H), 64), 0.04)  # dither: no banding rings
    img.paste(Image.new("RGB", (W, H), pal["sun_glow"]), (0, 0), glow)
    disk = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(disk).ellipse([(sx - sr) * SS, (sy - sr) * SS, (sx + sr) * SS, (sy + sr) * SS], fill=235)
    paint(img, disk, pal["sun"])

    # A few distant birds near the sun (day only; the RNG still advances at
    # night so the mountains and trees match the day image).
    birds = Image.new("L", (W * SS, H * SS), 0)
    bd = ImageDraw.Draw(birds)
    for _ in range(5):
        bx, by = sx + rng.uniform(-0.30, 0.05) * m, sy + rng.uniform(-0.18, 0.02) * m
        s = rng.uniform(0.008, 0.014) * m
        pts = [(bx - s, by - s * 0.35), (bx - s * 0.45, by - s * 0.5), (bx, by),
               (bx + s * 0.45, by - s * 0.5), (bx + s, by - s * 0.35)]
        bd.line([(x * SS, y * SS) for x, y in pts], fill=110, width=max(int(s * 0.16 * SS), 2), joint="curve")
    if pal["birds"]:
        paint(img, birds, pal["birds"])

    # Mountains.
    ms = pal["mist_scale"]
    for (base, amp), color in zip(MOUNTAIN_SHAPE, pal["mountains"]):
        f = ridge(W, base * H, amp * m, rng, waves=6)
        mask = Image.new("L", (W * SS, H * SS), 0)
        pts = [(x * SS, f(x) * SS) for x in range(0, W + 8, 8)]
        ImageDraw.Draw(mask).polygon(pts + [(W * SS, H * SS), (0, H * SS)], fill=255)
        paint(img, mask, color)
        mist(img, base * H - amp * m, base * H + 0.08 * H, int(120 * ms), pal["mist"])

    # Forest layers, far to near, with mist settling between them.
    for i, ((base, amp, (hmin, hmax), spacing, gap), color) in enumerate(zip(FOREST_SHAPE, pal["forests"])):
        f = ridge(W, base * H, amp * m, rng, waves=4)
        mask = Image.new("L", (W * SS, H * SS), 0)
        md = ImageDraw.Draw(mask)
        pts = [(x * SS, f(x) * SS) for x in range(0, W + 8, 8)]
        md.polygon(pts + [(W * SS, H * SS), (0, H * SS)], fill=255)
        x = -spacing * m * rng.random()
        while x < W + spacing * m:
            if rng.random() > gap:
                h = rng.uniform(hmin, hmax) * m
                tree = pine(x, f(x) + h * 0.03, h, rng)
                md.polygon([(px * SS, py * SS) for px, py in tree], fill=255)
            x += spacing * m * rng.uniform(0.55, 1.35)
        paint(img, mask, color)
        if i < len(FOREST_SHAPE) - 1:
            mist(img, base * H - hmax * m * 0.6, base * H + 0.05 * H, int((110 - i * 14) * ms), pal["mist"])

    # Fine film grain so the flat areas do not band.
    noise = Image.effect_noise((W, H), 18).convert("RGB")
    img = Image.blend(img, noise, 0.028)

    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, optimize=True)
    print(f"wrote {out} ({W}x{H})")


def main():
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] not in ("light", "dark", "all")):
        sys.exit(__doc__)
    out_dir = Path(sys.argv[1]).expanduser()
    variants = ("light", "dark") if len(sys.argv) == 2 or sys.argv[2] == "all" else (sys.argv[2],)
    for v in variants:
        make(3840, 2160, out_dir / f"forest-{v}.png", PALETTES[v])
        make(2160, 3840, out_dir / "portrait" / f"forest-{v}-portrait.png", PALETTES[v])


if __name__ == "__main__":
    main()
