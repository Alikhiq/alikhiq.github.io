"""Generate the Concept B wall murals with Kie nano-banana-pro.
usage: python3 walls/gen_walls.py KEY N [--tag t] [--input URL ...]"""
import sys, json, time, os, urllib.request
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import kie
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
jobs = json.load(open(os.path.join(HERE, "jobs.json")))
key, n = sys.argv[1], int(sys.argv[2])
tag = sys.argv[sys.argv.index("--tag")+1] if "--tag" in sys.argv else "v"
job = jobs[key]
urls = job["inputs"]
inp = {"prompt": job["prompt"], "image_input": urls, "aspect_ratio": job["aspect"],
       "resolution": job.get("resolution", "4K"), "output_format": "png"}
ids = []
for i in range(n):
    r = kie.create(job.get("model", "nano-banana-pro"), inp)
    tid = (r.get("data") or {}).get("taskId")
    print(key, i+1, r if not tid else tid, flush=True)
    if tid: ids.append(tid)
    time.sleep(3)
res = kie.wait(ids, timeout=900)
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
for i, t in enumerate(ids, 1):
    d = res[t]
    if d.get("state") != "success":
        print("FAIL", key, i, str(d)[:400]); continue
    url = json.loads(d["resultJson"])["resultUrls"][0]
    name = f"{key}-{tag}{i}"
    p = os.path.join(HERE, "out", name + ".png")
    urllib.request.urlretrieve(url, p)
    im = Image.open(p); w, h = im.size
    im.convert("RGB").resize((1400, round(1400*h/w))).save(p[:-4] + ".jpg", quality=88)
    json.dump({"url": url, "prompt": job["prompt"], "size": [w, h], "model": job.get("model", "nano-banana-pro"), "inputs": urls},
              open(p[:-4] + ".json", "w"), indent=1)
    print("OK", name, w, h, flush=True)
