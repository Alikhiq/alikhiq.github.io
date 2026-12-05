"""Cut a round bowl out of an overhead food photo. No AI: an ellipse is fitted to the bowl rim by searching for the
strongest inside-dark / outside-bright edge, then used as a mask. The food pixels are untouched."""
import cv2, glob, numpy as np, sys, os, itertools
from PIL import Image
SEED = {'015': (1018, 760, 620), '041': (766, 740, 590), '039': (887, 898, 735)}
def score(feat, cx, cy, a, b, th, d=0.035):
    c, s = np.cos(th), np.sin(th)
    def samp(k):
        x = np.clip((cx + a * k * c).astype(int), 0, feat.shape[1] - 1); y = np.clip((cy + b * k * s).astype(int), 0, feat.shape[0] - 1); return feat[y, x]
    diff = samp(1 + d) - samp(1 - d)          # background (bright, grey) minus rim (darker, saturated)
    diff = np.sort(diff)[int(len(diff) * 0.30):]   # ignore the worst 30% (burlap, herbs crossing the rim)
    return diff.mean()
def fit(w):
    f = glob.glob(f'food/photos/{w}*')[0]; im = cv2.imread(f); H, W = im.shape[:2]
    s = 500 / max(H, W); sm = cv2.GaussianBlur(cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), (0, 0), 1.5)
    hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV).astype(np.float32)
    feat = hsv[..., 2] - hsv[..., 1]          # bright and unsaturated = white tabletop
    cx0, cy0, r0 = [v * s for v in SEED[w]]; th = np.linspace(0, 2 * np.pi, 240, endpoint=False)
    best = (-1e9,)
    for step, span in [(4, 36), (1, 5)]:
        if best[0] > -1e9: _, cx0, cy0, a0, b0 = best
        else: a0 = b0 = r0
        for dx, dy, da, db in itertools.product(*[np.arange(-span, span + 1, step)] * 4):
            sc = score(feat, cx0 + dx, cy0 + dy, a0 + da, b0 + db, th)
            if sc > best[0]: best = (sc, cx0 + dx, cy0 + dy, a0 + da, b0 + db)
    _, cx, cy, a, b = best
    cx, cy, a, b = cx / s, cy / s, a / s, b / s
    full = np.zeros((H, W), np.uint8); cv2.ellipse(full, ((cx, cy), (2 * a - 10, 2 * b - 10), 0), 255, -1, cv2.LINE_AA)
    full = cv2.GaussianBlur(full, (0, 0), 1.4)
    rgba = np.dstack([cv2.cvtColor(im, cv2.COLOR_BGR2RGB), full]); ys, xs = np.where(full > 8); pad = 6
    box = (max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, W), min(ys.max() + pad, H))
    out = Image.fromarray(rgba).crop(box); out.save(f'bs/art/food-{w}.png'); print(w, 'centre', round(cx), round(cy), 'radii', round(a), round(b), 'score', round(best[0], 1), out.size, flush=True)
    return out
if __name__ == '__main__':
    tiles = []
    for w in ['015', '041', '039']:
        o = fit(w); t = Image.new('RGB', (760, 760), (0xEB, 0xD9, 0xBA)); o2 = o.copy(); o2.thumbnail((720, 720)); t.paste(o2, ((760 - o2.width) // 2, (760 - o2.height) // 2), o2); tiles.append(t)
    sh = Image.new('RGB', (760 * 3, 760)); [sh.paste(t, (i * 760, 0)) for i, t in enumerate(tiles)]; sh.save('wallred/cut.jpg', quality=90)
