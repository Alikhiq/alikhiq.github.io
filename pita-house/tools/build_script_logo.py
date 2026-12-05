"""Build the Pita House script logo files from an approved AI render.

The render (script "Pita" + olive branch + spaced "HOUSE") is flattened to the exact
Sanzo Wada colours and traced to vector. The HOUSE line is then centred under the
artwork and the whole lockup centred on the canvas, and every other version (dark,
one-colour, wide crop) is cut from that same artwork, so all versions match.

usage: python3 tools/build_script_logo.py <render.png> [out-dir] [centre]   (run from pita-house/)
       centre = how HOUSE is centred under the script: "box" (bounding box, default),
                "mass" (centre of ink), or a number 0..1 blending box (0) and mass (1)
needs: pillow, numpy, scipy, vtracer, and node + playwright for the PNG exports
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

from build_logo_kit import bbox, labelize, trace

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
N = 4096

# Sanzo Wada, A Dictionary of Colour Combinations, no. 303
GROUND, SCRIPT, ACCENT = "#FBE6A0", "#253122", "#F15A30"  # Naples Yellow, Deep Slate Olive, Peach Red
WHITE, BLACK = "#FFFFFF", "#111314"
PAL = [GROUND, SCRIPT, ACCENT]


def smooth(lab, n, sigma=5.0):
    """Round off pixel stair-steps: blur each colour's mask and keep the strongest per pixel."""
    best = np.zeros(lab.shape, np.float32)
    out = np.zeros_like(lab)
    for k in range(n):
        g = ndimage.gaussian_filter((lab == k).astype(np.float32), sigma)
        out[g > best] = k
        best = np.maximum(best, g)
    return out


def shift(lab, dx, dy):
    """Move a label map by whole pixels, filling with label 0 (ground)."""
    out = np.zeros_like(lab)
    h, w = lab.shape
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = lab[ys, xs]
    return out


def main():
    src = sys.argv[1]
    out = os.path.join(ROOT, sys.argv[2] if len(sys.argv) > 2 else "logo-script")
    centre = sys.argv[3] if len(sys.argv) > 3 else "box"
    os.makedirs(out, exist_ok=True)
    base = np.asarray(Image.open(src).convert("RGB").resize((N, N), Image.LANCZOS))
    lab = smooth(labelize(base, PAL, thin=3), len(PAL))
    ink = lab != 0
    x0, y0, x1, y1 = bbox(ink)

    # HOUSE = the accent-coloured letters standing on the bottom line (the olives are higher up)
    comp, n = ndimage.label(lab == 2)
    boxes = ndimage.find_objects(comp)
    sizes = ndimage.sum(lab == 2, comp, range(1, n + 1))
    house = np.zeros_like(ink)
    letters = []
    for i, (bx, size) in enumerate(zip(boxes, sizes), start=1):
        if size > 2000 and bx[0].stop > y1 - 0.02 * N:
            house |= comp == i
            letters.append((bx[1].start, bx[1].stop))
    if len(letters) != 5:
        raise SystemExit(f"expected the 5 letters of HOUSE on the bottom line, found {len(letters)}")
    mark = ink & ~house
    mx0, my0, mx1, my1 = bbox(mark)
    hx0, hy0, hx1, hy1 = bbox(house)
    box_c = (mx0 + mx1) / 2
    mass_c = float(np.where(mark)[1].mean())
    k = {"box": 0.0, "mass": 1.0}.get(centre)
    k = float(centre) if k is None else k
    target = box_c + k * (mass_c - box_c)
    geo = {"canvas": N, "mark": [mx0, my0, mx1, my1], "house": [hx0, hy0, hx1, hy1],
           "mark_box_centre_x": round(box_c, 1), "mark_ink_centre_x": round(mass_c, 1),
           "house_centre_x": (hx0 + hx1) / 2, "house_offset_before_px": round((hx0 + hx1) / 2 - target, 1),
           "lockup_offset_before_px": [round((x0 + x1) / 2 - N / 2, 1), round((y0 + y1) / 2 - N / 2, 1)],
           "house_centring": centre}

    # finishing: centre HOUSE under the artwork, then centre the whole lockup on the canvas
    dx = int(round(target - (hx0 + hx1) / 2))
    fixed = np.where(house, 0, lab).astype(np.uint8)
    moved = shift(np.where(house, lab, 0).astype(np.uint8), dx, 0)
    fixed = np.where(moved > 0, moved, fixed)
    x0, y0, x1, y1 = bbox(fixed != 0)
    fixed = shift(fixed, int(round(N / 2 - (x0 + x1) / 2)), int(round(N / 2 - (y0 + y1) / 2)))
    lab = fixed
    ink = lab != 0
    x0, y0, x1, y1 = bbox(ink)
    geo["after_finishing"] = {"lockup": [x0, y0, x1, y1], "house_offset_px": 0, "lockup_offset_px": [0, 0]}

    made = {}

    def out_svg(name, lab_, pal, transparent=None):
        made[name] = trace(lab_, pal, os.path.join(out, name + ".svg"), transparent,
                           corner_threshold=100, length_threshold=8.0, splice_threshold=60)

    # 1. primary, on its Naples Yellow ground, and without the ground
    out_svg("pita-house-script-logo", lab, PAL)
    out_svg("pita-house-script-logo-transparent", lab, PAL, GROUND)
    # 2. reversed for dark backgrounds: the same shapes with ground and script swapped
    rev = [SCRIPT, GROUND, ACCENT]
    out_svg("pita-house-script-logo-dark", lab, rev)
    out_svg("pita-house-script-logo-dark-transparent", lab, rev, SCRIPT)
    # 3. one colour
    one = ink.astype(np.uint8)
    out_svg("pita-house-script-logo-one-colour-olive", one, [GROUND, SCRIPT])
    out_svg("pita-house-script-logo-one-colour-olive-transparent", one, [GROUND, SCRIPT], GROUND)
    out_svg("pita-house-script-logo-one-colour-cream", one, [SCRIPT, GROUND])
    out_svg("pita-house-script-logo-one-colour-black-transparent", one, [WHITE, BLACK], WHITE)
    out_svg("pita-house-script-logo-one-colour-white-transparent", one, [BLACK, WHITE], BLACK)
    # 4. wide crop for sign faces, headers and bags: the lockup with an even margin
    m = int(0.12 * (y1 - y0))
    crop = lab[y0 - m:y1 + m, x0 - m:x1 + m]
    out_svg("pita-house-script-logo-wide", crop, PAL)
    out_svg("pita-house-script-logo-wide-dark", crop, rev)

    jobs = []
    for name in made:
        s = open(os.path.join(out, name + ".svg")).read()
        w, h = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', s).groups())
        k = 2048 / max(w, h)
        jobs.append({"in": os.path.join(out, name + ".svg"), "out": os.path.join(out, name + ".png"),
                     "width": round(w * k), "height": round(h * k)})
    jp = os.path.join(out, "_jobs.json")
    json.dump(jobs, open(jp, "w"))
    subprocess.run(["node", os.path.join(ROOT, "tools", "render.js"), jp], cwd=ROOT, check=True)
    os.remove(jp)
    json.dump({"source": os.path.relpath(os.path.abspath(src), ROOT),
               "palette": {"name": "Sanzo Wada, A Dictionary of Colour Combinations, no. 303",
                           "Naples Yellow": GROUND, "Deep Slate Olive": SCRIPT, "Peach Red": ACCENT},
               "geometry_px": geo, "paths": made}, open(os.path.join(out, "kit.json"), "w"), indent=1)
    print(json.dumps(geo))
    print(made)


if __name__ == "__main__":
    main()
