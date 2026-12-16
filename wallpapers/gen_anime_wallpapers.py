"""Generate 4K anime-scenery wallpapers (landscape + portrait, light + dark).

Combines crisp SVG vector art (rendered via rsvg-convert) with Pillow
atmospheric bloom, cel-shaded cloud highlights, drifting petals, and grain.

Scenes:
  - anime-shrine: Torii gate overlooking the sea/valley with cumulus clouds or comet sky
  - anime-street: Utility poles, power lines, and railway crossing at golden hour or night
  - anime-sakura: Framing cherry blossom branches and distant Mt. Fuji (day & yozakura)

Usage: python gen_anime_wallpapers.py OUT_DIR [shrine|street|sakura|all]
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

SEED = 108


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


def add_bloom(img: Image.Image, radius: float, strength: float = 0.25) -> Image.Image:
    glow = img.convert("RGB").filter(ImageFilter.GaussianBlur(radius))
    return Image.blend(img.convert("RGB"), glow, strength).convert("RGBA")


def save_jpg(img: Image.Image, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    noise = Image.effect_noise(img.size, 14).convert("RGB")
    final = Image.blend(img.convert("RGB"), noise, 0.02)
    final.save(out, quality=95, subsampling=0)
    print(f"wrote {out} ({img.width}x{img.height})")


def cloud_svg(cx: float, cy: float, scale: float, light_col: str, mid_col: str, shadow_col: str) -> str:
    # Layered cel-shaded cumulus cloud puffs
    puffs = [
        (-130, 35, 78), (-60, -10, 95), (25, -45, 110),
        (115, -5, 90), (175, 42, 70), (0, 48, 125),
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


def sakura_petals(img: Image.Image, count: int, rng: random.Random, color: tuple[int, int, int], alpha_range: tuple[int, int]) -> Image.Image:
    w, h = img.size
    m = min(w, h)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(count):
        px = rng.uniform(0, w)
        py = rng.uniform(0, h)
        sz = rng.uniform(0.005, 0.013) * m
        ang = rng.uniform(0, math.tau)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for lx, ly in ((0, -sz), (sz * 0.65, -sz * 0.15), (0, sz * 0.9), (-sz * 0.65, -sz * 0.15)):
            pts.append((px + lx * ca - ly * sa, py + lx * sa + ly * ca))
        d.polygon(pts, fill=color + (rng.randint(*alpha_range),))
    return Image.alpha_composite(img, layer)


# ---------------------------------------------------------------------------
# 1. Anime Shrine & Cumulus / Comet Sky
# ---------------------------------------------------------------------------
def make_shrine(w: int, h: int, out: Path, mode: str) -> None:
    rng = random.Random(SEED + 1)
    m = min(w, h)

    if mode == "light":
        sky0, sky1, sky2 = "#3b82c4", "#7cc2e8", "#fbe7cf"
        sea0, sea1 = "#4e97c9", "#2a5d8a"
        c_lit, c_mid, c_sh = "#ffffff", "#e2effa", "#aecbe6"
        hill = "#2e4b52"
        torii, torii_sh = "#d9483b", "#8c241b"
        lantern_glow = ""
        comet = ""
        stars = ""
    else:
        sky0, sky1, sky2 = "#0b1026", "#232554", "#683c6b"
        sea0, sea1 = "#1c2246", "#0b0e1f"
        c_lit, c_mid, c_sh = "#4b4b7a", "#303159", "#1d1e3b"
        hill = "#111526"
        torii, torii_sh = "#28141c", "#12090e"
        lantern_glow = (
            f'<circle cx="{w*0.5}" cy="{h*0.64}" r="{m*0.035}" fill="#ffb86c" opacity="0.22"/>'
            f'<rect x="{w*0.494}" y="{h*0.625}" width="{m*0.012}" height="{m*0.018}" rx="2" fill="#ffd99a"/>'
        )
        comet = (
            f'<line x1="{w*0.18}" y1="{h*0.14}" x2="{w*0.58}" y2="{h*0.35}" stroke="url(#cometGrad)" stroke-width="{m*0.014}" stroke-linecap="round"/>'
            f'<circle cx="{w*0.58}" cy="{h*0.35}" r="{m*0.012}" fill="#ffffff"/>'
            f'<circle cx="{w*0.58}" cy="{h*0.35}" r="{m*0.04}" fill="#9dd6ff" opacity="0.35"/>'
        )
        star_dots = []
        for _ in range(180):
            sx, sy = rng.uniform(0, w), rng.uniform(0, h * 0.52)
            sr = rng.uniform(0.8, 2.2) * m / 2160
            star_dots.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#ffffff" opacity="{rng.uniform(0.35,0.95):.2f}"/>')
        stars = "\n".join(star_dots)

    clouds = (
        cloud_svg(w * 0.24, h * 0.34, m / 900, c_lit, c_mid, c_sh)
        + cloud_svg(w * 0.78, h * 0.30, m / 820, c_lit, c_mid, c_sh)
    )

    tx, ty = w * 0.5, h * 0.66
    ts = m * 0.22
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{sky0}"/>
      <stop offset="55%" stop-color="{sky1}"/>
      <stop offset="100%" stop-color="{sky2}"/>
    </linearGradient>
    <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{sea0}"/>
      <stop offset="100%" stop-color="{sea1}"/>
    </linearGradient>
    <linearGradient id="cometGrad" x1="0" y1="0" x2="1" y2="0.5">
      <stop offset="0%" stop-color="#a5d8ff" stop-opacity="0"/>
      <stop offset="70%" stop-color="#c4b5fd" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.95"/>
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h*0.62}" fill="url(#sky)"/>
  {stars}
  {clouds}
  {comet}
  <rect y="{h*0.62}" width="{w}" height="{h*0.38}" fill="url(#sea)"/>
  <!-- Distant headland -->
  <path d="M0 {h*0.62} Q {w*0.2} {h*0.54} {w*0.42} {h*0.62} Z" fill="{hill}" opacity="0.65"/>
  <!-- Foreground cliff & stone steps -->
  <path d="M0 {h} L0 {h*0.72} Q {w*0.32} {h*0.65} {w*0.52} {h*0.69} Q {w*0.78} {h*0.74} {w} {h*0.68} L{w} {h} Z" fill="{hill}"/>
  <!-- Torii Gate -->
  <g transform="translate({tx},{ty})">
    <rect x="{-ts*0.42}" y="{-ts*0.65}" width="{ts*0.11}" height="{ts*0.78}" fill="{torii_sh}"/>
    <rect x="{ts*0.31}" y="{-ts*0.65}" width="{ts*0.11}" height="{ts*0.78}" fill="{torii_sh}"/>
    <rect x="{-ts*0.41}" y="{-ts*0.65}" width="{ts*0.09}" height="{ts*0.78}" fill="{torii}"/>
    <rect x="{ts*0.32}" y="{-ts*0.65}" width="{ts*0.09}" height="{ts*0.78}" fill="{torii}"/>
    <rect x="{-ts*0.56}" y="{-ts*0.50}" width="{ts*1.12}" height="{ts*0.08}" rx="3" fill="{torii}"/>
    <path d="M{-ts*0.72} {-ts*0.72} Q 0 {-ts*0.62} {ts*0.72} {-ts*0.72} L{ts*0.66} {-ts*0.61} Q 0 {-ts*0.53} {-ts*0.66} {-ts*0.61} Z" fill="{torii_sh}"/>
    <path d="M{-ts*0.72} {-ts*0.74} Q 0 {-ts*0.64} {ts*0.72} {-ts*0.74} L{ts*0.68} {-ts*0.65} Q 0 {-ts*0.56} {-ts*0.68} {-ts*0.65} Z" fill="{torii}"/>
  </g>
  {lantern_glow}
</svg>"""
    img = render_svg(svg, w, h)
    img = add_bloom(img, m * 0.012, 0.22 if mode == "light" else 0.28)
    petal_col = (255, 206, 220) if mode == "light" else (216, 178, 255)
    img = sakura_petals(img, 36, rng, petal_col, (110, 195))
    save_jpg(img, out)


# ---------------------------------------------------------------------------
# 2. Anime Street / Power Lines & Railway Crossing
# ---------------------------------------------------------------------------
def make_street(w: int, h: int, out: Path, mode: str) -> None:
    rng = random.Random(SEED + 2)
    m = min(w, h)

    if mode == "light":
        sky0, sky1, sky2 = "#4a7ec7", "#d9929c", "#fde1b4"
        c_lit, c_mid, c_sh = "#fff3e6", "#f2c6c2", "#c89bb0"
        sil = "#232236"
        wire = "#2d2c42"
        sun = f'<circle cx="{w*0.66}" cy="{h*0.48}" r="{m*0.08}" fill="#fff7e2" opacity="0.92"/>'
        lamp = ""
    else:
        sky0, sky1, sky2 = "#0a0e1a", "#17233b", "#2a3e59"
        c_lit, c_mid, c_sh = "#34496b", "#24344f", "#172236"
        sil = "#0c101a"
        wire = "#182133"
        sun = f'<circle cx="{w*0.66}" cy="{h*0.30}" r="{m*0.055}" fill="#e6eef8" opacity="0.88"/>'
        lamp = (
            f'<circle cx="{w*0.30}" cy="{h*0.69}" r="{m*0.032}" fill="#ff9e64" opacity="0.35"/>'
            f'<circle cx="{w*0.30}" cy="{h*0.69}" r="{m*0.008}" fill="#ffd7a8"/>'
            f'<circle cx="{w*0.74}" cy="{h*0.70}" r="{m*0.025}" fill="#7dcfff" opacity="0.32"/>'
            f'<circle cx="{w*0.74}" cy="{h*0.70}" r="{m*0.007}" fill="#c0ecff"/>'
        )

    clouds = cloud_svg(w * 0.28, h * 0.36, m / 950, c_lit, c_mid, c_sh)

    # Utility poles & catenary power lines
    p1x, p2x = w * 0.19, w * 0.84
    wires = []
    for dy in (0.20, 0.25, 0.31):
        y1, y2 = h * dy, h * (dy + 0.06)
        sag = m * 0.055
        wires.append(f'<path d="M0 {y1 - m*0.02} Q {p1x*0.5} {y1 + sag*0.6} {p1x} {y1}" fill="none" stroke="{wire}" stroke-width="{max(2, m*0.0018)}"/>')
        wires.append(f'<path d="M{p1x} {y1} Q {(p1x+p2x)*0.5} {(y1+y2)*0.5 + sag} {p2x} {y2}" fill="none" stroke="{wire}" stroke-width="{max(2, m*0.0018)}"/>')
        wires.append(f'<path d="M{p2x} {y2} Q {(p2x+w)*0.5} {y2 + sag*0.4} {w} {y2 - m*0.01}" fill="none" stroke="{wire}" stroke-width="{max(2, m*0.0018)}"/>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{sky0}"/>
      <stop offset="55%" stop-color="{sky1}"/>
      <stop offset="100%" stop-color="{sky2}"/>
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h}" fill="url(#sky)"/>
  {sun}
  {clouds}
  <!-- Distant skyline silhouette -->
  <path d="M0 {h*0.76} L{w*0.08} {h*0.76} L{w*0.08} {h*0.69} L{w*0.16} {h*0.69} L{w*0.16} {h*0.74}
           L{w*0.28} {h*0.74} L{w*0.28} {h*0.67} L{w*0.36} {h*0.67} L{w*0.36} {h*0.75}
           L{w*0.56} {h*0.75} L{w*0.56} {h*0.71} L{w*0.66} {h*0.71} L{w*0.66} {h*0.75}
           L{w*0.80} {h*0.75} L{w*0.80} {h*0.68} L{w*0.91} {h*0.68} L{w*0.91} {h*0.76} L{w} {h*0.76}
           L{w} {h} L0 {h} Z" fill="{sil}" opacity="0.72"/>
  <!-- Foreground road / railway embankment -->
  <rect y="{h*0.78}" width="{w}" height="{h*0.22}" fill="{sil}"/>
  <!-- Utility poles -->
  <rect x="{p1x - m*0.008}" y="{h*0.16}" width="{m*0.016}" height="{h*0.84}" fill="{sil}"/>
  <rect x="{p1x - m*0.06}" y="{h*0.20}" width="{m*0.12}" height="{m*0.01}" fill="{sil}"/>
  <rect x="{p1x - m*0.05}" y="{h*0.25}" width="{m*0.10}" height="{m*0.009}" fill="{sil}"/>
  <rect x="{p2x - m*0.007}" y="{h*0.22}" width="{m*0.014}" height="{h*0.78}" fill="{sil}"/>
  <rect x="{p2x - m*0.05}" y="{h*0.26}" width="{m*0.10}" height="{m*0.009}" fill="{sil}"/>
  <rect x="{p2x - m*0.04}" y="{h*0.31}" width="{m*0.08}" height="{m*0.008}" fill="{sil}"/>
  {''.join(wires)}
  {lamp}
</svg>"""
    img = render_svg(svg, w, h)
    img = add_bloom(img, m * 0.014, 0.24)
    save_jpg(img, out)


# ---------------------------------------------------------------------------
# 3. Anime Sakura & Mt. Fuji (Day & Yozakura)
# ---------------------------------------------------------------------------
def make_sakura(w: int, h: int, out: Path, mode: str) -> None:
    rng = random.Random(SEED + 3)
    m = min(w, h)

    if mode == "light":
        sky0, sky1, sky2 = "#88c4ea", "#cde6f5", "#fce7ec"
        fuji, snow = "#7f8fb0", "#f7f9fc"
        hill = "#5e6d85"
        branch = "#3b2c35"
        blossom1, blossom2 = "#f7a8c4", "#ffd1e1"
        moon = ""
    else:
        sky0, sky1, sky2 = "#0e1224", "#1d2240", "#3a294d"
        fuji, snow = "#1c223b", "#8a99bd"
        hill = "#121629"
        branch = "#140e16"
        blossom1, blossom2 = "#b85d8e", "#f09bc6"
        moon = f'<circle cx="{w*0.62}" cy="{h*0.30}" r="{m*0.085}" fill="#fff6e0" opacity="0.93"/>'

    # Framing blossom clusters on upper-left and upper-right
    clusters = []
    for cx, cy, r in (
        (w * 0.06, h * 0.10, m * 0.12), (w * 0.16, h * 0.14, m * 0.10),
        (w * 0.25, h * 0.08, m * 0.09), (w * 0.10, h * 0.24, m * 0.08),
        (w * 0.92, h * 0.09, m * 0.11), (w * 0.82, h * 0.14, m * 0.09),
    ):
        clusters.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{blossom1}" opacity="0.9"/>')
        clusters.append(f'<circle cx="{cx - r*0.18}" cy="{cy - r*0.15}" r="{r*0.72}" fill="{blossom2}" opacity="0.88"/>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{sky0}"/>
      <stop offset="60%" stop-color="{sky1}"/>
      <stop offset="100%" stop-color="{sky2}"/>
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h}" fill="url(#sky)"/>
  {moon}
  <!-- Mt. Fuji -->
  <path d="M{w*0.24} {h*0.80} Q {w*0.42} {h*0.62} {w*0.47} {h*0.44} L{w*0.53} {h*0.44} Q {w*0.58} {h*0.62} {w*0.76} {h*0.80} Z" fill="{fuji}"/>
  <path d="M{w*0.47} {h*0.44} L{w*0.53} {h*0.44} Q {w*0.555} {h*0.51} {w*0.58} {h*0.54} L{w*0.54} {h*0.52} L{w*0.50} {h*0.55} L{w*0.46} {h*0.52} L{w*0.42} {h*0.54} Q {w*0.445} {h*0.51} {w*0.47} {h*0.44} Z" fill="{snow}"/>
  <!-- Foreground hills -->
  <path d="M0 {h} L0 {h*0.78} Q {w*0.25} {h*0.72} {w*0.52} {h*0.79} Q {w*0.78} {h*0.84} {w} {h*0.76} L{w} {h} Z" fill="{hill}"/>
  <!-- Sakura branches -->
  <path d="M0 {h*0.22} Q {w*0.16} {h*0.16} {w*0.30} {h*0.07}" fill="none" stroke="{branch}" stroke-width="{m*0.02}" stroke-linecap="round"/>
  <path d="M{w} {h*0.18} Q {w*0.86} {h*0.14} {w*0.76} {h*0.09}" fill="none" stroke="{branch}" stroke-width="{m*0.016}" stroke-linecap="round"/>
  {''.join(clusters)}
</svg>"""
    img = render_svg(svg, w, h)
    img = add_bloom(img, m * 0.012, 0.20)
    petal_col = (255, 220, 232) if mode == "light" else (245, 178, 218)
    img = sakura_petals(img, 55, rng, petal_col, (125, 215))
    save_jpg(img, out)


GENERATORS = {
    "shrine": make_shrine,
    "street": make_street,
    "sakura": make_sakura,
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
