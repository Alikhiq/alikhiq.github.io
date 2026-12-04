"""Boolean path helpers (skia-pathops) so knock-outs are real geometry."""
import pathops
from fontTools.svgLib.path import parse_path
from fontTools.pens.svgPathPen import SVGPathPen


def P(d):
    p = pathops.Path()
    parse_path(d, p.getPen())
    return p


def D(path):
    pen = SVGPathPen(None)
    path.draw(pen)
    return pen.getCommands()


def op(a, b, kind):
    return pathops.op(a if isinstance(a, pathops.Path) else P(a),
                      b if isinstance(b, pathops.Path) else P(b), kind)


def diff(a, b):
    return op(a, b, pathops.PathOp.DIFFERENCE)


def union(*ps):
    out = ps[0] if isinstance(ps[0], pathops.Path) else P(ps[0])
    for p in ps[1:]:
        out = op(out, p, pathops.PathOp.UNION)
    return out


def rrect(x, y, w, h, r):
    return (f"M{x+r},{y} H{x+w-r} A{r},{r} 0 0 1 {x+w},{y+r} V{y+h-r} "
            f"A{r},{r} 0 0 1 {x+w-r},{y+h} H{x+r} A{r},{r} 0 0 1 {x},{y+h-r} "
            f"V{y+r} A{r},{r} 0 0 1 {x+r},{y} Z")


def circle(cx, cy, r):
    return (f"M{cx-r},{cy} A{r},{r} 0 1 0 {cx+r},{cy} A{r},{r} 0 1 0 {cx-r},{cy} Z")


def translate(d, dx, dy, s=1.0):
    """Translate/scale path data by re-drawing it through a transform pen."""
    from fontTools.pens.transformPen import TransformPen
    pen = SVGPathPen(None)
    parse_path(d, TransformPen(pen, (s, 0, 0, s, dx, dy)))
    return pen.getCommands()


def bounds(d):
    from fontTools.pens.boundsPen import BoundsPen
    bp = BoundsPen(None)
    parse_path(d, bp)
    return bp.bounds
