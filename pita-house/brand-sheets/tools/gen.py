"""Generate brand-sheet artwork with Kie. Usage:
  python3 bs/gen.py KEY N [--tag r2] [--prompt-file path]
Reads bs/jobs.json {KEY: {model, prompt, aspect_ratio, input_urls}}. Writes bs/out/KEY-<tag><i>.png,
a 1200px preview .jpg and a .json sidecar (url, prompt) for each variant."""
import json, sys, os, urllib.request, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kie
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
def main():
    a = sys.argv[1:]
    key, n = a[0], int(a[1])
    tag = a[a.index("--tag") + 1] if "--tag" in a else "v"
    job = json.load(open(os.path.join(HERE, "jobs.json")))[key]
    prompt = open(a[a.index("--prompt-file") + 1]).read().strip() if "--prompt-file" in a else job["prompt"]
    inp = {"prompt": prompt, "aspect_ratio": job.get("aspect_ratio", "1:1")}
    if job.get("input_urls"):
        urls = list(job["input_urls"])
        if "--scene" in a:
            su = json.load(open(os.path.join(HERE, "out", a[a.index("--scene") + 1] + ".json")))["url"]
            urls = [su if u == "{scene}" else u for u in urls]
        assert "{scene}" not in urls, "this job needs --scene NAME"
        if job["model"].startswith("nano-banana"):
            inp["image_input"] = urls; inp["resolution"] = job.get("resolution", "2K"); inp["output_format"] = "png"
        else:
            inp["input_urls"] = urls
    tasks = {}
    for i in range(1, n + 1):
        r = kie.create(job["model"], inp)
        tid = (r.get("data") or {}).get("taskId")
        if not tid: print("CREATE FAIL", key, i, json.dumps(r)[:300], flush=True); continue
        tasks[tid] = i
    res = kie.wait(list(tasks), timeout=600)
    for t, d in res.items():
        i = tasks[t]; name = f"{key}-{tag}{i}"
        if d.get("state") != "success":
            print("FAIL", name, d.get("state"), d.get("failMsg"), flush=True); continue
        url = json.loads(d["resultJson"])["resultUrls"][0]
        p = os.path.join(HERE, "out", name + ".png")
        for attempt in range(4):
            try: urllib.request.urlretrieve(url, p); break
            except Exception as e: time.sleep(3 * (attempt + 1))
        im = Image.open(p).convert("RGB"); w, h = im.size
        im.thumbnail((1200, 1200)); im.save(os.path.join(HERE, "out", name + ".jpg"), quality=86)
        json.dump({"name": name, "key": key, "url": url, "size": [w, h], "model": job["model"], "prompt": prompt},
                  open(os.path.join(HERE, "out", name + ".json"), "w"), indent=1)
        print("ok", name, f"{w}x{h}", flush=True)
main()
