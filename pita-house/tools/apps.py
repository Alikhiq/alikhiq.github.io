"""Round 1 test applications: square sign face, four food panels, mobile avatar.

Writes HTML/SVG into build/, renders them with render.js, then composites the
sign onto the real N High St night photo and the panels onto the four existing
dining-room mounts (perspective warp), into mockups/.
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import logos as L  # noqa: E402
from vec import svg  # noqa: E402
from geo import translate  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
B = os.path.join(ROOT, "build")
M = os.path.join(ROOT, "mockups")
os.makedirs(B, exist_ok=True)
os.makedirs(M, exist_ok=True)

DISHES = [("Chicken Shawarma Plate", "food-chicken-shawarma-plate.png", "50% 55%"),
          ("Super Lamb Gyro", "food-super-lamb-gyro.jpg", "52% 50%"),
          ("Falafel Plate", "food-falafel-plate.jpg", "50% 50%"),
          ("Pita House Bowl", "food-pita-house-bowl.png", "50% 55%")]

FONTFACE = """
@font-face{font-family:Archivo;src:url(../fonts/Archivo-VF.ttf);font-weight:100 900;font-stretch:62% 125%}
@font-face{font-family:Fraunces;src:url(../fonts/Fraunces-VF.ttf);font-weight:100 900}
@font-face{font-family:Bricolage;src:url(../fonts/BricolageGrotesque-VF.ttf);font-weight:200 800;font-stretch:75% 100%}
@font-face{font-family:Instrument;src:url(../fonts/InstrumentSans-VF.ttf);font-weight:400 700;font-stretch:75% 100%}
*{box-sizing:border-box;margin:0;padding:0}
"""


def write(path, text):
    with open(path, "w") as fh:
        fh.write(text)


def sign_svg(d):
    """1000 x 1000 printed acrylic face for the 3'1" projecting cabinet."""
    W, H, body = L.lockup_stacked(d, "sign")
    c = d.colors
    bg = c[d.role["sign"]["bg"]]
    margin = 120 if d.slug != "a-order-up" else 100
    s = min((1000 - 2 * margin) / W, (1000 - 2 * margin) / H)
    ox, oy = (1000 - W * s) / 2, (1000 - H * s) / 2
    extra = ""
    if d.slug == "b-round-door":
        extra = f'<rect x="34" y="34" width="932" height="932" fill="none" stroke="{c["sesame"]}" stroke-width="5"/>'
    if d.slug == "a-order-up":
        extra = f'<rect x="0" y="930" width="1000" height="70" fill="{c["char"]}"/>'
    if d.slug == "c-pink-pickle":
        extra = f'<rect x="0" y="0" width="1000" height="1000" fill="none" stroke="{c["ink"]}" stroke-width="28"/>'
    return svg(1000, 1000, f'{extra}<g transform="translate({ox:.1f},{oy:.1f}) scale({s:.4f})">{body}</g>', bg=bg)


def avatar_svg(d):
    c = d.colors
    scheme, bg = {"a-order-up": ("color", "saffron"),
                  "b-round-door": ("reversed", "sumac"),
                  "c-pink-pickle": ("color", "cream")}[d.slug]
    bg = c[bg]
    _, mw, mh = d.mark()
    s = 560 / max(mw, mh)
    if d.slug == "a-order-up":
        s = 600 / mw
    x, y = (1000 - mw * s) / 2, (1000 - mh * s) / 2
    return svg(1000, 1000, L.g_mark(d, scheme, x, y, s), bg=bg)


def panel_html(d, dish, img, pos, idx):
    c = d.colors
    if d.slug == "a-order-up":
        css = f"""
body{{width:900px;height:1200px;background:{c['char']};position:relative;overflow:hidden}}
.ph{{position:absolute;inset:0 0 250px 0;background:url(../src/{img}) {pos}/cover}}
.rule{{position:absolute;left:0;right:0;bottom:250px;height:16px;background:{c['saffron']}}}
.no{{position:absolute;right:52px;bottom:190px;font:700 26px/1 Archivo;font-stretch:100%;letter-spacing:.18em;color:{c['saffron']}}}
.name{{position:absolute;left:58px;right:190px;bottom:50px;font:900 86px/0.9 Archivo;font-stretch:62%;text-transform:uppercase;color:{c['tahini']};letter-spacing:.01em}}
.tk{{position:absolute;left:50px;top:50px;width:150px}}"""
        body = (f'<div class="ph"></div><div class="rule"></div><div class="no">NO. 0{idx+1}</div>'
                f'<div class="name">{dish}</div><img class="tk" src="../logos/{d.slug}/{d.slug}-mark-reversed.svg">')
    elif d.slug == "b-round-door":
        css = f"""
body{{width:900px;height:1200px;background:{c['tahini']};position:relative;overflow:hidden}}
.ph{{position:absolute;left:70px;right:70px;top:70px;height:840px;border-radius:380px 380px 0 0;background:url(../src/{img}) {pos}/cover}}
.name{{position:absolute;left:70px;right:70px;top:950px;white-space:nowrap;font:700 64px/1 Fraunces;font-variation-settings:'opsz' 144,'SOFT' 100;color:{c['sumac']};letter-spacing:-.005em}}
.sub{{position:absolute;left:72px;top:1062px;font:600 24px/1 Instrument;letter-spacing:.2em;text-transform:uppercase;color:{c['char']}}}
.mk{{position:absolute;right:70px;top:1046px;width:60px}}"""
        body = (f'<div class="ph"></div><div class="name">{dish}</div><div class="sub">Pita House · N High St</div>'
                f'<img class="mk" src="../logos/{d.slug}/{d.slug}-mark-color.svg">')
    else:
        css = f"""
body{{width:900px;height:1200px;background:{c['cream']};position:relative;overflow:hidden}}
.ph{{position:absolute;inset:0;background:url(../src/{img}) {pos}/cover}}
.tag{{position:absolute;left:46px;right:110px;bottom:70px;background:{c['turnip']};border-radius:34px;padding:34px 40px 40px;transform:rotate(-2.5deg);box-shadow:0 10px 0 {c['ink']}}}
.name{{font:800 92px/0.9 Bricolage;font-stretch:75%;font-variation-settings:'opsz' 96;color:{c['ink']};text-transform:lowercase;letter-spacing:-.02em}}
.mk{{position:absolute;right:46px;top:46px;width:150px}}"""
        body = (f'<div class="ph"></div><div class="tag"><div class="name">{dish}</div></div>'
                f'<img class="mk" src="../logos/{d.slug}/{d.slug}-mark-color.svg">')
    return f"<!doctype html><html><head><meta charset=utf-8><style>{FONTFACE}{css}</style></head><body>{body}</body></html>"


# ---------------------------------------------------------------- compositing
SIGN_QUAD = [(74, 561), (474, 554), (483, 843), (60, 866)]  # TL TR BR BL on night photo
SIGN_CROP = (0, 360, 710, 1130)
PANEL_QUADS = [
    [(50, 253), (381, 326), (386, 690), (64, 731)],
    [(546, 377), (705, 410), (703, 662), (548, 697)],
    [(793, 443), (890, 462), (888, 661), (794, 681)],
    [(942, 477), (1006, 490), (1004, 656), (941, 669)],
]


def warp(dst, art, quad, blur=0.0, glow=0.0, shade=None):
    h, w = art.shape[:2]
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    Hm = cv2.getPerspectiveTransform(src, np.float32(quad))
    size = (dst.shape[1], dst.shape[0])
    rgb = cv2.warpPerspective(art[:, :, :3], Hm, size, flags=cv2.INTER_AREA)
    a = cv2.warpPerspective(np.ones((h, w), np.float32), Hm, size, flags=cv2.INTER_LINEAR)
    rgb = rgb.astype(np.float32)
    if blur:
        rgb = cv2.GaussianBlur(rgb, (0, 0), blur)
        a = cv2.GaussianBlur(a, (0, 0), blur * 0.6)
    if shade is not None:
        rgb *= shade
    out = dst.astype(np.float32)
    if glow:
        g = cv2.GaussianBlur(rgb * a[..., None], (0, 0), 28)
        out = out + glow * g
    out = out * (1 - a[..., None]) + rgb * a[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


def composite(slugs):
    night = cv2.imread(os.path.join(ROOT, "src/site-exterior-sign-night.jpg"))
    wall = cv2.imread(os.path.join(ROOT, "src/site-dining-wall.jpg"))
    for slug in slugs:
        art = cv2.imread(os.path.join(B, f"{slug}-sign.png"))
        art = cv2.convertScaleAbs(art, alpha=1.08, beta=6)  # backlit acrylic reads brighter
        img = warp(night, art, SIGN_QUAD, blur=1.4, glow=0.35)
        x0, y0, x1, y1 = SIGN_CROP
        cv2.imwrite(os.path.join(M, f"{slug}-sign-on-site.jpg"), img[y0:y1, x0:x1], [cv2.IMWRITE_JPEG_QUALITY, 90])
        img = wall.copy()
        for i, q in enumerate(PANEL_QUADS):
            p = cv2.imread(os.path.join(B, f"{slug}-panel-{i+1}.png"))
            # soft drop shadow for the stand-off mount
            sh = np.float32(q) + np.float32([6, 8])
            mask = np.zeros(img.shape[:2], np.float32)
            cv2.fillConvexPoly(mask, sh.astype(np.int32), 1.0)
            mask = cv2.GaussianBlur(mask, (0, 0), 6) * 0.28
            img = (img.astype(np.float32) * (1 - mask[..., None])).astype(np.uint8)
            img = warp(img, p, q, blur=0.6, shade=0.93)
            for (x, y) in q:  # stand-off bolts
                cx = int(x + (8 if x < np.mean([u for u, _ in q]) else -8))
                cy = int(y + (8 if y < np.mean([v for _, v in q]) else -8))
                cv2.circle(img, (cx, cy), 3, (210, 210, 205), -1, cv2.LINE_AA)
        cv2.imwrite(os.path.join(M, f"{slug}-panels-on-site.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 90])


def main():
    jobs = []
    for d in L.DIRECTIONS:
        write(os.path.join(B, f"{d.slug}-sign.svg"), sign_svg(d))
        write(os.path.join(B, f"{d.slug}-avatar.svg"), avatar_svg(d))
        jobs += [{"in": f"build/{d.slug}-sign.svg", "out": f"build/{d.slug}-sign.png", "width": 1000, "height": 1000, "bg": "#000"},
                 {"in": f"build/{d.slug}-avatar.svg", "out": f"build/{d.slug}-avatar.png", "width": 1000, "height": 1000, "bg": "#000"}]
        for i, (dish, img, pos) in enumerate(DISHES):
            write(os.path.join(B, f"{d.slug}-panel-{i+1}.html"), panel_html(d, dish, img, pos, i))
            jobs.append({"in": f"build/{d.slug}-panel-{i+1}.html", "out": f"build/{d.slug}-panel-{i+1}.png",
                         "width": 900, "height": 1200, "bg": "#000"})
    jp = os.path.join(B, "jobs.json")
    write(jp, json.dumps(jobs))
    subprocess.run(["node", os.path.join(ROOT, "tools/render.js"), jp], cwd=ROOT, check=True)
    composite([d.slug for d in L.DIRECTIONS])
    import shutil
    for d in L.DIRECTIONS:  # flat review art
        shutil.copy(os.path.join(B, f"{d.slug}-sign.png"), os.path.join(M, f"{d.slug}-sign-face.png"))
        shutil.copy(os.path.join(B, f"{d.slug}-avatar.png"), os.path.join(M, f"{d.slug}-avatar.png"))
        for i in range(4):
            shutil.copy(os.path.join(B, f"{d.slug}-panel-{i+1}.png"), os.path.join(M, f"{d.slug}-panel-{i+1}.png"))
    print("applications done")


if __name__ == "__main__":
    main()
