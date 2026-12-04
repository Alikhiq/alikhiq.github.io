"""Build the Pita House logo kit from the approved AI render.

The approved render (concepts-r9/1-wada-298-black-red-yellow.png) is flattened to the
four exact Sanzo Wada no. 298 colours and traced to vector. Every other file in the kit
(icon, one-colour, horizontal) is cut from that same artwork, so all versions match.

usage: python3 tools/build_logo_kit.py      (run from pita-house/)
needs: pillow, numpy, scipy, vtracer, and node + playwright for the PNG exports
"""
import json
import os
import re
import subprocess

import numpy as np
import vtracer
from PIL import Image
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.path.join(ROOT, "concepts-r9", "1-wada-298-black-red-yellow.png")
OUT = os.path.join(ROOT, "logo")
N = 4096

BLACK, RED, YELLOW, SIENNA, WHITE = "#111314", "#F15A30", "#F8ED43", "#BB7125", "#FFFFFF"
PAL = [BLACK, RED, YELLOW, SIENNA]  # Wada combination no. 298


def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def labelize(a, pal=PAL, thin=4):
    """Map every pixel to the nearest palette colour, then clean anti-aliased edges."""
    P = np.array([rgb(h) for h in pal], np.float32)
    a = a.astype(np.float32)
    lab = np.zeros(a.shape[:2], np.uint8)
    dist = np.zeros(a.shape[:2], np.float32)
    for y in range(0, a.shape[0], 256):
        d = ((a[y:y + 256, :, None, :] - P[None, None]) ** 2).sum(axis=3)
        lab[y:y + 256] = d.argmin(axis=2)
        dist[y:y + 256] = np.sqrt(d.min(axis=2))
    unknown = dist > 70  # in-between colours on edges
    # hairlines of one colour between two others are edge fringes, not artwork
    disk = np.hypot(*np.mgrid[-thin:thin + 1, -thin:thin + 1]) <= thin
    for k in range(len(pal)):
        m = (lab == k) & ~unknown
        unknown |= m & ~ndimage.binary_opening(m, structure=disk)
    idx = ndimage.distance_transform_edt(unknown, return_distances=False, return_indices=True)
    return lab[idx[0], idx[1]]


def trace(lab, pal, path, transparent=None, **options):
    """Trace a label map to SVG in exact palette colours. transparent = colour to drop.
    options override the tracer settings (corner_threshold, length_threshold, ...)."""
    P = np.array([rgb(h) for h in pal], np.uint8)
    tmp = path + ".flat.png"
    Image.fromarray(P[lab]).save(tmp)
    settings = dict(clustering="color-cluster", mode="spline", filter_speckle=10, color_precision=8,
                    hierarchical="cutout" if transparent else "stacked", layer_difference=0,
                    corner_threshold=60, length_threshold=4.0, max_iterations=10,
                    splice_threshold=45, path_precision=1)
    settings.update(options)
    vtracer.Config(**settings).convert_file(tmp, path)
    os.remove(tmp)
    s = open(path).read()
    Pf = P.astype(np.float32)

    def snap(m):
        c = np.array([int(m.group(1)[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
        return 'fill="%s"' % pal[int(((Pf - c) ** 2).sum(axis=1).argmin())]

    s = re.sub(r'fill="#([0-9A-Fa-f]{6})"', snap, s)
    if transparent:
        s = re.sub(r'<path[^>]*fill="%s"[^>]*/>\s*' % transparent, "", s)
    h, w = lab.shape
    s = re.sub(r"<svg[^>]*>", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">', s, count=1)
    s = re.sub(r"<\?xml[^>]*\?>\s*|<!--.*?-->\s*", "", s)
    open(path, "w").write(s)
    return s.count("<path")


def runs(empty):
    """Runs of True in a 1-D boolean array as (start, stop)."""
    out, s = [], None
    for i, e in enumerate(list(empty) + [False]):
        if e and s is None:
            s = i
        elif not e and s is not None:
            out.append((s, i))
            s = None
    return out


def bbox(m):
    ys, xs = np.where(m.any(axis=1))[0], np.where(m.any(axis=0))[0]
    return int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1


def canvas(w, h):
    return np.tile(np.array(rgb(BLACK), np.uint8), (h, w, 1))


def main():
    os.makedirs(OUT, exist_ok=True)
    base = np.asarray(Image.open(SRC).convert("RGB").resize((N, N), Image.LANCZOS))
    lab = labelize(base)
    ink = lab != 0
    x0, y0, x1, y1 = bbox(ink)
    # the wordmark sits under the symbol: split at the widest empty band in the lower half
    rows = ~ink[:, x0:x1].any(axis=1)
    gy0, gy1 = max((r for r in runs(rows) if N * 0.45 < r[0] < y1), key=lambda r: r[1] - r[0])
    sx0, sy0, sx1, sy1 = bbox(ink[:gy0])
    wm = ink[gy1:y1]
    wx0, _, wx1, _ = bbox(wm)
    cols = ~wm[:, wx0:wx1].any(axis=0)
    cg0, cg1 = max(runs(cols), key=lambda r: r[1] - r[0])
    pita = (wx0, gy1, wx0 + cg0, y1)
    house = (wx0 + cg1, gy1, wx1, y1)
    geo = {"canvas": N, "symbol": [sx0, sy0, sx1, sy1], "wordmark": [wx0, gy1, wx1, y1],
           "gap_between": gy1 - gy0, "centre_offset_px": round((wx0 + wx1) / 2 - (sx0 + sx1) / 2, 1),
           "symbol_width": sx1 - sx0, "wordmark_width": wx1 - wx0}
    print(json.dumps(geo))

    # finishing: make the wordmark exactly as wide as the house and centre it under it
    sw0 = sx1 - sx0
    word = Image.fromarray(base[gy1:y1, wx0:wx1])
    wh = round((y1 - gy1) * sw0 / (wx1 - wx0))
    fixed = base.copy()
    fixed[gy0:min(N, y1 + 40)] = rgb(BLACK)
    fixed[gy1:gy1 + wh, sx0:sx1] = np.asarray(word.resize((sw0, wh), Image.LANCZOS))
    base = fixed
    lab = labelize(base)
    ink = lab != 0
    k = sw0 / (wx1 - wx0)
    y1 = gy1 + wh
    pita = (sx0, gy1, sx0 + round(cg0 * k), y1)
    house = (sx0 + round(cg1 * k), gy1, sx1, y1)
    geo["after_finishing"] = {"wordmark": [sx0, gy1, sx1, y1], "centre_offset_px": 0, "wordmark_width": sw0}

    made = {}
    # 1. primary logo: the approved artwork with the wordmark fitted to the house
    made["pita-house-logo"] = trace(lab, PAL, os.path.join(OUT, "pita-house-logo.svg"))
    made["pita-house-logo-transparent"] = trace(lab, PAL, os.path.join(OUT, "pita-house-logo-transparent.svg"), BLACK)

    # 2. icon: the symbol alone on a square
    sw, sh = sx1 - sx0, sy1 - sy0
    side = int(max(sw, sh) / 0.76)
    ic = np.zeros((side, side), np.uint8)
    ox, oy = (side - sw) // 2, (side - sh) // 2
    ic[oy:oy + sh, ox:ox + sw] = lab[sy0:sy1, sx0:sx1]
    made["pita-house-icon"] = trace(ic, PAL, os.path.join(OUT, "pita-house-icon.svg"))

    # 3. one-colour: every inked shape in a single colour
    one = ink.astype(np.uint8)
    made["pita-house-logo-one-colour-yellow"] = trace(one, [BLACK, YELLOW], os.path.join(OUT, "pita-house-logo-one-colour-yellow.svg"))
    made["pita-house-logo-one-colour-black"] = trace(one, [WHITE, BLACK], os.path.join(OUT, "pita-house-logo-one-colour-black.svg"))
    made["pita-house-logo-one-colour-black-transparent"] = trace(one, [WHITE, BLACK], os.path.join(OUT, "pita-house-logo-one-colour-black-transparent.svg"), WHITE)

    # 4. horizontal: symbol left, PITA over HOUSE right, the pair as tall as the symbol
    line_gap = int(sh * 0.07)
    lh = (sh - line_gap) // 2
    pad, gap = int(sh * 0.16), int(sh * 0.13)
    pieces = []
    for (ax0, ay0, ax1, ay1) in (pita, house):
        crop = Image.fromarray(base[ay0:ay1, ax0:ax1])
        w = round((ax1 - ax0) * lh / (ay1 - ay0))
        pieces.append(np.asarray(crop.resize((w, lh), Image.LANCZOS)))
    W = pad + sw + gap + max(p.shape[1] for p in pieces) + pad
    H = pad + sh + pad
    hz = canvas(W, H)
    hz[pad:pad + sh, pad:pad + sw] = base[sy0:sy1, sx0:sx1]
    tx = pad + sw + gap
    hz[pad:pad + lh, tx:tx + pieces[0].shape[1]] = pieces[0]
    hz[pad + sh - lh:pad + sh, tx:tx + pieces[1].shape[1]] = pieces[1]
    made["pita-house-logo-horizontal"] = trace(labelize(hz), PAL, os.path.join(OUT, "pita-house-logo-horizontal.svg"))

    # PNG exports
    jobs = []
    for name in made:
        s = open(os.path.join(OUT, name + ".svg")).read()
        w, h = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', s).groups())
        k = 2048 / max(w, h)
        jobs.append({"in": f"logo/{name}.svg", "out": f"logo/{name}.png", "width": round(w * k), "height": round(h * k)})
    jp = os.path.join(OUT, "_jobs.json")
    json.dump(jobs, open(jp, "w"))
    subprocess.run(["node", os.path.join(ROOT, "tools", "render.js"), jp], cwd=ROOT, check=True)
    os.remove(jp)
    json.dump({"palette": {"name": "Sanzo Wada, A Dictionary of Colour Combinations, no. 298",
                           "Black": BLACK, "Peach Red": RED, "Lemon Yellow": YELLOW, "Raw Sienna": SIENNA},
               "geometry_px": geo, "paths": made}, open(os.path.join(OUT, "kit.json"), "w"), indent=1)
    print(made)


if __name__ == "__main__":
    main()
