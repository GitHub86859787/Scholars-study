"""窗外的景：远山、林子、近处的树（room/view_land.webp，红绿蓝三层，存的是“离边缘多远”，放大也清楚）和云（room/view_cloud.webp，左右能接上）。"""
import os, numpy as np, cv2
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'room'); rng = np.random.default_rng(11)
W, H, S = 2048, 1024, 2; w, h = W * S, H * S            # 横 8 米（左右能接上），竖 -1.5～2.5 米
px = lambda z: (2.5 - z) / 4 * h                          # 高度（米）→ 行
def noise1(n, oct0, k, seed):                             # 首尾相接的起伏线
    r = np.random.default_rng(seed); x = np.arange(n) / n * 2 * np.pi; y = np.zeros(n); f = oct0; a = 1.
    while f < n / 4: y += a * np.sin(f * x + r.uniform(0, 6.28)) * r.uniform(.5, 1); f = int(f * 1.7) + 1; a *= k
    return y / np.abs(y).max()
yy = np.arange(h)[:, None]
def peaks(seed, base, amp, n):                            # 尖的山：一座座山峰取最高的，再加碎边
    r = np.random.default_rng(seed); x = np.arange(w) / w * 8; y = np.full(w, -9.)
    for i in range(n):
        c, a, s = (i + r.uniform(.1, .9)) / n * 8, amp * r.uniform(.35, 1), r.uniform(.9, 1.7)
        d = (x - c + 4) % 8 - 4; sl = np.where(d < 0, s, s * r.uniform(.7, 1.3)); y = np.maximum(y, a - np.abs(d) * sl * (.75 + .25 * np.cos(d * 7)))
    y = np.maximum(y, 0) + base + noise1(w, 9, .72, seed + 1) * .05; return (yy > px(y)[None]).astype(np.uint8) * 255
def leaves(im, cx, cy, rad, n, seed, size=(7, 22)):       # 一团树叶：很多小圆叠成毛边
    r = np.random.default_rng(seed)
    for _ in range(n):
        a, q = r.uniform(0, 6.28), rad * r.uniform(.55, 1.02); x, y = cx + np.cos(a) * q * 1.12, cy + np.sin(a) * q * .82
        for o in (-w, 0, w): cv2.circle(im, (int(x + o), int(y)), int(r.uniform(*size)), 255, -1, cv2.LINE_AA)
    for o in (-w, 0, w): cv2.ellipse(im, (int(cx + o), int(cy)), (int(rad * 1.05), int(rad * .78)), 0, 0, 360, 255, -1)
far = np.maximum(peaks(3, 1.02, .75, 9), 0)
mid = (yy > px(.62 + noise1(w, 4, .6, 21) * .16)[None]).astype(np.uint8) * 255
prof = px(.62 + noise1(w, 4, .6, 21) * .16)
for i in range(230): x = rng.uniform(0, w); leaves(mid, x, prof[int(x) % w] + rng.uniform(-8, 26), rng.uniform(16, 46), 14, 100 + i, (4, 11))
for i in range(46):                                        # 几棵松树尖
    x = int(rng.uniform(0, w)); t = rng.uniform(60, 150); b = prof[x % w] + 30
    for k in range(9): q = k / 9; ww = (4 + q * t * .24) * rng.uniform(.8, 1.15); y = b - t * (1 - q); cv2.fillPoly(mid, [np.int32([[x, y - t * .12], [x - ww, y + t * .06], [x + ww, y + t * .06]])], 255, cv2.LINE_AA)
near = np.zeros((h, w), np.uint8)
def branch(x, y, a, l, t, d, r):                           # 会分叉的枝干
    for _ in range(5):
        x2, y2 = x + np.cos(a) * l / 5, y - np.sin(a) * l / 5
        for o in (-w, 0, w): cv2.line(near, (int(x + o), int(y)), (int(x2 + o), int(y2)), 255, max(1, int(t)), cv2.LINE_AA)
        x, y = x2, y2; a += r.uniform(-.17, .17); t *= .94
    if d: 
        for s in r.permutation([-1, 1, .3])[:r.integers(2, 4)]: branch(x, y, a + s * r.uniform(.3, .75), l * r.uniform(.62, .84), t * .68, d - 1, r)
gp = px(.0 + noise1(w, 3, .5, 33) * .2); near[yy.repeat(w, 1) > gp[None]] = 255
for i in range(120): x = rng.uniform(0, w); leaves(near, x, gp[int(x) % w] + rng.uniform(-14, 40), rng.uniform(30, 80), 26, 900 + i, (6, 15))
for i, (x, s) in enumerate([(.6, 1.), (2.25, .75), (4.1, 1.05), (5.7, .8), (7.2, .9)]):
    r = np.random.default_rng(60 + i); X = x / 8 * w; branch(X, px(-.25), 1.57 + r.uniform(-.12, .12), 330 * s, 26 * s, 6, r)
def sdf(m):                                                # 存成离边缘的距离（±12 像素）
    m = np.hstack([m[:, -64:], m, m[:, :64]]); b = (m > 127).astype(np.uint8); d = cv2.distanceTransform(b, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - b, cv2.DIST_L2, 5)
    d = cv2.resize(d[:, 64:-64], (W, H), interpolation=cv2.INTER_AREA) / S; return np.uint8(np.clip(d / 12 * 127 + 128, 0, 255))
cv2.imwrite(os.path.join(R, 'view_land.webp'), cv2.merge([sdf(near), sdf(mid), sdf(far)]), [cv2.IMWRITE_WEBP_QUALITY, 92])
# 云：几层能接上的噪声，翻出一团一团的边。红＝云的厚薄，绿＝受光面，蓝＝细纸纹
def tile(n, m, f, seed, k=.55, o=7):
    out = np.zeros((m, n)); a = 1.; tot = 0
    for i in range(o):
        gx, gy = min(f * 2 ** i, n), min(max(2, f * 2 ** i * m // n), m); g = np.random.default_rng(seed + i).uniform(0, 1, (gy, gx)); g = np.pad(g, 3, mode='wrap').astype(np.float32)
        s = cv2.resize(g, None, fx=n / gx, fy=m / gy, interpolation=cv2.INTER_CUBIC); ox, oy = 3 * n // gx, 3 * m // gy; out += a * s[oy:oy + m, ox:ox + n]; tot += a; a *= k
    return out / tot
n, m = 1024, 512; base = tile(n, m, 4, 5); bil = sum(np.abs(tile(n, m, 6 * 2 ** i, 40 + i * 9, .5, 5) - .5) * 2 * .6 ** i for i in range(3)); d = base * 1.25 - bil * .34
d = (d - d.min()) / (d.max() - d.min()); lo, hi = np.percentile(d, [2, 98]); d = np.clip((d - lo) / (hi - lo), 0, 1); g = cv2.GaussianBlur(np.pad(d, 40, mode='wrap'), (0, 0), 3)
light = np.clip(.5 + (g - np.roll(np.roll(g, 9, 0), 6, 1)) * 2.6, 0, 1)[40:-40, 40:-40]
paper = tile(n, m, 32, 77, .75, 5); paper = (paper - paper.min()) / (paper.max() - paper.min())
cv2.imwrite(os.path.join(R, 'view_cloud.webp'), np.uint8(cv2.merge([paper * 255, light * 255, d * 255])), [cv2.IMWRITE_WEBP_QUALITY, 90])
