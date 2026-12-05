import cv2, numpy as np
from PIL import Image
import fix_merge as fm
base = fm.load('out/w1-v3.png')
for k in 'ABCE':
    box = list(map(int, open(f'fix/w1{k}_box.txt').read().split()))
    base = fm.patch(base, f'out/fix-{k}-v1.png', box, 0.2)
orig = base.round().astype(np.uint8); H0, W = orig.shape[:2]; CH = 3564
ai = np.asarray(Image.open('out/fix-ext-v2.png').convert('RGB'))
aiw = cv2.resize(ai, (W, round(ai.shape[0]*W/ai.shape[1])), interpolation=cv2.INTER_LANCZOS4)
s = 0.25
g1 = cv2.cvtColor(cv2.resize(orig, None, fx=s, fy=s), cv2.COLOR_RGB2GRAY).astype(np.float32)
g2 = cv2.cvtColor(cv2.resize(aiw, None, fx=s, fy=s), cv2.COLOR_RGB2GRAY).astype(np.float32)
warp = np.eye(2, 3, dtype=np.float32)
_, warp = cv2.findTransformECC(g1[:g1.shape[0]-10], g2[:g1.shape[0]-10], warp, cv2.MOTION_AFFINE,
                               (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), None, 5)
M = warp.copy(); M[:, 2] /= s
al = cv2.warpAffine(aiw, M, (W, CH), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
# local colour match (low-frequency) in the overlap so the AI band carries the original's exact tones
ov0, ov1 = 2100, 2688
lo_o = cv2.GaussianBlur(orig[ov0:ov1].astype(np.float32), (0, 0), 40)
lo_a = cv2.GaussianBlur(al[ov0:ov1].astype(np.float32), (0, 0), 40)
shift = (lo_o - lo_a).mean(axis=(0, 1))
al = np.clip(al.astype(np.float32) + shift, 0, 255).astype(np.uint8)
# min-cut horizontal seam through the band
b0, b1 = 2150, 2670
d = np.abs(orig[b0:b1].astype(np.float32) - al[b0:b1].astype(np.float32)).sum(2)
d = cv2.GaussianBlur(d, (0, 0), 3)
h, w = d.shape
cost = d.copy(); back = np.zeros((h, w), np.int8)
for x in range(1, w):
    prev = cost[:, x-1]
    up = np.r_[np.inf, prev[:-1]]; dn = np.r_[prev[1:], np.inf]
    st = np.stack([up, prev, dn]); i = st.argmin(0)
    cost[:, x] += st[i, np.arange(h)]; back[:, x] = i - 1
y = int(cost[:, -1].argmin()); path = np.zeros(w, int)
for x in range(w-1, -1, -1):
    path[x] = y; y = int(np.clip(y + int(back[y, x]), 0, h-1))
path += b0
yy = np.arange(CH)[:, None]
m = (yy < path[None, :]).astype(np.float32)          # 1 = original
m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
top = np.zeros_like(al); top[:H0] = orig
out = (top.astype(np.float32) * m + al.astype(np.float32) * (1 - m)).round().astype(np.uint8)
print('seam y range', path.min(), path.max(), 'mean cost on seam', round(float(d[path-b0, np.arange(w)].mean()), 1))
Image.fromarray(out).save('fix/w1-master.png')
Image.fromarray(out).resize((1400, round(1400*CH/W))).save('_w1master.jpg', quality=88)
vis = out.copy()
for x in range(0, W, 2): vis[path[x]-1:path[x]+1, x] = (255, 0, 0)
Image.fromarray(vis[2100:2750, ::4]).save('_seampath.jpg', quality=85)
Image.fromarray(out[2150:2700, 2400:3400]).save('_seam.jpg', quality=90)
