"""Generate a modern layered forest wallpaper (light, nature palette).

Flat, layered style: warm sky with a soft sun, misty mountains and five
pine-forest layers that darken towards the viewer, with mist between them.
Deterministic (fixed seed). Writes a landscape (3840x2160) and a portrait
(2160x3840) version.

Usage: python gen_forest_wallpaper.py OUT_DIR
Requires: Pillow
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

SEED = 7
SS = 2  # supersampling factor for anti-aliased silhouettes

SKY_TOP = (226, 236, 224)
SKY_HORIZON = (251, 241, 214)
SUN = (253, 236, 196)
SUN_GLOW = (250, 214, 160)
MIST = (243, 239, 220)
BIRD = (70, 84, 74)

# (base y as fraction of H, hill amplitude, tree height min/max, spacing, gap chance, colour)
# Sizes are fractions of m = min(W, H) so portrait and landscape look alike.
MOUNTAINS = [
    (0.50, 0.13, (186, 204, 196)),
    (0.56, 0.09, (164, 187, 176)),
]
FORESTS = [
    (0.61, 0.025, (0.05, 0.08), 0.020, 0.10, (138, 165, 148)),
    (0.68, 0.030, (0.07, 0.12), 0.034, 0.18, (108, 142, 122)),
    (0.76, 0.035, (0.10, 0.17), 0.055, 0.25, (78, 115, 95)),
    (0.86, 0.040, (0.14, 0.24), 0.085, 0.35, (52, 86, 68)),
    (0.97, 0.025, (0.22, 0.36), 0.160, 0.45, (33, 58, 45)),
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


def mist(img, y0, y1, max_alpha):
    """Vertical mist ramp: transparent at y0, max_alpha at y1 and below."""
    w, h = img.size
    ramp = Image.new("L", (1, h))
    for y in range(h):
        t = min(max((y - y0) / max(y1 - y0, 1), 0), 1)
        ramp.putpixel((0, y), int(max_alpha * t * t * (3 - 2 * t)))
    img.paste(Image.new("RGB", img.size, MIST), (0, 0), ramp.resize((w, h)))


def make(W, H, out):
    rng = random.Random(SEED)
    m = min(W, H)

    # Sky gradient down to the horizon.
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    horizon = 0.62 * H
    for y in range(H):
        t = min(y / horizon, 1) ** 0.8
        d.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(SKY_TOP, SKY_HORIZON)))

    # Sun with a wide soft glow.
    sx, sy, sr = W * 0.70, H * 0.33, m * 0.085
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([sx - sr * 3, sy - sr * 3, sx + sr * 3, sy + sr * 3], fill=150)
    glow = glow.filter(ImageFilter.GaussianBlur(sr * 1.4))
    glow = Image.blend(glow, Image.effect_noise((W, H), 64), 0.04)  # dither: no banding rings
    img.paste(Image.new("RGB", (W, H), SUN_GLOW), (0, 0), glow)
    disk = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(disk).ellipse([(sx - sr) * SS, (sy - sr) * SS, (sx + sr) * SS, (sy + sr) * SS], fill=235)
    paint(img, disk, SUN)

    # A few distant birds near the sun.
    birds = Image.new("L", (W * SS, H * SS), 0)
    bd = ImageDraw.Draw(birds)
    for _ in range(5):
        bx, by = sx + rng.uniform(-0.30, 0.05) * m, sy + rng.uniform(-0.18, 0.02) * m
        s = rng.uniform(0.008, 0.014) * m
        pts = [(bx - s, by - s * 0.35), (bx - s * 0.45, by - s * 0.5), (bx, by),
               (bx + s * 0.45, by - s * 0.5), (bx + s, by - s * 0.35)]
        bd.line([(x * SS, y * SS) for x, y in pts], fill=110, width=max(int(s * 0.16 * SS), 2), joint="curve")
    paint(img, birds, BIRD)

    # Mountains.
    for base, amp, color in MOUNTAINS:
        f = ridge(W, base * H, amp * m, rng, waves=6)
        mask = Image.new("L", (W * SS, H * SS), 0)
        pts = [(x * SS, f(x) * SS) for x in range(0, W + 8, 8)]
        ImageDraw.Draw(mask).polygon(pts + [(W * SS, H * SS), (0, H * SS)], fill=255)
        paint(img, mask, color)
        mist(img, base * H - amp * m, base * H + 0.08 * H, 120)

    # Forest layers, far to near, with mist settling between them.
    for i, (base, amp, (hmin, hmax), spacing, gap, color) in enumerate(FORESTS):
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
        if i < len(FORESTS) - 1:
            mist(img, base * H - hmax * m * 0.6, base * H + 0.05 * H, 110 - i * 14)

    # Fine film grain so the flat areas do not band.
    noise = Image.effect_noise((W, H), 18).convert("RGB")
    img = Image.blend(img, noise, 0.028)

    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, optimize=True)
    print(f"wrote {out} ({W}x{H})")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out_dir = Path(sys.argv[1]).expanduser()
    make(3840, 2160, out_dir / "forest-light.png")
    make(2160, 3840, out_dir / "portrait" / "forest-light-portrait.png")


if __name__ == "__main__":
    main()
