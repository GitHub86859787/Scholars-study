"""花窗那张画里，哪些地方是玻璃（要透出窗外的天气），哪些是栏杆。输出 room/study3d_glass.png（白＝玻璃）。
书房贴图重新生成后要重跑：python glass.py"""
import json, os, numpy as np, cv2
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'room')
im = cv2.imread(os.path.join(R, 'study3d_room.webp'), cv2.IMREAD_UNCHANGED); H, W = im.shape[:2]
X0, Y0, X1, Y1 = 2, 4400, 2201, 4983                     # 花窗在贴图里的位置（像素）
a = im[Y0:Y1, X0:X1, :3].astype(np.float32); b, g, r = a[..., 0], a[..., 1], a[..., 2]; lum = .3 * r + .59 * g + .11 * b
blue = b - r
dark = (lum < 26) | ((lum < 62) & (blue < 12))             # 描边和深色木头
# 先把画面按描边切成一块一块，再看每一块整体像天空还是像栏杆
seed = ((blue > 24) & (lum > 30)).astype(np.uint8)
cream = ((lum > 105) & (r - b > 8) & (np.abs(r - g) < 45)).astype(np.uint8)
grey = ((lum > 118) & (np.abs(blue) < 26)).astype(np.uint8)
cand = ((seed | cream | grey) & ~dark).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(cand, connectivity=4)
cnt = np.bincount(lab.ravel(), minlength=n).astype(float); bl = np.bincount(lab.ravel(), seed.ravel(), n) / np.maximum(cnt, 1)
keep = (cnt > 60) & (bl > .3); keep[0] = False
m = keep[lab].astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); m[(lum < 46) & (blue < 34)] = 0      # 花瓣之间的细线留住
# 玻璃里的小洞（鸟、星星、灯的倒影）补上；栏杆都连着边框，不会被补掉
n, lab, st, _ = cv2.connectedComponentsWithStats(1 - m, connectivity=8)
for i in range(1, n):
    if st[i, 4] < 260: m[lab == i] = 1
n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
for i in range(1, n):
    if st[i, 4] < 90: m[lab == i] = 0
# 下半截是直的格子，云彩和栏杆颜色太像，直接按栏杆的位置切。坐标是转正以后的画（583×2199）
M = cv2.rotate(m, cv2.ROTATE_90_CLOCKWISE); L = cv2.rotate(lum, cv2.ROTATE_90_CLOCKWISE); B = cv2.rotate(blue, cv2.ROTATE_90_CLOCKWISE)
yy, xx = np.mgrid[0:M.shape[0], 0:M.shape[1]]; low = np.zeros_like(M)
for x0, x1, y0 in [(11, 96, 1062), (124, 228, 1012), (285, 367, 930), (388, 465, 880), (487, 559, 800)]: low[(xx >= x0) & (xx <= x1) & (yy >= y0) & (yy < 2164)] = 1
THIN = [(75, 1106, 245, 1112), (10, 1190, 245, 1202), (10, 1356, 245, 1388), (283, 1112, 380, 1104), (380, 1104, 572, 1101), (380, 1293, 572, 1316), (283, 1384, 572, 1452)]
THICK = [(10, 1576, 245, 1621), (10, 1770, 245, 1813), (10, 1968, 245, 1983), (283, 1634, 572, 1692), (283, 1830, 572, 1900), (283, 1992, 572, 2030)]
for t, ls in ((0, THIN), (1, THICK)):
    for x0, y0, x1, y1 in ls:
        d = np.abs(yy - (y0 + (xx - x0) * (y1 - y0) / (x1 - x0))); on = (xx >= x0) & (xx <= x1)
        low[on & ((d < 8) if t else (d < 2.2) | ((d < 13) & (L < 70) & (B < 30)))] = 0
M = np.where((yy > 1062) | ((low == 1) & (yy > 1010)), low, M).astype(np.uint8); m = cv2.rotate(M, cv2.ROTATE_90_COUNTERCLOCKWISE)
s = cv2.GaussianBlur((m * 255).astype(np.uint8), (0, 0), 1.1)
cv2.imwrite(os.path.join(R, 'study3d_glass.png'), s, [cv2.IMWRITE_PNG_COMPRESSION, 9])
print('rect', [X0 / W, Y0 / H, X1 / W, Y1 / H], s.shape, 'glass', (m > 0).mean())
if os.environ.get('SHOW'):
    v = a.copy(); v[m > 0] = v[m > 0] * .3 + np.array([60, 60, 255.]) * .7
    cv2.imwrite(os.environ['SHOW'], cv2.hconcat([cv2.rotate(np.uint8(x), cv2.ROTATE_90_CLOCKWISE) for x in (a, v)]))
