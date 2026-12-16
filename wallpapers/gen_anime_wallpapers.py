"""Generate 4K anime-scenery wallpapers for cars, soldiers, and nature.

Combines crisp SVG vector art (rendered via rsvg-convert) with Pillow
atmospheric bloom, cel-shaded clouds, glow effects, petals/sparks, and grain.

Scenes (each in light & dark, landscape 3840x2160 & portrait 2160x3840):
  - anime-cars-1:     JDM sports coupe on a mountain/coastal pass
  - anime-cars-2:     Cyberpunk/expressway supercar under city skyline
  - anime-soldiers-1: Tactical anime squad silhouette on a misty ridge
  - anime-soldiers-2: Lone futuristic sentinel overlooking a valley & orbital ring
  - anime-nature-1:   Shinkai/Ghibli valley, river, waterfall & cumulus/comet sky
  - anime-nature-2:   Mt. Fuji & sakura blossoms over a calm lake (day & yozakura)

Usage: python gen_anime_wallpapers.py OUT_DIR [cars-1|cars-2|soldiers-1|soldiers-2|nature-1|nature-2|all]
Requires: Pillow, rsvg-convert
"""
from __future__ import annotations

import math
import random
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

SEED = 202


def render_svg(svg: str, w: int, h: int) -> Image.Image:
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as f:
        f.write(svg)
        svg_path = Path(f.name)
    png_path = svg_path.with_suffix(".png")
    try:
        subprocess.run(
            ["rsvg-convert", "-w", str(w), "-h", str(h), str(svg_path), "-o", str(png_path)],
            check=True,
        )
        with Image.open(png_path) as im:
            return im.convert("RGBA")
    finally:
        svg_path.unlink(missing_ok=True)
        png_path.unlink(missing_ok=True)


def add_bloom(img: Image.Image, radius: float, strength: float = 0.24) -> Image.Image:
    glow = img.convert("RGB").filter(ImageFilter.GaussianBlur(radius))
    return Image.blend(img.convert("RGB"), glow, strength).convert("RGBA")


def save_jpg(img: Image.Image, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    noise = Image.effect_noise(img.size, 14).convert("RGB")
    final = Image.blend(img.convert("RGB"), noise, 0.02)
    final.save(out, quality=95, subsampling=0)
    print(f"wrote {out} ({img.width}x{img.height})")


def cloud_svg(cx: float, cy: float, scale: float, light_col: str, mid_col: str, shadow_col: str) -> str:
    puffs = [
        (-135, 35, 78), (-65, -12, 95), (25, -48, 112),
        (115, -6, 90), (178, 42, 70), (0, 48, 125),
    ]
    parts = [f'<g transform="translate({cx},{cy}) scale({scale})">']
    for dx, dy, r in puffs:
        parts.append(f'<circle cx="{dx}" cy="{dy + 12}" r="{r}" fill="{shadow_col}"/>')
    for dx, dy, r in puffs:
        parts.append(f'<circle cx="{dx}" cy="{dy + 4}" r="{r * 0.96}" fill="{mid_col}"/>')
    for dx, dy, r in puffs:
        parts.append(f'<circle cx="{dx - 8}" cy="{dy - 6}" r="{r * 0.88}" fill="{light_col}"/>')
    parts.append("</g>")
    return "\n".join(parts)


def stars_svg(w: int, h_max: float, count: int, rng: random.Random, m: int) -> str:
    dots = []
    for _ in range(count):
        sx, sy = rng.uniform(0, w), rng.uniform(0, h_max)
        sr = rng.uniform(0.8, 2.2) * m / 2160
        dots.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#ffffff" opacity="{rng.uniform(0.35, 0.95):.2f}"/>')
    return "\n".join(dots)


def particles(img: Image.Image, count: int, rng: random.Random, color: tuple[int, int, int], alpha_range: tuple[int, int], petal: bool = True) -> Image.Image:
    w, h = img.size
    m = min(w, h)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(count):
        px, py = rng.uniform(0, w), rng.uniform(0, h)
        sz = rng.uniform(0.004, 0.011) * m
        if petal:
            ang = rng.uniform(0, math.tau)
            ca, sa = math.cos(ang), math.sin(ang)
            pts = [(px + lx * ca - ly * sa, py + lx * sa + ly * ca)
                   for lx, ly in ((0, -sz), (sz * 0.65, -sz * 0.15), (0, sz * 0.9), (-sz * 0.65, -sz * 0.15))]
            d.polygon(pts, fill=color + (rng.randint(*alpha_range),))
        else:
            d.ellipse((px - sz * 0.4, py - sz * 0.4, px + sz * 0.4, py + sz * 0.4), fill=color + (rng.randint(*alpha_range),))
    return Image.alpha_composite(img, layer)


def sports_car_svg(cx: float, cy: float, s: float, body: str, shade: str, glass: str, light_beam: str, tail_col: str, dark: bool) -> str:
    glow = ""
    if dark:
        glow = (
            f'<polygon points="{s*0.92},{-s*0.10} {s*2.6},{s*0.18} {s*2.6},{-s*0.30}" fill="{light_beam}" opacity="0.22"/>'
            f'<circle cx="{-s*0.96}" cy="{-s*0.13}" r="{s*0.16}" fill="{tail_col}" opacity="0.32"/>'
        )
    return f"""<g transform="translate({cx},{cy})">
  {glow}
  <!-- Ground shadow -->
  <ellipse cx="0" cy="{s*0.13}" rx="{s*1.12}" ry="{s*0.09}" fill="#05070d" opacity="0.65"/>
  <!-- Car body -->
  <path d="M{-s*0.98} {s*0.02} L{-s*1.02} {-s*0.16} L{-s*0.86} {-s*0.22} L{-s*0.52} {-s*0.25}
           Q {-s*0.24} {-s*0.48} {s*0.05} {-s*0.48} L{s*0.36} {-s*0.45} L{s*0.68} {-s*0.24}
           L{s*0.98} {-s*0.18} Q {s*1.04} {-s*0.06} {s*0.96} {s*0.04} Z" fill="{body}"/>
  <!-- Lower cel shade -->
  <path d="M{-s*0.96} {s*0.02} L{s*0.95} {s*0.04} L{s*0.92} {-s*0.06} L{-s*0.94} {-s*0.08} Z" fill="{shade}"/>
  <!-- Rear spoiler -->
  <path d="M{-s*0.94} {-s*0.22} L{-s*1.06} {-s*0.34} L{-s*0.86} {-s*0.34} L{-s*0.82} {-s*0.24} Z" fill="{shade}"/>
  <!-- Windows -->
  <path d="M{-s*0.42} {-s*0.25} Q {-s*0.20} {-s*0.43} {s*0.05} {-s*0.43} L{s*0.32} {-s*0.40} L{s*0.54} {-s*0.24} Z" fill="{glass}"/>
  <!-- Headlight & Taillight -->
  <polygon points="{s*0.88},{-s*0.14} {s*0.98},{-s*0.12} {s*0.95},{-s*0.07} {s*0.85},{-s*0.09}" fill="{light_beam}"/>
  <rect x="{-s*1.00}" y="{-s*0.17}" width="{s*0.07}" height="{s*0.06}" rx="2" fill="{tail_col}"/>
  <!-- Wheels -->
  <circle cx="{-s*0.56}" cy="{s*0.04}" r="{s*0.17}" fill="#11131a"/>
  <circle cx="{-s*0.56}" cy="{s*0.04}" r="{s*0.10}" fill="#6e778c"/>
  <circle cx="{s*0.56}" cy="{s*0.04}" r="{s*0.17}" fill="#11131a"/>
  <circle cx="{s*0.56}" cy="{s*0.04}" r="{s*0.10}" fill="#6e778c"/>
</g>"""


def soldier_svg(cx: float, cy: float, s: float, col: str, visor: str, rifle: bool = True) -> str:
    gun = ""
    if rifle:
        gun = f'<path d="M{s*0.05} {-s*0.55} L{s*0.62} {-s*0.42} L{s*0.60} {-s*0.36} L{s*0.02} {-s*0.48} Z" fill="{col}"/>'
    return f"""<g transform="translate({cx},{cy})">
  <!-- Legs -->
  <path d="M{-s*0.14} {-s*0.42} L{-s*0.22} 0 L{-s*0.10} 0 L{-s*0.02} {-s*0.36} L{s*0.06} 0 L{s*0.18} 0 L{s*0.12} {-s*0.42} Z" fill="{col}"/>
  <!-- Torso & tactical pack -->
  <path d="M{-s*0.20} {-s*0.82} L{s*0.18} {-s*0.82} L{s*0.14} {-s*0.40} L{-s*0.16} {-s*0.40} Z" fill="{col}"/>
  <rect x="{-s*0.28}" y="{-s*0.80}" width="{s*0.11}" height="{s*0.30}" rx="{s*0.03}" fill="{col}"/>
  <!-- Helmet & head -->
  <circle cx="0" cy="{-s*0.95}" r="{s*0.12}" fill="{col}"/>
  <path d="M{-s*0.14} {-s*0.96} Q 0 {-s*1.12} {s*0.15} {-s*0.96} L{s*0.12} {-s*0.90} L{-s*0.12} {-s*0.90} Z" fill="{col}"/>
  <!-- Glowing visor -->
  <rect x="{s*0.02}" y="{-s*0.96}" width="{s*0.10}" height="{s*0.035}" rx="2" fill="{visor}"/>
  {gun}
</g>"""


# ---------------------------------------------------------------------------
# 1. Anime Cars 1: Mountain / Coastal Pass
# ---------------------------------------------------------------------------
def make_cars_1(w: int, h: int, out: Path, mode: str) -> None:
    rng = random.Random(SEED + 1)
    m = min(w, h)
    dark = mode == "dark"
    if not dark:
        sky0, sky1, sky2 = "#3a7ec4", "#86c8eb", "#fde6cc"
        c_lit, c_mid, c_sh = "#ffffff", "#e2effa", "#acc9e6"
        sea, hill = "#3c7fb3", "#2b424d"
        road, line = "#373c4a", "#f5d77f"
        car = sports_car_svg(w * 0.56, h * 0.77, m * 0.22, "#e8edf5", "#9fb0c7", "#2d3b52", "#fff6d6", "#e64545", False)
        stars = ""
    else:
        sky0, sky1, sky2 = "#0a0f22", "#1c2445", "#3d355e"
        c_lit, c_mid, c_sh = "#3c436b", "#282e4d", "#191c33"
        sea, hill = "#131b33", "#111624"
        road, line = "#161924", "#d4b357"
        car = sports_car_svg(w * 0.56, h * 0.77, m * 0.22, "#242b3d", "#131724", "#0f1524", "#bfe4ff", "#ff4757", True)
        stars = stars_svg(w, h * 0.50, 200, rng, m)

    clouds = cloud_svg(w * 0.25, h * 0.30, m / 900, c_lit, c_mid, c_sh) + cloud_svg(w * 0.78, h * 0.26, m / 980, c_lit, c_mid, c_sh)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{sky0}"/><stop offset="58%" stop-color="{sky1}"/><stop offset="100%" stop-color="{sky2}"/>
  </linearGradient></defs>
  <rect width="{w}" height="{h*0.62}" fill="url(#sky)"/>
  {stars}{clouds}
  <rect y="{h*0.60}" width="{w}" height="{h*0.18}" fill="{sea}"/>
  <path d="M0 {h*0.62} Q {w*0.25} {h*0.48} {w*0.58} {h*0.62} L{w} {h*0.58} L{w} {h*0.75} L0 {h*0.75} Z" fill="{hill}"/>
  <!-- Winding asphalt road -->
  <path d="M0 {h*0.74} L{w} {h*0.70} L{w} {h} L0 {h} Z" fill="{road}"/>
  <line x1="0" y1="{h*0.84}" x2="{w}" y2="{h*0.81}" stroke="{line}" stroke-width="{max(3, m*0.004)}" stroke-dasharray="{m*0.05} {m*0.04}"/>
  {car}
</svg>"""
    img = render_svg(svg, w, h)
    img = add_bloom(img, m * 0.012, 0.22)
    save_jpg(img, out)


# ---------------------------------------------------------------------------
# 2. Anime Cars 2: Urban Expressway Skyline
# ---------------------------------------------------------------------------
def make_cars_2(w: int, h: int, out: Path, mode: str) -> None:
    rng = random.Random(SEED + 2)
    m = min(w, h)
    dark = mode == "dark"
    if not dark:
        sky0, sky1, sky2 = "#4e82c9", "#e09aa2", "#fde2b8"
        city, road = "#34354a", "#262838"
        sun = f'<circle cx="{w*0.28}" cy="{h*0.44}" r="{m*0.09}" fill="#fff6df" opacity="0.92"/>'
        car = sports_car_svg(w * 0.42, h * 0.80, m * 0.21, "#d9534f", "#8c2c29", "#242838", "#fff5d6", "#ff5252", False)
        stars = ""
    else:
        sky0, sky1, sky2 = "#090c18", "#151d36", "#2c2b4f"
        city, road = "#0e1324", "#121521"
        sun = f'<circle cx="{w*0.28}" cy="{h*0.28}" r="{m*0.055}" fill="#e6eef8" opacity="0.88"/>'
        car = sports_car_svg(w * 0.42, h * 0.80, m * 0.21, "#1e2738", "#0e131c", "#0c1220", "#7dcfff", "#ff3b6b", True)
        stars = stars_svg(w, h * 0.50, 180, rng, m)

    # Procedural city skyline blocks
    buildings = []
    x = 0.0
    while x < w:
        bw = rng.uniform(0.035, 0.085) * w
        bh = rng.uniform(0.12, 0.34) * h
        buildings.append(f'<rect x="{x:.1f}" y="{h*0.72 - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{city}"/>')
        if dark:
            for wy in range(int(h * 0.72 - bh + 18), int(h * 0.70), int(max(14, m * 0.015))):
                for wx in range(int(x + 10), int(x + bw - 10), int(max(12, m * 0.014))):
                    if rng.random() < 0.32:
                        wc = rng.choice(("#ffd99a", "#7dcfff", "#c4b5fd"))
                        buildings.append(f'<rect x="{wx}" y="{wy}" width="{max(4, m*0.004)}" height="{max(5, m*0.005)}" fill="{wc}" opacity="0.65"/>')
        x += bw * 0.92

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{sky0}"/><stop offset="55%" stop-color="{sky1}"/><stop offset="100%" stop-color="{sky2}"/>
  </linearGradient></defs>
  <rect width="{w}" height="{h}" fill="url(#sky)"/>
  {stars}{sun}
  {''.join(buildings)}
  <rect y="{h*0.72}" width="{w}" height="{h*0.28}" fill="{road}"/>
  <rect y="{h*0.72}" width="{w}" height="{max(4, m*0.004)}" fill="#4c5570" opacity="0.5"/>
  {car}
</svg>"""
    img = render_svg(svg, w, h)
    img = add_bloom(img, m * 0.013, 0.24)
    save_jpg(img, out)


# ---------------------------------------------------------------------------
# 3. Anime Soldiers 1: Tactical Squad on Misty Ridge
# ---------------------------------------------------------------------------
def make_soldiers_1(w: int, h: int, out: Path, mode: str) -> None:
    rng = random.Random(SEED + 3)
    m = min(w, h)
    dark = mode == "dark"
    if not dark:
        sky0, sky1, sky2 = "#5b8ec9", "#b8d4e8", "#f7dfc2"
        c_lit, c_mid, c_sh = "#ffffff", "#e5eef7", "#b8cde0"
        ridge0, ridge1, fg = "#66788a", "#3d4d5c", "#1b222c"
        visor = "#7dcfff"
        stars = ""
    else:
        sky0, sky1, sky2 = "#0b0e18", "#1e2438", "#472c38"
        c_lit, c_mid, c_sh = "#3d3b54", "#29283b", "#191826"
        ridge0, ridge1, fg = "#242838", "#161924", "#0a0c12"
        visor = "#ff7a45"
        stars = stars_svg(w, h * 0.48, 170, rng, m)

    clouds = cloud_svg(w * 0.72, h * 0.32, m / 880, c_lit, c_mid, c_sh)
    squad = (
        soldier_svg(w * 0.36, h * 0.75, m * 0.23, fg, visor, True)
        + soldier_svg(w * 0.48, h * 0.76, m * 0.25, fg, visor, True)
        + soldier_svg(w * 0.60, h * 0.77, m * 0.21, fg, visor, False)
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{sky0}"/><stop offset="58%" stop-color="{sky1}"/><stop offset="100%" stop-color="{sky2}"/>
  </linearGradient></defs>
  <rect width="{w}" height="{h}" fill="url(#sky)"/>
  {stars}{clouds}
  <path d="M0 {h*0.64} Q {w*0.25} {h*0.50} {w*0.52} {h*0.62} Q {w*0.80} {h*0.52} {w} {h*0.60} L{w} {h} L0 {h} Z" fill="{ridge0}"/>
  <path d="M0 {h*0.70} Q {w*0.35} {h*0.62} {w*0.72} {h*0.72} L{w} {h*0.66} L{w} {h} L0 {h} Z" fill="{ridge1}"/>
  <path d="M0 {h} L0 {h*0.78} Q {w*0.45} {h*0.72} {w} {h*0.80} L{w} {h} Z" fill="{fg}"/>
  {squad}
</svg>"""
    img = render_svg(svg, w, h)
    img = add_bloom(img, m * 0.012, 0.22)
    img = particles(img, 45, rng, (255, 165, 95) if dark else (235, 245, 255), (90, 185), petal=False)
    save_jpg(img, out)


# ---------------------------------------------------------------------------
# 4. Anime Soldiers 2: Lone Sentinel & Orbital Ring
# ---------------------------------------------------------------------------
def make_soldiers_2(w: int, h: int, out: Path, mode: str) -> None:
    rng = random.Random(SEED + 4)
    m = min(w, h)
    dark = mode == "dark"
    if not dark:
        sky0, sky1, sky2 = "#6498d4", "#b9daf0", "#f9ead7"
        ring, hill, fg, visor = "#ffffff", "#4d647a", "#19202b", "#38bdf8"
        stars = ""
    else:
        sky0, sky1, sky2 = "#090d1a", "#182442", "#2b3c61"
        ring, hill, fg, visor = "#7dcfff", "#141c2e", "#090c14", "#7dcfff"
        stars = stars_svg(w, h * 0.58, 220, rng, m)

    sentinel = soldier_svg(w * 0.28, h * 0.77, m * 0.30, fg, visor, True)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{sky0}"/><stop offset="60%" stop-color="{sky1}"/><stop offset="100%" stop-color="{sky2}"/>
  </linearGradient></defs>
  <rect width="{w}" height="{h}" fill="url(#sky)"/>
  {stars}
  <!-- Sweeping orbital ring arc -->
  <path d="M{-w*0.1} {h*0.48} Q {w*0.55} {h*0.05} {w*1.1} {h*0.36}" fill="none" stroke="{ring}" stroke-width="{m*0.008}" opacity="0.38"/>
  <path d="M{-w*0.1} {h*0.50} Q {w*0.55} {h*0.07} {w*1.1} {h*0.38}" fill="none" stroke="{ring}" stroke-width="{m*0.003}" opacity="0.65"/>
  <!-- Distant valley & cliff -->
  <path d="M0 {h*0.72} Q {w*0.45} {h*0.58} {w} {h*0.68} L{w} {h} L0 {h} Z" fill="{hill}"/>
  <path d="M0 {h} L0 {h*0.75} Q {w*0.32} {h*0.74} {w*0.46} {h*0.85} L{w*0.60} {h} Z" fill="{fg}"/>
  {sentinel}
</svg>"""
    img = render_svg(svg, w, h)
    img = add_bloom(img, m * 0.014, 0.24)
    save_jpg(img, out)


# ---------------------------------------------------------------------------
# 5. Anime Nature 1: Shinkai Valley, River & Clouds / Comet
# ---------------------------------------------------------------------------
def make_nature_1(w: int, h: int, out: Path, mode: str) -> None:
    rng = random.Random(SEED + 5)
    m = min(w, h)
    dark = mode == "dark"
    if not dark:
        sky0, sky1, sky2 = "#3b82c4", "#82c5ea", "#fcf0d9"
        c_lit, c_mid, c_sh = "#ffffff", "#e2effa", "#aecbe6"
        hill0, hill1, water = "#4d8a68", "#2d5c46", "#58a6d6"
        comet, stars = "", ""
    else:
        sky0, sky1, sky2 = "#0b1026", "#232554", "#683c6b"
        c_lit, c_mid, c_sh = "#4b4b7a", "#303159", "#1d1e3b"
        hill0, hill1, water = "#1c2b3b", "#101926", "#22345e"
        comet = (
            f'<line x1="{w*0.20}" y1="{h*0.14}" x2="{w*0.62}" y2="{h*0.34}" stroke="#c4b5fd" stroke-width="{m*0.011}" stroke-linecap="round" opacity="0.85"/>'
            f'<circle cx="{w*0.62}" cy="{h*0.34}" r="{m*0.012}" fill="#ffffff"/>'
        )
        stars = stars_svg(w, h * 0.52, 200, rng, m)

    clouds = cloud_svg(w * 0.26, h * 0.30, m / 860, c_lit, c_mid, c_sh) + cloud_svg(w * 0.78, h * 0.28, m / 920, c_lit, c_mid, c_sh)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{sky0}"/><stop offset="56%" stop-color="{sky1}"/><stop offset="100%" stop-color="{sky2}"/>
  </linearGradient></defs>
  <rect width="{w}" height="{h}" fill="url(#sky)"/>
  {stars}{clouds}{comet}
  <path d="M0 {h*0.66} Q {w*0.30} {h*0.52} {w*0.64} {h*0.65} Q {w*0.86} {h*0.56} {w} {h*0.64} L{w} {h} L0 {h} Z" fill="{hill0}"/>
  <!-- Winding valley river -->
  <path d="M{w*0.48} {h*0.64} Q {w*0.62} {h*0.74} {w*0.42} {h*0.84} Q {w*0.28} {h*0.92} {w*0.48} {h} L{w*0.72} {h} Q {w*0.56} {h*0.90} {w*0.68} {h*0.82} Q {w*0.76} {h*0.72} {w*0.54} {h*0.64} Z" fill="{water}"/>
  <path d="M0 {h} L0 {h*0.72} Q {w*0.24} {h*0.68} {w*0.42} {h*0.82} L{w*0.26} {h} Z" fill="{hill1}"/>
  <path d="M{w} {h} L{w} {h*0.70} Q {w*0.80} {h*0.68} {w*0.66} {h*0.84} L{w*0.78} {h} Z" fill="{hill1}"/>
</svg>"""
    img = render_svg(svg, w, h)
    img = add_bloom(img, m * 0.012, 0.24)
    img = particles(img, 40, rng, (255, 224, 178) if not dark else (180, 235, 255), (100, 195), petal=not dark)
    save_jpg(img, out)


# ---------------------------------------------------------------------------
# 6. Anime Nature 2: Sakura & Mt. Fuji
# ---------------------------------------------------------------------------
def make_nature_2(w: int, h: int, out: Path, mode: str) -> None:
    rng = random.Random(SEED + 6)
    m = min(w, h)
    dark = mode == "dark"
    if not dark:
        sky0, sky1, sky2 = "#84c2eb", "#cde7f6", "#fce7ec"
        fuji, snow, hill, branch = "#7e8fb0", "#f7f9fc", "#56667d", "#3b2c35"
        b1, b2, moon, stars = "#f7a8c4", "#ffd1e1", "", ""
    else:
        sky0, sky1, sky2 = "#0e1224", "#1d2240", "#3a294d"
        fuji, snow, hill, branch = "#1c223b", "#8a99bd", "#121629", "#140e16"
        b1, b2 = "#b85d8e", "#f09bc6"
        moon = f'<circle cx="{w*0.64}" cy="{h*0.30}" r="{m*0.085}" fill="#fff6e0" opacity="0.93"/>'
        stars = stars_svg(w, h * 0.55, 180, rng, m)

    clusters = []
    for cx, cy, r in (
        (w * 0.06, h * 0.10, m * 0.12), (w * 0.16, h * 0.14, m * 0.10),
        (w * 0.25, h * 0.08, m * 0.09), (w * 0.10, h * 0.24, m * 0.08),
        (w * 0.92, h * 0.09, m * 0.11), (w * 0.82, h * 0.14, m * 0.09),
    ):
        clusters.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{b1}" opacity="0.9"/>')
        clusters.append(f'<circle cx="{cx - r*0.18}" cy="{cy - r*0.15}" r="{r*0.72}" fill="{b2}" opacity="0.88"/>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{sky0}"/><stop offset="60%" stop-color="{sky1}"/><stop offset="100%" stop-color="{sky2}"/>
  </linearGradient></defs>
  <rect width="{w}" height="{h}" fill="url(#sky)"/>
  {stars}{moon}
  <path d="M{w*0.24} {h*0.80} Q {w*0.42} {h*0.62} {w*0.47} {h*0.44} L{w*0.53} {h*0.44} Q {w*0.58} {h*0.62} {w*0.76} {h*0.80} Z" fill="{fuji}"/>
  <path d="M{w*0.47} {h*0.44} L{w*0.53} {h*0.44} Q {w*0.555} {h*0.51} {w*0.58} {h*0.54} L{w*0.54} {h*0.52} L{w*0.50} {h*0.55} L{w*0.46} {h*0.52} L{w*0.42} {h*0.54} Q {w*0.445} {h*0.51} {w*0.47} {h*0.44} Z" fill="{snow}"/>
  <path d="M0 {h} L0 {h*0.78} Q {w*0.25} {h*0.72} {w*0.52} {h*0.79} Q {w*0.78} {h*0.84} {w} {h*0.76} L{w} {h} Z" fill="{hill}"/>
  <path d="M0 {h*0.22} Q {w*0.16} {h*0.16} {w*0.30} {h*0.07}" fill="none" stroke="{branch}" stroke-width="{m*0.02}" stroke-linecap="round"/>
  <path d="M{w} {h*0.18} Q {w*0.86} {h*0.14} {w*0.76} {h*0.09}" fill="none" stroke="{branch}" stroke-width="{m*0.016}" stroke-linecap="round"/>
  {''.join(clusters)}
</svg>"""
    img = render_svg(svg, w, h)
    img = add_bloom(img, m * 0.012, 0.20)
    img = particles(img, 55, rng, (255, 220, 232) if not dark else (245, 178, 218), (125, 215), petal=True)
    save_jpg(img, out)


GENERATORS = {
    "cars-1": make_cars_1,
    "cars-2": make_cars_2,
    "soldiers-1": make_soldiers_1,
    "soldiers-2": make_soldiers_2,
    "nature-1": make_nature_1,
    "nature-2": make_nature_2,
}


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
        for mode in ("light", "dark"):
            fn(3840, 2160, out_dir / f"anime-{name}-{mode}.jpg", mode)
            fn(2160, 3840, out_dir / "portrait" / f"anime-{name}-{mode}-portrait.jpg", mode)


if __name__ == "__main__":
    main()
