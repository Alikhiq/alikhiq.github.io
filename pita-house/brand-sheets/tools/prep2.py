"""Prepare page-2 artwork. Usage: python3 bs/prep2.py bs/picks2.json
picks2: {"a-mural2": NAME, "b-mural2": NAME, "a-spots-s2": NAME, ..., "food-032": NAME, ...}
Murals and spot sheets get their ground corrected to beige; spot sheets are lifted to transparent PNG.
Food images are NOT colour-corrected (keep the food true); their own ground colour is recorded for the tile."""
import sys, json, os
import numpy as np
from PIL import Image
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__)); T = np.array([0xEB, 0xD9, 0xBA], np.float32)
def ground(im):
    s = im.copy(); s.thumbnail((300, 300)); a = np.asarray(s).reshape(-1, 3) >> 3
    c = Counter(map(tuple, a)).most_common(1)[0][0]; return np.array(c, np.float32) * 8 + 4
def lift(cell):
    alpha = np.clip((1 - cell / T).max(axis=2), 0, 1); alpha[alpha < 0.07] = 0
    al = alpha[..., None]; col = np.where(al > 0, (cell - (1 - al) * T) / np.maximum(al, 1e-3), 0)
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), alpha * 255]).astype(np.uint8))
picks = json.load(open(sys.argv[1])); meta = {}
for key, name in picks.items():
    im = Image.open(f"{H}/out/{name}.png").convert("RGB"); g = ground(im)
    if key.startswith("food-"):
        im.thumbnail((1400, 1400)); im.save(f"{H}/art/{key}.jpg", quality=93)
        meta[key] = "#%02X%02X%02X" % tuple(int(v) for v in g); print(key, name, "ground", meta[key]); continue
    a = np.clip(np.asarray(im).astype(np.float32) * (T / g), 0, 255)
    if "spots" in key: lift(a).save(f"{H}/art/{key}.png")
    else: Image.fromarray(a.astype(np.uint8)).save(f"{H}/art/{key}.jpg", quality=94)
    print(key, name, "ground #%02X%02X%02X -> #EBD9BA" % tuple(int(v) for v in g))
json.dump(meta, open(f"{H}/art/food-grounds.json", "w"))
