"""Blend AI retouch crops and the bottom extension back into the original murals."""
import numpy as np, json, sys
from PIL import Image, ImageFilter
def load(p): return np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
def feather_mask(h, w, edge):
    y = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]
    x = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :]
    d = np.minimum(y, x).astype(np.float32)
    return np.clip(d / edge, 0, 1)
def colour_match(src, ref, ring):
    out = src.copy()
    for c in range(3):
        s, r = src[..., c][ring], ref[..., c][ring]
        g = (r.std() + 1e-3) / (s.std() + 1e-3); g = float(np.clip(g, 0.85, 1.15))
        out[..., c] = (src[..., c] - s.mean()) * g + r.mean()
    return np.clip(out, 0, 255)
def patch(base, fix_png, box, edge_frac=0.18):
    l, t, r, b = box; w, h = r - l, b - t
    fx = np.asarray(Image.open(fix_png).convert("RGB").resize((w, h), Image.LANCZOS)).astype(np.float32)
    orig = base[t:b, l:r]
    m = feather_mask(h, w, edge_frac * w)
    ring = (m > 0) & (m < 0.6)
    fx = colour_match(fx, orig, ring)
    base[t:b, l:r] = orig * (1 - m[..., None]) + fx * m[..., None]
    return base
if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    base = load(spec["base"])
    for p in spec.get("patches", []):
        box = list(map(int, open(p["box"]).read().split()))
        base = patch(base, p["fix"], box, p.get("edge", 0.18))
    Image.fromarray(base.round().astype(np.uint8)).save(spec["out"])
    print("wrote", spec["out"], base.shape)
