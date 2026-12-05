"""Prepare picked artwork for the brand sheets: correct the ground colour to beige, cut one sprig out of the spot sheet,
copy food photos. Usage: python3 bs/prep.py picks.json   ({"a-scene": NAME, ...})"""
import sys, json, os, glob
import numpy as np
from PIL import Image
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__)); T = np.array([0xEB, 0xD9, 0xBA], np.float32)
def ground(im):
    s = im.copy(); s.thumbnail((300, 300)); a = np.asarray(s).reshape(-1, 3) >> 3
    c = Counter(map(tuple, a)).most_common(1)[0][0]; return np.array(c, np.float32) * 8 + 4
def fixed(name):
    im = Image.open(f"{H}/out/{name}.png").convert("RGB"); g = ground(im)
    a = np.clip(np.asarray(im).astype(np.float32) * (T / g), 0, 255)
    return a, g
picks = json.load(open(sys.argv[1])); os.makedirs(f"{H}/art", exist_ok=True)
for key, name in picks.items():
    if key.endswith("room"):
        Image.open(f"{H}/out/{name}.png").convert("RGB").save(f"{H}/art/{key}.jpg", quality=93); print(key, name, "copied"); continue
    a, g = fixed(name)
    Image.fromarray(a.astype(np.uint8)).save(f"{H}/art/{key}.jpg", quality=94)
    print(key, name, "ground #%02X%02X%02X -> #EBD9BA" % tuple(int(v) for v in g))
    if key.endswith("spots"):   # lift the drawings off the ground as transparent PNGs: whole sheet, and the olive branch alone
        def lift(cell):
            alpha = np.clip((1 - cell / T).max(axis=2), 0, 1); alpha[alpha < 0.07] = 0
            al = alpha[..., None]; col = np.where(al > 0, (cell - (1 - al) * T) / np.maximum(al, 1e-3), 0)
            return Image.fromarray(np.dstack([np.clip(col, 0, 255), alpha * 255]).astype(np.uint8))
        h, w = a.shape[:2]
        lift(a).save(f"{H}/art/{key}.png"); lift(a[: h // 2, : w // 3]).save(f"{H}/art/{key[0]}-sprig.png")
for w in ("032", "012"):
    im = Image.open(glob.glob(f"{H}/../food/photos/{w}*")[0]).convert("RGB"); im.thumbnail((1400, 1400)); im.save(f"{H}/art/photo-{w}.jpg", quality=92)
