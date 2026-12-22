"""Guilloché patterns drawn with math, like the engraved line-work on banknotes and passports.

Security printers use these interlaced curves because they are hard to forge. CryptoShield uses
them as its visual signature. Everything is generated here as plain SVG; no image files.
"""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

BRASS = "#C9A35B"
BRASS_SOFT = "#8E7443"
INK_LINE = "#3A5072"


STATIC = Path(__file__).resolve().parents[1] / "static"
URL = "app/static/"  # Streamlit static serving (server.enableStaticServing = true)


def _path(points: list[tuple[float, float]]) -> str:
    head, *rest = points
    return f"M{head[0]:.1f},{head[1]:.1f}" + "".join(f"L{x:.1f},{y:.1f}" for x, y in rest) + "Z"


def _ring(cx: float, cy: float, steps: int, radius) -> str:
    pts = []
    for i in range(steps):
        th = 2 * math.pi * i / steps
        r = radius(th)
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
    return _path(pts)


def rosette_svg(size: int = 360) -> str:
    """Banknote-style rosette with a padlock seal in the centre. Used once, on the dashboard.

    Each layer is a family of closed polar curves r(θ) whose phase shifts a little per copy;
    overlapping copies weave into the rope pattern seen on security print.
    """
    c = size / 2
    k = size / 360
    layers = []
    n = 18  # outer rope: 18 lobes, 16 interlaced strands
    for i in range(16):
        ph = 2 * math.pi * i / 16
        layers.append((_ring(c, c, 1080, lambda t, ph=ph: k * (150 + 16 * math.sin(n * t + ph))),
                       INK_LINE, 0.6, 0.95))
    for i in range(10):  # brass lattice ring
        ph = 2 * math.pi * i / 10
        layers.append((_ring(c, c, 1080, lambda t, ph=ph: k * (104 + 20 * math.sin(12 * t + ph)
                                                                + 6 * math.sin(36 * t - ph))),
                       BRASS, 0.7, 0.8))
    for i in range(8):  # inner petals
        ph = 2 * math.pi * i / 8 / 8
        layers.append((_ring(c, c, 720, lambda t, ph=ph: k * (40 + 26 * abs(math.sin(4 * t + ph)))),
                       BRASS_SOFT, 0.6, 0.9))
    paths = "".join(
        f'<path class="cs-ros-line" d="{d}" fill="none" stroke="{col}" '
        f'stroke-width="{w}" stroke-opacity="{o}"/>'
        for d, col, w, o in layers
    )
    lock = (
        f'<g transform="translate({c - 22 * k:.1f},{c - 26 * k:.1f}) scale({k:.3f})">'
        f'<circle cx="22" cy="26" r="31" fill="#0F1B2D" stroke="{BRASS}" stroke-width="1.5"/>'
        f'<path d="M12 24 V17 a10 10 0 0 1 20 0 V24" fill="none" stroke="{BRASS}" stroke-width="3"/>'
        f'<rect x="8" y="24" width="28" height="21" rx="3" fill="{BRASS}"/>'
        f'<circle cx="22" cy="33" r="3" fill="#0F1B2D"/><rect x="20.8" y="34" width="2.4" height="6" fill="#0F1B2D"/>'
        f"</g>"
    )
    return f'<svg viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg">{paths}{lock}</svg>'


def band_svg(width: int = 1200, height: int = 40, lines: int = 12) -> str:
    """Horizontal guilloché rope: phase-shifted waves that weave together. Each page's top rule."""
    paths = []
    mid = height / 2
    for i in range(lines):
        ph = 2 * math.pi * i / lines
        pts = []
        for x in range(0, width + 1, 3):
            t = x / width * 2 * math.pi
            y = mid + height * 0.4 * math.sin(24 * t + ph) * (0.75 + 0.25 * math.cos(3 * t))
            pts.append(f"{x},{y:.1f}")
        col, op = (BRASS, 0.75) if i % 4 == 0 else (INK_LINE, 0.9)
        paths.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" '
                     f'stroke-width="0.6" stroke-opacity="{op}" vector-effect="non-scaling-stroke"/>')
    return (f'<svg viewBox="0 0 {width} {height}" preserveAspectRatio="none" '
            f'xmlns="http://www.w3.org/2000/svg">{"".join(paths)}</svg>')


@lru_cache(maxsize=1)
def ensure_assets() -> None:
    """Write the SVGs into static/ once. st.html strips inline <svg>, and a cached file is lighter anyway."""
    STATIC.mkdir(exist_ok=True)
    for name, make in (("rosette.svg", rosette_svg), ("band.svg", band_svg)):
        f = STATIC / name
        if not f.exists():
            f.write_text(make(), encoding="utf-8")


def rosette() -> str:
    ensure_assets()
    return f'<img class="cs-rosette" src="{URL}rosette.svg" alt="Guilloché seal with a padlock">'


def band() -> str:
    ensure_assets()
    return f'<img class="cs-band" src="{URL}band.svg" alt="">'


if __name__ == "__main__":  # python -m ui.guilloche  -> regenerate the files
    for n in ("rosette.svg", "band.svg"):
        (STATIC / n).unlink(missing_ok=True)
    ensure_assets.cache_clear()
    ensure_assets()
    print("Wrote", STATIC / "rosette.svg", "and", STATIC / "band.svg")
