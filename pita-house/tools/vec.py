"""Text-to-outline helper for the Pita House identity drafts.

Shapes text with HarfBuzz (real kerning) from a variable font instance and
returns SVG path data, so every logo file is pure vector geometry with no
font dependency. Fonts are OFL (SIL Open Font License) from google/fonts.
"""
from functools import lru_cache
import os

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont, OverlapMode
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
import io

FONT_DIR = os.environ.get("PH_FONTS", "/tmp/claude-0/s/033693011585/scratchpad/fonts")
FONTS = {
    "archivo": "Archivo[wdth,wght].ttf",
    "fraunces": "Fraunces[SOFT,WONK,opsz,wght].ttf",
    "bricolage": "BricolageGrotesque[opsz,wdth,wght].ttf",
    "instrument": "InstrumentSans[wdth,wght].ttf",
    "gabarito": "Gabarito[wght].ttf",
    "youngserif": "YoungSerif-Regular.ttf",
}


@lru_cache(maxsize=None)
def instance(name, axes_items):
    axes = dict(axes_items)
    f = TTFont(os.path.join(FONT_DIR, FONTS[name]))
    inst = instantiateVariableFont(f, axes, overlap=OverlapMode.REMOVE) if "fvar" in f else f
    buf = io.BytesIO()
    inst.save(buf)
    data = buf.getvalue()
    return TTFont(io.BytesIO(data)), data


def outline(text, font, axes, size, tracking=0.0, x=0.0, y=0.0, features=None):
    """Return (path_d, advance_width, (xmin, ymin, xmax, ymax)) in SVG coords.

    y is the baseline. tracking is in em units (0.01 = 1%).
    """
    tt, data = instance(font, tuple(sorted(axes.items())))
    upem = tt["head"].unitsPerEm
    scale = size / upem
    face = hb.Face(data)
    hbfont = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, features or {"kern": True, "liga": True})
    gs = tt.getGlyphSet()
    order = tt.getGlyphOrder()
    pen = SVGPathPen(gs)
    bpen = BoundsPen(gs)
    cx = 0.0
    n = len(buf.glyph_infos)
    for i, (info, pos) in enumerate(zip(buf.glyph_infos, buf.glyph_positions)):
        gname = order[info.codepoint]
        # font units -> svg: flip y
        t = (scale, 0, 0, -scale, x + (cx + pos.x_offset) * scale, y - pos.y_offset * scale)
        gs[gname].draw(TransformPen(pen, t))
        gs[gname].draw(TransformPen(bpen, t))
        cx += pos.x_advance
        if i < n - 1:
            cx += tracking * upem
    return pen.getCommands(), cx * scale, bpen.bounds


def fit(text, font, axes, width, tracking=0.0):
    """Font size that makes the ink width of text equal to width."""
    _, _, b = outline(text, font, axes, 1000, tracking)
    return 1000 * width / (b[2] - b[0])


def svg(w, h, body, bg=None, title=""):
    bgr = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    t = f"<title>{title}</title>" if title else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} {h:.1f}" '
            f'width="{w:.0f}" height="{h:.0f}">{t}{bgr}{body}</svg>\n')
