"""Generate assets/banner.svg. Text becomes outlines because GitHub does not load web fonts.

uv run --with fonttools --with brotli assets/build_banner.py <fonts-dir>
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS = Path(sys.argv[1])
CONDENSED = TTFont(FONTS / "barlow-condensed-700.woff2")
SANS = TTFont(FONTS / "barlow-500.woff2")
MONO = TTFont(FONTS / "ibm-plex-mono-500.woff2")

RED, GREEN, TEXT, MUTED, LINE = "#ff3b30", "#2ee56b", "#e9edf2", "#8c97a6", "#242c37"
SMPTE = ["#c0c0c0", "#c0c000", "#00c0c0", "#00c000", "#c000c0", "#c00000", "#0000c0"]
CYCLE_SECONDS = 16


def text(font: TTFont, x: float, y: float, size: float, fill: str, value: str, spacing: float = 0) -> str:
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    scale = size / font["head"].unitsPerEm
    pen = SVGPathPen(glyphs, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
    for char in value:
        glyph = glyphs[cmap[ord(char)]]
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += glyph.width * scale + spacing
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def bars() -> str:
    return "".join(f'<rect x="{24 + i * 33}" y="24" width="33" height="62" fill="{c}" opacity=".8"/>' for i, c in enumerate(SMPTE))


def waveform() -> str:
    heights = [14, 30, 48, 26, 58, 40, 66, 34, 52, 22, 44, 60, 30, 46, 18, 34, 12]
    return "".join(
        f'<rect class="w" style="animation-delay:-{i * .37 % 1.6:.2f}s" x="{26 + i * 13.6:.1f}" y="{56 - h / 2}" width="6" height="{h}" rx="3" fill="{GREEN}" opacity=".75"/>'
        for i, h in enumerate(heights))


def buttons() -> str:
    lit = {2: RED, 7: GREEN, 11: "#4078ff"}
    return "".join(
        f'<rect x="{51 + i % 6 * 26}" y="{18 + i // 6 * 26}" width="20" height="20" rx="4" fill="{lit.get(i, "#2b3542")}"/>'
        for i in range(18))


def code() -> str:
    rows = [(0, 62, RED), (18, 104, MUTED), (18, 78, GREEN), (36, 92, MUTED), (0, 30, RED)]
    return "".join(f'<rect x="{50 + x}" y="{21 + i * 15}" width="{w}" height="7" rx="3.5" fill="{c}" opacity=".8"/>' for i, (x, w, c) in enumerate(rows))


def tile(index: int, label: str, art: str) -> str:
    x, y = 660 + index % 2 * 291, 44 + index // 2 * 150
    pgm_delay = (index - 4) * CYCLE_SECONDS / 4
    pvw_delay = (index - 5) * CYCLE_SECONDS / 4
    frame = '<rect width="279" height="138" rx="4" fill="none" stroke-width="4"'
    return (f'<g transform="translate({x} {y})"><rect width="279" height="138" rx="4" fill="#11151b" stroke="{LINE}"/>{art}'
            f'{text(MONO, 16, 124, 17, TEXT, label, 1.2)}'
            f'<g class="t p{index}" style="animation-delay:{pvw_delay}s">{frame} stroke="{GREEN}"/>{text(MONO, 226, 124, 17, GREEN, "PVW", 1)}</g>'
            f'<g class="t g{index}" style="animation-delay:{pgm_delay}s">{frame} stroke="{RED}"/>{text(MONO, 226, 124, 17, RED, "PGM", 1)}</g></g>')


tiles = "".join(tile(i, label, art) for i, (label, art) in enumerate(
    [("1 VIDEO", bars()), ("2 AUDIO", waveform()), ("3 CONTROL", buttons()), ("4 CODE", code())]))
strip = "".join(f'<rect x="{i * 1280 / 7:.1f}" width="{1280 / 7 + 1:.1f}" height="7" fill="{c}"/>' for i, c in enumerate(SMPTE))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 370" role="img" aria-labelledby="t">
<title id="t">Otis, Broadcast Engineer. Live broadcast engineering, built for zero downtime. São Paulo, Brazil.</title>
<style>
.t{{opacity:0;animation:tally {CYCLE_SECONDS}s step-end infinite}}
.w{{transform-box:fill-box;transform-origin:center;animation:level 1.6s ease-in-out infinite alternate}}
.air{{animation:air 2s ease-in-out infinite alternate}}
@keyframes tally{{0%{{opacity:1}}25%,100%{{opacity:0}}}}
@keyframes level{{from{{transform:scaleY(.45)}}to{{transform:scaleY(1)}}}}
@keyframes air{{from{{opacity:1}}to{{opacity:.35}}}}
@media (prefers-reduced-motion:reduce){{.t,.w,.air{{animation:none}}.g0,.p1{{opacity:1}}}}
</style>
<clipPath id="c"><rect width="1280" height="370" rx="10"/></clipPath>
<g clip-path="url(#c)"><rect width="1280" height="370" fill="#0b0e12"/>{strip}
<circle class="air" cx="63" cy="68" r="8" fill="{RED}"/>{text(MONO, 84, 75, 20, RED, "ON AIR", 3)}
{text(CONDENSED, 50, 206, 150, TEXT, "OTIS", 6)}
{text(CONDENSED, 54, 258, 44, TEXT, "Broadcast Engineer", .5)}
{text(SANS, 54, 298, 25, MUTED, "Live broadcast engineering, built for zero downtime.")}
{text(MONO, 54, 334, 18, MUTED, "São Paulo, Brazil", .5)}
{tiles}</g></svg>
'''
Path(__file__).with_name("banner.svg").write_text(svg, encoding="utf-8")
