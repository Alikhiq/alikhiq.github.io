"""Pita House · North High — round 1 identity drafts (three directions).

Builds every logo as outlined vector paths (no live fonts) and writes:
  logos/<slug>/<slug>-{primary,stacked,mark,wordmark}-{color,one-color,reversed}.svg
Run:  python3 tools/logos.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from vec import outline, fit, svg  # noqa: E402
from geo import P, D, diff, union, rrect, circle, translate, bounds  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "logos")
DESCRIPTOR = "SHAWARMA · GYROS · FALAFEL · BOWLS"


def text_d(text, font, axes, size, tracking=0.0):
    d, adv, b = outline(text, font, axes, size, tracking)
    # normalise so ink box starts at 0,0
    return translate(d, -b[0], -b[1]), b[2] - b[0], b[3] - b[1]


def place(d, x, y, s=1.0):
    return translate(d, x, y, s)


# ---------------------------------------------------------------- directions
class Direction:
    slug = name = ""
    colors = {}

    # each returns (path_d, w, h) in its own 0,0 space
    def mark(self):
        raise NotImplementedError

    def mark_parts(self):
        """List of (role, d) for colour versions. Default: one part."""
        d, w, h = self.mark()
        return [("mark", d)], w, h

    def wordmark(self):
        raise NotImplementedError

    def stacked_words(self):
        return [self.wordmark()]

    def descriptor(self, width):
        f, axes, tr = self.desc_font
        size = fit(DESCRIPTOR, f, axes, width, tr)
        return text_d(DESCRIPTOR, f, axes, size, tr)


class OrderUp(Direction):
    """A · Order Up — condensed counter caps, ticket mark, saffron + char."""
    slug, name = "a-order-up", "Order Up"
    colors = {"saffron": "#F2B229", "char": "#1C1A17", "tahini": "#F4ECDD", "chili": "#D9472B"}
    role = {"color": {"mark": "char", "word": "char", "desc": "chili", "bg": "tahini"},
            "reversed": {"mark": "saffron", "word": "tahini", "desc": "saffron", "bg": "char"},
            "sign": {"mark": "char", "word": "char", "desc": "char", "bg": "saffron"}}
    W = {"wdth": 62, "wght": 900}
    desc_font = ("archivo", {"wdth": 100, "wght": 700}, 0.16)

    def mark(self):
        w, h, r, n = 200, 150, 16, 15
        body = P(rrect(0, 0, w, h, r))
        notches = union(circle(0, h / 2, n), circle(w, h / 2, n))
        body = diff(body, notches)
        # perforation: a row of small holes 34 units from the right edge
        holes = union(*[circle(w - 40, 22 + i * 21.5, 3.6) for i in range(6) if abs(22 + i * 21.5 - h / 2) > 14])
        body = diff(body, holes)
        d, tw, th = text_d("PH", "archivo", self.W, 100, 0.03)
        s = min(118 / tw, 92 / th)
        tx, ty = 24 + (w - 40 - 14 - 24 - tw * s) / 2, (h - th * s) / 2
        body = diff(body, P(place(d, tx, ty, s)))
        return D(body), w, h

    def wordmark(self):
        return text_d("PITA HOUSE", "archivo", self.W, 100, 0.02)

    def stacked_words(self):
        house, hw, hh = text_d("HOUSE", "archivo", self.W, 100, 0.02)
        size = fit("PITA", "archivo", self.W, hw, 0.05)
        pita, pw, ph = text_d("PITA", "archivo", self.W, size, 0.05)
        return [(pita, pw, ph), (house, hw, hh)]


class RoundDoor(Direction):
    """B · Round Door — a round loaf with an open door; soft serif; sumac + tahini."""
    slug, name = "b-round-door", "Round Door"
    colors = {"sumac": "#7A2130", "tahini": "#F2E7D3", "sesame": "#D6A556", "char": "#241B17", "zaatar": "#5E6B3C"}
    role = {"color": {"mark": "sumac", "word": "sumac", "desc": "char", "bg": "tahini"},
            "reversed": {"mark": "tahini", "word": "tahini", "desc": "sesame", "bg": "sumac"},
            "sign": {"mark": "tahini", "word": "tahini", "desc": "sesame", "bg": "sumac"}}
    W = {"opsz": 144, "wght": 700, "SOFT": 100, "WONK": 0}
    desc_font = ("instrument", {"wdth": 100, "wght": 600}, 0.16)

    def mark(self):
        R, dw, top = 100.0, 76.0, 82.0
        hw = dw / 2
        yi = R + (R * R - hw * hw) ** 0.5
        arch_y = top + hw
        d = (f"M{R+hw},{yi:.3f} A{R},{R} 0 1 0 {R-hw},{yi:.3f} "
             f"L{R-hw},{arch_y} A{hw},{hw} 0 0 1 {R+hw},{arch_y} Z")
        return d, 2 * R, 2 * R

    def wordmark(self):
        return text_d("Pita House", "fraunces", self.W, 100, -0.005)

    def stacked_words(self):
        return [text_d("Pita", "fraunces", self.W, 100, -0.005),
                text_d("House", "fraunces", self.W, 100, -0.005)]


class PinkPickle(Direction):
    """C · Pink Pickle — chunky lowercase, folded-wrap sticker; turnip pink + za'atar."""
    slug, name = "c-pink-pickle", "Pink Pickle"
    colors = {"turnip": "#E0457B", "zaatar": "#4D5A22", "cream": "#FFF2E2", "ink": "#171412", "beet": "#A92D5A"}
    role = {"color": {"mark": "turnip", "flap": "beet", "word": "ink", "desc": "zaatar", "bg": "cream"},
            "reversed": {"mark": "turnip", "flap": "beet", "word": "cream", "desc": "turnip", "bg": "ink"},
            "sign": {"mark": "ink", "flap": "ink", "word": "ink", "desc": "ink", "bg": "turnip"}}
    W = {"opsz": 96, "wdth": 75, "wght": 800}
    desc_font = ("bricolage", {"opsz": 14, "wdth": 100, "wght": 700}, 0.12)
    FOLD, GAP = 62.0, 7.0

    def _shapes(self):
        S, r, f, g = 200.0, 46.0, self.FOLD, self.GAP
        body = P(rrect(0, 0, S, S, r))
        # chamfer the top-right corner (the folded paper corner)
        cut = P(f"M{S-f},-1 L{S+1},-1 L{S+1},{f} Z")
        body = diff(body, cut)
        flap = P(f"M{S-f},{0} L{S-f},{f} L{S},{f} Z")
        # separate flap from body with a clean gap
        gapz = P(f"M{S-f-g},{-1} L{S-f-g},{f+g} L{S+1},{f+g} L{S+1},{f} L{S-f},{f} L{S-f},-1 Z")
        body = diff(body, gapz)
        flap_in = P(f"M{S-f+g*0.2},{g*1.4} L{S-f+g*0.2},{f-g*0.2} L{S-g*1.4},{f-g*0.2} Z")
        d, tw, th = text_d("ph", "bricolage", self.W, 100, -0.02)
        s = min(108 / tw, 100 / th)
        glyph = P(place(d, (S - tw * s) / 2 - 8, S - 36 - th * s, s))
        body = diff(body, glyph)
        return body, flap_in, S

    def mark(self):
        body, flap, S = self._shapes()
        return D(union(body, flap)), S, S

    def mark_parts(self):
        body, flap, S = self._shapes()
        return [("mark", D(body)), ("flap", D(flap))], S, S

    def wordmark(self):
        return text_d("pita house", "bricolage", self.W, 100, -0.02)

    def stacked_words(self):
        return [text_d("pita", "bricolage", self.W, 100, -0.02),
                text_d("house", "bricolage", self.W, 100, -0.02)]


DIRECTIONS = [OrderUp(), RoundDoor(), PinkPickle()]


# ---------------------------------------------------------------- lockups
def fill_for(dirn, scheme, role):
    if scheme == "one-color":
        return "#000000"
    r = dirn.role[scheme]
    return dirn.colors[r.get(role, r["mark"])]


def g_mark(dirn, scheme, x, y, s):
    parts, w, h = dirn.mark_parts()
    return "".join(f'<path fill="{fill_for(dirn, scheme, role)}" d="{place(d, x, y, s)}"/>' for role, d in parts)


def lockup_primary(dirn, scheme, desc=True):
    wd, ww, wh = dirn.wordmark()
    _, mw, mh = dirn.mark()
    pad = wh * 0.6
    mark_h = wh * (1.55 if dirn.slug != "a-order-up" else 1.45)
    ms = mark_h / mh
    gap = wh * 0.55
    x0 = pad + mw * ms + gap
    body = g_mark(dirn, scheme, pad, pad, ms)
    word_y = pad + (mark_h - wh) / 2
    if desc:
        dd, dw, dh = dirn.descriptor(ww)
        block = wh + wh * 0.34 + dh
        word_y = pad + (mark_h - block) / 2
        body += f'<path fill="{fill_for(dirn, scheme, "desc")}" d="{place(dd, x0, word_y + wh + wh * 0.34)}"/>'
    body += f'<path fill="{fill_for(dirn, scheme, "word")}" d="{place(wd, x0, word_y)}"/>'
    W, H = x0 + ww + pad, mark_h + 2 * pad
    return W, H, body


def lockup_stacked(dirn, scheme, desc=True):
    words = dirn.stacked_words()
    _, mw, mh = dirn.mark()
    maxw = max(w for _, w, _ in words)
    cap = words[-1][2]
    pad = cap * 0.7
    mark_h = cap * 1.9
    ms = mark_h / mh
    W = maxw + 2 * pad
    y = pad
    body = g_mark(dirn, scheme, (W - mw * ms) / 2, y, ms)
    y += mark_h + cap * 0.45
    lead = cap * (0.12 if dirn.slug == "a-order-up" else 0.30)
    for d, w, h in words:
        body += f'<path fill="{fill_for(dirn, scheme, "word")}" d="{place(d, (W - w) / 2, y)}"/>'
        y += h + lead
    if desc:
        dd, dw, dh = dirn.descriptor(maxw * 0.98)
        y += cap * 0.22
        body += f'<path fill="{fill_for(dirn, scheme, "desc")}" d="{place(dd, (W - dw) / 2, y)}"/>'
        y += dh
    return W, y + pad, body


def lockup_mark(dirn, scheme):
    _, mw, mh = dirn.mark()
    pad = mw * 0.12
    return mw + 2 * pad, mh + 2 * pad, g_mark(dirn, scheme, pad, pad, 1)


def lockup_wordmark(dirn, scheme):
    wd, ww, wh = dirn.wordmark()
    pad = wh * 0.4
    return ww + 2 * pad, wh + 2 * pad, f'<path fill="{fill_for(dirn, scheme, "word")}" d="{place(wd, pad, pad)}"/>'


def main():
    manifest = {}
    for dirn in DIRECTIONS:
        out = os.path.join(OUT, dirn.slug)
        os.makedirs(out, exist_ok=True)
        files = []
        for kind, fn in [("primary", lockup_primary), ("stacked", lockup_stacked),
                         ("mark", lockup_mark), ("wordmark", lockup_wordmark)]:
            for scheme in ("color", "one-color", "reversed"):
                W, H, body = fn(dirn, scheme)
                name = f"{dirn.slug}-{kind}-{scheme}.svg"
                title = f"Pita House · {dirn.name} · {kind} · {scheme} · draft R1"
                with open(os.path.join(out, name), "w") as fh:
                    fh.write(svg(W, H, body, title=title))
                files.append({"file": f"logos/{dirn.slug}/{name}", "kind": kind, "scheme": scheme,
                              "w": round(W, 1), "h": round(H, 1)})
        manifest[dirn.slug] = {"name": dirn.name, "colors": dirn.colors, "role": dirn.role, "files": files}
        # bare geometry for the application builder
        parts, mw, mh = dirn.mark_parts()
        wd, ww, wh = dirn.wordmark()
        dd, dw, dh = dirn.descriptor(ww)
        manifest[dirn.slug]["geom"] = {
            "mark": {"parts": parts, "w": mw, "h": mh},
            "word": {"d": wd, "w": ww, "h": wh},
            "stack": [{"d": d, "w": w, "h": h} for d, w, h in dirn.stacked_words()],
            "desc": {"d": dd, "w": dw, "h": dh},
        }
    with open(os.path.join(OUT, "manifest.json"), "w") as fh:
        json.dump(manifest, fh)
    print("wrote", sum(len(v["files"]) for v in manifest.values()), "svg files")


if __name__ == "__main__":
    main()
