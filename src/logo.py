"""Turn the logo SVG into 2D polygons (millimetres, centred on the ring).

The SVG contains paths (ring + monogram) and two lines of Arial text.  The text
is converted to outlines with Liberation Sans, which has the same metrics as
Arial, and is laid out with HarfBuzz so the kerning matches the original file.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import svgelements as se
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely.geometry.polygon import orient

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]

# Ring of the logo in SVG user units (from the circle path in the file)
RING_CENTER = (283.058, 283.554)
RING_OUTER_R = 255.172

# Text runs exactly as placed in the SVG (inside the group translate)
TEXT_GROUP_OFFSET = (129.591, -9.61164)
TEXT_FONT_SIZE = 40.0
TEXT_RUNS = [
    ("Fotografie | Kunstdruck", -54.315, 393.524),
    ("www.sebastiangrau.de", -49.139, 434.832),
]


def _sample_segment(seg, tol=0.25):
    if isinstance(seg, (se.Move, se.Close)):
        return []
    if isinstance(seg, se.Line):
        return [complex(seg.end)]
    length = seg.length(error=1e-3)
    n = max(4, int(math.ceil(length / tol)))
    pts = seg.npoint(np.linspace(0, 1, n + 1)[1:])
    return [complex(p[0], p[1]) for p in pts]


def _path_to_polys(path: se.Path, tol=0.25):
    """Return list of closed point rings for every subpath."""
    rings = []
    for sub in path.as_subpaths():
        sub = se.Path(sub)
        pts = []
        for seg in sub:
            if isinstance(seg, se.Move):
                pts.append(complex(seg.end))
                continue
            pts.extend(_sample_segment(seg, tol))
        if len(pts) >= 3:
            rings.append(np.array([[p.real, p.imag] for p in pts]))
    return rings


def _rings_to_geom(rings):
    """Combine rings with the even-odd rule."""
    geom = None
    for r in rings:
        poly = Polygon(r).buffer(0)
        if poly.is_empty:
            continue
        geom = poly if geom is None else geom.symmetric_difference(poly)
    return geom


def _find_font():
    for f in FONT_CANDIDATES:
        if Path(f).exists():
            return f
    raise FileNotFoundError("Liberation Sans / Arial not found")


def _text_geom(tol=0.25):
    import uharfbuzz as hb
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen

    font_path = _find_font()
    blob = hb.Blob.from_file_path(font_path)
    face = hb.Face(blob)
    font = hb.Font(face)
    upm = face.upem
    tt = TTFont(font_path)
    glyph_set = tt.getGlyphSet()
    order = tt.getGlyphOrder()
    scale = TEXT_FONT_SIZE / upm
    gx0, gy0 = TEXT_GROUP_OFFSET

    geoms = []
    for text, x0, y0 in TEXT_RUNS:
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(font, buf, {"kern": True, "liga": False})
        pen_x = 0.0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            gname = order[info.codepoint]
            sp = SVGPathPen(glyph_set)
            glyph_set[gname].draw(sp)
            d = sp.getCommands()
            if d:
                p = se.Path(d)
                # font units (y up) -> SVG user units (y down)
                ox = gx0 + x0 + (pen_x + pos.x_offset) * scale
                oy = gy0 + y0
                m = se.Matrix(scale, 0, 0, -scale, ox, oy)
                p = p * m
                p.reify()
                g = _rings_to_geom(_path_to_polys(p, tol))
                if g is not None and not g.is_empty:
                    geoms.append(g)
            pen_x += pos.x_advance
    return unary_union(geoms)


@dataclass
class Logo:
    graphics: MultiPolygon  # ring + monogram (mm, y up, centred)
    text: MultiPolygon      # text lines (mm, y up, centred)

    def combined(self, text_boost=0.0, include_text=True):
        parts = [self.graphics]
        if include_text and not self.text.is_empty:
            t = self.text
            if text_boost:
                t = t.buffer(text_boost, join_style=1, quad_segs=6)
            parts.append(t)
        g = unary_union(parts)
        return g


def _to_mm(geom, diameter):
    from shapely.affinity import affine_transform
    s = (diameter / 2.0) / RING_OUTER_R
    cx, cy = RING_CENTER
    # x' = s*(x-cx), y' = -s*(y-cy)  (flip to y up)
    return affine_transform(geom, [s, 0, 0, -s, -s * cx, s * cy])


def load_logo(svg_file: str | Path, diameter: float, tol=0.6) -> Logo:
    svg = se.SVG.parse(str(svg_file))
    geoms = []
    for e in svg.elements():
        if isinstance(e, se.Path):
            e.reify()
            g = _rings_to_geom(_path_to_polys(e, tol))
            if g is not None and not g.is_empty:
                geoms.append(g)
    graphics = unary_union(geoms)
    text = _text_geom(tol)
    simp = 0.008  # mm
    return Logo(_to_mm(graphics, diameter).buffer(0).simplify(simp),
                _to_mm(text, diameter).buffer(0).simplify(simp))


def geom_to_contours(geom):
    """Shapely (Multi)Polygon -> list of Nx2 arrays (CCW outer, CW holes)."""
    if geom.is_empty:
        return []
    polys = list(geom.geoms) if hasattr(geom, "geoms") else [geom]
    out = []
    for p in polys:
        if p.geom_type != "Polygon" or p.is_empty:
            continue
        p = orient(p, sign=1.0)
        out.append(np.asarray(p.exterior.coords)[:-1])
        for h in p.interiors:
            out.append(np.asarray(h.coords)[:-1])
    return out
