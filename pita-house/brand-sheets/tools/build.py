"""Build the two brand-sheet pages. Usage: python3 bs/build.py  -> bs/sheet-a.html, bs/sheet-b.html"""
import os
H = os.path.dirname(os.path.abspath(__file__)); A = "file://" + H + "/art/"; F = "file:///home/user/alikhiq.github.io/pita-house/fonts/"
C = {
 "a": dict(title="Concept A · Olive Print", sub="Flat printed shapes, bold and graphic.", n="1 of 2", pat2="a-pat-arch", pat2label="Pattern 2 · arches and sun arcs", scenelabel="Mural drawing · flat print style"),
 "b": dict(title="Concept B · Painted Village", sub="Hand-painted mural look, soft and warm.", n="2 of 2", pat2="b-pat-tile", pat2label="Pattern 2 · painted tile", scenelabel="Mural drawing · painted style"),
}
PAL = [("Beige", "#EBD9BA", "main ground"), ("Dark olive", "#2B3820", "type and line"), ("Sage olive", "#7D8450", "leaves, mid tone"), ("Mustard", "#D3993A", "small accent"), ("Wine red", "#751C26", "small accent")]
CSS = """
@font-face{font-family:Fr;src:url(%sFraunces-VF.ttf);font-weight:100 900}
@font-face{font-family:In;src:url(%sInstrumentSans-VF.ttf);font-weight:400 700}
:root{--beige:#EBD9BA;--olive:#2B3820;--sage:#7D8450;--mustard:#D3993A;--wine:#751C26;--wall:#B0281F;--paper:#F7F0E2}
*{box-sizing:border-box}
body{margin:0;width:2400px;height:1684px;background:var(--paper);font-family:In,sans-serif;color:var(--olive)}
.wrap{padding:36px 40px 0;display:flex;flex-direction:column;gap:20px}
header{height:124px;display:flex;align-items:center;gap:30px}
header img{height:118px}
header h1{font:600 66px/1 Fr,serif;margin:0 0 12px;letter-spacing:-.5px}
header p{font:400 27px/1 In;margin:0;opacity:.82}
header .right{margin-left:auto;text-align:right;font:600 24px/1.2 In}
header .dots{display:flex;gap:10px;justify-content:flex-end;margin-bottom:14px}
header .dots i{width:40px;height:40px;border-radius:50%%;display:block;box-shadow:inset 0 0 0 1.5px rgba(43,56,32,.25)}
.row{display:flex;gap:20px}
.tile{position:relative;overflow:hidden;background:var(--beige);border-radius:6px;flex:none}
.tile>img.fill{width:100%%;height:100%%;object-fit:cover;display:block}
.tag{position:absolute;left:0;bottom:0;background:var(--paper);color:var(--olive);font:600 21px/1 In;padding:11px 18px 10px;border-top-right-radius:6px}
.tag.top{top:0;bottom:auto;border-radius:0 0 6px 0}
.col{display:flex;flex-direction:column;gap:20px;flex:none}
.logo{display:flex;align-items:center;justify-content:center;flex:1}
.logo img{height:80%%}
.type{height:96px;background:var(--paper);box-shadow:inset 0 0 0 1.5px rgba(43,56,32,.28);display:flex;flex-direction:column;justify-content:center;padding:0 24px;gap:9px}
.type b{font:500 31px/1 Fr,serif;white-space:nowrap}
.type span{font:400 17px/1.35 In;opacity:.8;white-space:nowrap}
.pal{background:var(--paper);box-shadow:inset 0 0 0 1.5px rgba(43,56,32,.28);padding:26px 30px}
.pal h3{font:600 30px/1 Fr,serif;margin:0 0 20px}
.sw{display:flex;gap:16px}
.sw div{flex:1}
.sw i{display:block;width:92px;height:92px;border-radius:50%%;margin-bottom:12px;box-shadow:inset 0 0 0 1.5px rgba(43,56,32,.22)}
.sw b{display:block;font:600 20px/1.15 In}
.sw span{display:block;font:400 17px/1.3 In;opacity:.78}
.bar{display:flex;height:26px;border-radius:13px;overflow:hidden;margin:22px 0 8px;box-shadow:inset 0 0 0 1.5px rgba(43,56,32,.22)}
.cap{font:400 17px/1.3 In;opacity:.78}
.wallrow{display:flex;align-items:center;gap:16px;margin-top:18px}
.wallrow i{width:62px;height:62px;border-radius:6px;background:var(--wall);flex:none;outline:2px dashed rgba(43,56,32,.55);outline-offset:3px}
.wallrow b{font:600 20px/1.2 In;display:block}
.food{display:flex;align-items:flex-end;justify-content:space-around;padding:58px 34px 22px}
.food figure{margin:0;text-align:center;position:relative}
.food figcaption{font:500 25px/1 Fr,serif;margin-top:16px}
.food .cut{height:262px;filter:drop-shadow(0 14px 16px rgba(70,45,10,.30));display:block}
.arch{width:232px;height:262px;padding:8px;border:3px solid var(--olive);border-radius:116px 116px 0 0}
.arch img{width:100%%;height:100%%;object-fit:cover;border-radius:106px 106px 0 0;display:block}
.sprig{position:absolute;width:176px}
.spots img{position:absolute;left:50%%;top:10px;height:376px;transform:translateX(-50%%)}
.red{background:var(--wall);display:flex;align-items:center;justify-content:center}
.strip{width:1040px;height:236px;background:var(--beige);padding:13px;display:flex;gap:13px;box-shadow:0 10px 22px rgba(40,0,0,.28)}
.strip .p{width:330px;overflow:hidden}
.strip .p img{width:100%%;height:100%%;object-fit:cover;display:block}
.strip .m{flex:1;display:flex;align-items:center;justify-content:center}
.strip .m img{height:168px}
.strip .o{width:270px;background:var(--olive);display:flex;align-items:center;justify-content:center}
.strip .o img{height:140px}
.red .tag{background:var(--beige)}
footer{font:400 18px/1 In;opacity:.72;padding:2px 2px 0}
""" % (F, F)
def page(c):
    d = C[c]; I = lambda n: A + n
    sw = "".join(f'<div><i style="background:{h}"></i><b>{n}</b><span>{h}<br>{r}</span></div>' for n, h, r in PAL)
    dots = "".join(f'<i style="background:{h}"></i>' for _, h, _ in PAL)
    return f"""<!doctype html><meta charset=utf-8><style>{CSS}</style><div class=wrap>
<header><img src="{I('logo-olive.png')}"><div><h1>{d['title']}</h1><p>{d['sub']}</p></div>
 <div class=right><div class=dots>{dots}</div>Pita House · brand sheet {d['n']}</div></header>
<div class=row style="height:560px">
 <div class=col style="width:600px">
  <div class="tile logo"><img src="{I('logo-olive.png')}"><span class=tag>Logo on beige</span></div>
  <div class="tile logo" style="background:var(--olive)"><img src="{I('logo-beige.png')}"><span class=tag>Logo on dark olive</span></div>
  <div class="tile type"><b>Gyros · Falafel · Tabouli</b><span>Type · Fraunces for headings, Instrument Sans for small text</span></div>
 </div>
 <div class=tile style="width:840px"><img class=fill src="{I(c+'-scene.jpg')}"><span class=tag>{d['scenelabel']}</span></div>
 <div class=tile style="width:840px"><img class=fill src="{I(c+'-room.jpg')}"><span class=tag>Room preview on the red walls</span></div>
</div>
<div class=row style="height:430px">
 <div class="tile pal" style="width:755px"><h3>Palette</h3><div class=sw>{sw}</div>
  <div class=bar><i style="flex:64;background:#EBD9BA"></i><i style="flex:20;background:#2B3820"></i><i style="flex:8;background:#7D8450"></i><i style="flex:4;background:#D3993A"></i><i style="flex:4;background:#751C26"></i></div>
  <div class=cap>Rough balance on any panel: mostly beige, olive second, mustard and wine red in small touches.</div>
  <div class=wallrow><i></i><div><b>Wall red, about #B0281F</b><span class=cap>The paint already on the walls. Not printed: the room supplies it.</span></div></div>
 </div>
 <div class=tile style="width:430px"><img class=fill src="{I(c+'-pat-olive.jpg')}"><span class=tag>Pattern 1 · olive branches</span></div>
 <div class=tile style="width:430px"><img class=fill src="{I(d['pat2']+'.jpg')}"><span class=tag>{d['pat2label']}</span></div>
 <div class="tile spots" style="width:645px"><img src="{I(c+'-spots.png')}"><span class=tag>Spot drawings</span></div>
</div>
<div class=row style="height:400px">
 <div class="tile food" style="width:1150px"><span class="tag top">Real food photos · cut out on beige, or framed in an arch</span>
  <img class=sprig style="left:268px;top:40px;transform:rotate(14deg)" src="{I(c+'-sprig.png')}">
  <figure><img class=cut src="{I('food-015.png')}"><figcaption>Greek gyro salad</figcaption></figure>
  <figure><img class=cut src="{I('food-041.png')}"><figcaption>Tabouli</figcaption></figure>
  <figure><div class=arch><img src="{I('photo-032.jpg')}" style="object-position:38% 60%"></div><figcaption>Gyro</figcaption></figure>
  <figure><div class=arch><img src="{I('photo-012.jpg')}" style="object-position:47% 62%"></div><figcaption>Falafel plate</figcaption></figure>
 </div>
 <div class="tile red" style="width:1150px">
  <div class=strip><div class=p><img src="{I(d['pat2']+'.jpg')}"></div><div class=m><img src="{I('logo-olive.png')}"></div><div class=o><img src="{I('logo-beige.png')}"></div></div>
  <span class=tag>Colour test on the wall red</span>
 </div>
</div>
<footer>Concept samples, not final panel artwork. Wall red is sampled from phone photos: match it to a paint swatch before printing.</footer>
</div>"""
for c in "ab":
    open(f"{H}/sheet-{c}.html", "w").write(page(c))
print("built")

# ---------- page 2: more details ----------
import json as _json
def page2(c):
    d = C[c]; I = lambda n: A + n
    G = _json.load(open(f"{H}/art/food-grounds.json")) if os.path.exists(f"{H}/art/food-grounds.json") else {}
    FOODS = [("032", "Gyro"), ("012", "Falafel plate"), ("015", "Greek gyro salad"), ("024", "Tabouli"), ("111", "Pita House bowl"), ("003", "Baklava")]
    food = "".join(f'<div class="tile ft" style="background:{G.get("food-"+f, "#EBD9BA")}"><img class=fill src="{I("food-"+f+".jpg")}"><span class=tag>{n}</span></div>' for f, n in FOODS)
    spots = "".join(f'<div class="tile sp"><img src="{I(c+s)}"><span class=tag>{t}</span></div>' for s, t in [("-spots.png", "Spot drawings · set 1"), ("-spots-s2.png", "Set 2"), ("-spots-s3.png", "Set 3")])
    dots = "".join(f'<i style="background:{h}"></i>' for _, h, _ in PAL)
    extra = """
.ft{width:330px;height:412px}
.fgrid{display:grid;grid-template-columns:repeat(3,330px);gap:20px;width:1030px;flex:none}
.sp{width:760px;height:507px}
.sp img{position:absolute;inset:0;margin:auto;max-width:100%;max-height:100%}
"""
    return f"""<!doctype html><meta charset=utf-8><style>{CSS}{extra}</style><div class=wrap>
<header><img src="{I('logo-olive.png')}"><div><h1>{d['title']} · details</h1><p>A busier mural, real food styled to pop, and more spot drawings.</p></div>
 <div class=right><div class=dots>{dots}</div>Pita House · brand sheet {d['n']} · page 2</div></header>
<div class=row style="height:864px">
 <div class=tile style="width:1290px"><img class=fill src="{I(c+'-mural2.jpg')}"><span class=tag>Mural with more small details · sky left open for the logo</span></div>
 <div class=fgrid>{food}</div>
</div>
<div class=row style="height:507px">{spots}</div>
<footer>Food is the restaurant's own photos, styled by AI: check every dish against the real plate before print. Concept samples, not final panel artwork.</footer>
</div>"""
for c in "ab":
    if os.path.exists(f"{H}/art/{c}-mural2.jpg"):
        open(f"{H}/sheet-{c}2.html", "w").write(page2(c))
