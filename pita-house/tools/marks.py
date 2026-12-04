"""Round 1 (revision 2) marks: three picture marks, no letters, no initials."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from geo import P, D, diff, union, isect, rrect, circle, ellipse, poly, rotate, arc_band, translate  # noqa: E402


def qcurve(x0, x1, y, sag, n=40):
    """Points on a smile curve from x0 to x1 at height y, dipping by sag at the middle."""
    return [(x0 + (x1 - x0) * i / n, y + sag * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]


def stack():
    """A · Stack: the vertical shawarma spit as a carved tower."""
    cx, y0, y1 = 90.0, 52.0, 222.0
    tw, bw, sag, gap, n = 156.0, 96.0, 9.0, 7.5, 5

    def half(y):
        return (tw + (bw - tw) * (y - y0) / (y1 - y0)) / 2

    top = [(cx - half(y0) + (2 * half(y0)) * i / 40, y0 - 20 * (1 - (2 * i / 40 - 1) ** 2)) for i in range(41)]
    bot = list(reversed(qcurve(cx - half(y1), cx + half(y1), y1, sag)))
    body = P(poly(top + bot))
    for i in range(1, n):
        y = y0 + (y1 - y0) * i / n
        band = qcurve(-20, 200, y - gap / 2, sag) + list(reversed(qcurve(-20, 200, y + gap / 2, sag)))
        body = diff(body, P(poly(band)))
    # carved face: a lighter strip down the right side where the knife has been
    inset, cgap = 30.0, 6.0
    side = [(cx + half(y0) - inset, y0 - 40), (cx + half(y0) + 20, y0 - 40),
            (cx + half(y1) + 20, y1 + 40), (cx + half(y1) - inset, y1 + 40)]
    gapz = [(cx + half(y0) - inset - cgap, y0 - 40), (cx + half(y0) - inset, y0 - 40),
            (cx + half(y1) - inset, y1 + 40), (cx + half(y1) - inset - cgap, y1 + 40)]
    carve = isect(body, P(poly(side)))
    meat = diff(diff(body, P(poly(side))), P(poly(gapz)))
    rod = union(rrect(cx - 5.5, 6, 11, 240, 5.5), circle(cx, 13, 11),
                rrect(cx - 60, 240, 120, 14, 7))
    rod = diff(rod, union(meat, carve))
    # keep the rod visible only above, below and in the grooves
    return [("meat", D(meat)), ("carve", D(carve)), ("rod", D(rod))], 180.0, 256.0


def spiral_groove(cx, cy, r0, r1, turns, w, a0=0.0, n=220):
    out, inn = [], []
    for i in range(n + 1):
        t = i / n
        a = math.radians(a0) + turns * 2 * math.pi * t
        r = r0 + (r1 - r0) * t
        out.append((cx + (r + w / 2) * math.cos(a), cy + (r + w / 2) * math.sin(a)))
        inn.append((cx + (r - w / 2) * math.cos(a), cy + (r - w / 2) * math.sin(a)))
    p = P(poly(out + inn[::-1]))
    for (r, t) in ((r0, 0), (r1, 1)):
        a = math.radians(a0) + turns * 2 * math.pi * t
        p = union(p, circle(cx + r * math.cos(a), cy + r * math.sin(a), w / 2))
    return p


def sector(cx, cy, r0, r1, a0, a1, n=24):
    pts = [(cx + r1 * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            cy + r1 * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    pts += [(cx + r0 * math.cos(math.radians((a0 + a1) / 2)), cy + r0 * math.sin(math.radians((a0 + a1) / 2)))]
    return P(poly(pts))


def plate():
    """B · Full Plate: the plate from above, hummus swirl, shawarma, pita wedges over the rim."""
    c, off = 100.0, 14.0   # offset so wedges can break the rim
    cx = cy = c + off
    rim = diff(P(circle(cx, cy, 100)), P(circle(cx, cy, 86)))
    hx, hy, hr = cx + 17, cy + 8, 50.0
    hummus = diff(P(circle(hx, hy, hr)), spiral_groove(hx, hy, 15, 38, 1.6, 7.5, a0=200))
    pool = P(circle(hx, hy, 8.5))
    hummus = diff(hummus, P(circle(hx, hy, 15 - 7.5 / 2 + 0.01))) if False else hummus
    strips = union(arc_band(cx, cy, 71, 10.5, 100, 172), arc_band(cx, cy, 55, 10.5, 112, 176))
    strips = diff(strips, P(circle(hx, hy, hr + 7)))
    w1 = sector(cx, cy, 34, 114, 196, 226)
    w2 = sector(cx, cy, 30, 110, 233, 263)
    wedges = diff(union(w1, w2), P(circle(hx, hy, hr + 7)))
    g1 = sector(cx, cy, 20, 130, 190, 232)
    g2 = sector(cx, cy, 20, 130, 227, 269)
    rim = diff(rim, union(g1, g2))
    S = 2 * (c + off)
    return [("rim", D(rim)), ("hummus", D(hummus)), ("strips", D(strips)), ("wedges", D(wedges))], S, S


def wrap():
    """C · Wrapped: the handheld shawarma wrap in its paper."""
    w, h = 104.0, 236.0
    cap = P(rrect(0, 30, w, h - 30, w / 2))
    # paper: lower part, diagonal top edge
    paper_zone = P(poly([(-10, 120), (w + 10, 150), (w + 10, h + 10), (-10, h + 10)]))
    gap_zone = P(poly([(-10, 111), (w + 10, 141), (w + 10, 150), (-10, 120)]))
    paper = isect(cap, paper_zone)
    fold = P(poly([(-10, 163), (w * 0.62, 141), (w * 0.66, 148), (-10, 171)]))
    paper = diff(paper, fold)
    bread = diff(diff(cap, paper_zone), gap_zone)
    bread = diff(bread, P(poly([(-10, 0), (w + 10, 0), (w + 10, 62), (-10, 62)])))
    # filling: leafy crown above the bread
    crown = union(circle(22, 40, 22), circle(54, 26, 26), circle(84, 42, 20))
    crown = diff(crown, P(poly([(-10, 56), (w + 10, 56), (w + 10, 300), (-10, 300)])))
    pickle = P(rotate(rrect(60, -6, 15, 60, 7.5), 16, 67, 30))
    pickle = diff(pickle, P(poly([(-10, 56), (w + 10, 56), (w + 10, 300), (-10, 300)])))
    crown = diff(crown, P(rotate(rrect(55, -12, 25, 80, 12), 16, 67, 30)))
    parts = [("paper", D(paper)), ("bread", D(bread)), ("crown", D(crown)), ("pickle", D(pickle))]
    ang, pcx, pcy = 24, w / 2, h / 2
    parts = [(r, rotate(d, ang, pcx, pcy)) for r, d in parts]
    from geo import bounds
    bs = [bounds(d) for _, d in parts]
    x0, y0 = min(b[0] for b in bs), min(b[1] for b in bs)
    x1, y1 = max(b[2] for b in bs), max(b[3] for b in bs)
    parts = [(r, translate(d, -x0, -y0)) for r, d in parts]
    return parts, x1 - x0, y1 - y0


if __name__ == "__main__":
    cols = {"meat": "#E4572E", "carve": "#F2B43C", "rod": "#1B1714",
            "rim": "#2B1F1A", "hummus": "#D9A44A", "strips": "#B8432C", "wedges": "#2B1F1A",
            "paper": "#18151A", "bread": "#E9B45A", "crown": "#5B7A2E", "pickle": "#E04A7A"}
    x, body = 40, ""
    for fn in (stack, plate, wrap):
        parts, w, h = fn()
        s = 300 / max(w, h)
        for scheme, oy in (("c", 40), ("k", 400)):
            for r, d in parts:
                body += f'<path fill="{cols[r] if scheme=="c" else "#000"}" d="{translate(d, x + (300-w*s)/2, oy + (300-h*s)/2, s)}"/>'
        for j, px in enumerate((96, 48, 28)):
            s2 = px / max(w, h)
            for r, d in parts:
                body += f'<path fill="{cols[r]}" d="{translate(d, x + j*110, 740, s2)}"/>'
        x += 360
    open("build/marks.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 860" width="1120" height="860"><rect width="1120" height="860" fill="#F4E9D8"/>{body}</svg>')
