"""Find the biggest clean-sky box (logo aspect) inside a region of a mural."""
import numpy as np, sys, json, cv2
from PIL import Image
def sky_box(path, crop, region, aspect=1.44, sky=None):
    im = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    l, t, r, b = crop; im = im[t:b, l:r]
    H, W = im.shape[:2]
    s = 8; sm = cv2.resize(im, (W//s, H//s), interpolation=cv2.INTER_AREA)
    if sky is None: sky = np.median(sm[:H//s//10, int(W//s*0.8):], axis=(0, 1))
    dev = np.abs(sm - sky).max(2)
    busy = (dev > 14).astype(np.uint8)
    busy = cv2.dilate(busy, np.ones((5, 5), np.uint8))       # keep ~40 px clearance
    rx0, ry0, rx1, ry1 = [int(v) for v in (region[0]*W/s, region[1]*H/s, region[2]*W/s, region[3]*H/s)]
    ii = cv2.integral(busy)
    best = None
    for h in range(10, ry1-ry0):
        w = int(h*aspect)
        if w > rx1-rx0: break
        found = False
        for y in range(ry0, ry1-h+1, 2):
            for x in range(rx0, rx1-w+1, 2):
                if ii[y+h, x+w] - ii[y, x+w] - ii[y+h, x] + ii[y, x] == 0:
                    best = (x, y, w, h); found = True; break
            if found: break
        if not found: break
    x, y, w, h = best
    return {"cx": (x+w/2)*s/W, "cy": (y+h/2)*s/H, "w": w*s/W, "box_px": [x*s, y*s, (x+w)*s, (y+h)*s], "sky": sky.round().tolist()}
if __name__ == "__main__":
    print(json.dumps(sky_box(sys.argv[1], json.loads(sys.argv[2]), json.loads(sys.argv[3]))))
