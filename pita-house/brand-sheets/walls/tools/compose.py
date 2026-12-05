"""Put the real logo on a mural and draw a flat wall elevation with dimensions.
usage: python3 compose.py SPEC.json  (list of jobs)
job: {mural, out, wall_w_in, wall_h_in (or null), crop: [l,t,r,b] fractions or null,
      logo: {file, cx, cy, w} fractions of the cropped mural, title, notes: [..], booth_frac: float or null}"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
FONT = "/home/user/alikhiq.github.io/pita-house/fonts/InstrumentSans-VF.ttf"
SERIF = "/home/user/alikhiq.github.io/pita-house/fonts/Fraunces-VF.ttf"
def ft(inches):
    f, i = divmod(round(inches), 12)
    return f"{f} ft {i} in" if i else f"{f} ft"
def place_logo(m, lg):
    logo = Image.open(lg["file"]).convert("RGBA")
    W, H = m.size
    lw = round(W * lg["w"]); lh = round(lw * logo.size[1] / logo.size[0])
    logo = logo.resize((lw, lh), Image.LANCZOS)
    m.alpha_composite(logo, (round(W * lg["cx"] - lw / 2), round(H * lg["cy"] - lh / 2)))
    return m
for job in json.load(open(sys.argv[1])):
    m = Image.open(job["mural"]).convert("RGBA")
    if job.get("crop"):
        W, H = m.size; l, t, r, b = job["crop"]
        m = m.crop((round(W*l), round(H*t), round(W*r), round(H*b)))
    if job.get("logo"):
        m = place_logo(m, job["logo"])
    if job.get("save_full"):
        m.convert("RGB").save(job["save_full"], quality=92)
    # elevation sheet
    PW = 2400; art_w = 1880
    art = m.convert("RGB").resize((art_w, round(art_w * m.size[1] / m.size[0])), Image.LANCZOS)
    aw, ah = art.size
    top = 230; left = 110
    PH = top + ah + 330
    page = Image.new("RGB", (PW, PH), (247, 242, 233))
    d = ImageDraw.Draw(page)
    tf = ImageFont.truetype(SERIF, 64); lf = ImageFont.truetype(FONT, 34); sf = ImageFont.truetype(FONT, 28)
    d.text((left, 70), job["title"], font=tf, fill=(43, 56, 32))
    page.paste(art, (left, top))
    d.rectangle((left-1, top-1, left+aw, top+ah), outline=(43, 56, 32), width=2)
    ink = (43, 56, 32)
    # width dimension
    y = top + ah + 60
    d.line((left, y, left+aw, y), fill=ink, width=3)
    for x in (left, left+aw): d.line((x, y-18, x, y+18), fill=ink, width=3)
    lbl = ft(job["wall_w_in"]) + " wide"
    tw = d.textlength(lbl, font=lf); d.rectangle((left+aw/2-tw/2-16, y-24, left+aw/2+tw/2+16, y+24), fill=(247, 242, 233))
    d.text((left+aw/2-tw/2, y-21), lbl, font=lf, fill=ink)
    # height dimension
    x = left + aw + 50
    d.line((x, top, x, top+ah), fill=ink, width=3)
    for yy in (top, top+ah): d.line((x-18, yy, x+18, yy), fill=ink, width=3)
    hl = (ft(job["wall_h_in"]) + " high") if job.get("wall_h_in") else "height: to confirm"
    d.text((x+24, top+ah/2-20), hl, font=lf, fill=ink)
    # booth line
    if job.get("booth_frac"):
        yb = top + round(ah * (1 - job["booth_frac"]))
        for xx in range(left, left+aw, 36): d.line((xx, yb, min(xx+20, left+aw), yb), fill=(117, 28, 38), width=4)
        bl = job.get("booth_label", "approx. top of booth seating"); bw = d.textlength(bl, font=sf)
        d.rounded_rectangle((left+12, yb+10, left+36+bw, yb+54), radius=10, fill=(247, 242, 233))
        d.text((left+24, yb+14), bl, font=sf, fill=(117, 28, 38))
    yy = top + ah + 120
    for n in job.get("notes", []):
        d.text((left, yy), n, font=sf, fill=(60, 60, 50)); yy += 44
    page.save(job["out"], quality=90)
    print("wrote", job["out"], page.size, "mural px", m.size)
