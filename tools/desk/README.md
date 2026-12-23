# 书桌一组的立体模型（样品，尚未接入首页）

四面完整的实物模型，表面直接用原图的画；原图没画到的面，先借对称面的画，再用同样的笔触补。

    python paint.py 430 && python pack.py    # 生成 desk3d.html，单个文件，浏览器直接打开

需要 numpy、scipy、opencv-python、trimesh、embreex。
`cam.py` 从原图反推镜头；`model.py` 各件东西的造型；`paint.py` 上色；`view.js`、`page.html` 查看页面。`cuts.npz` 是原图里各件东西的轮廓。

## 整间书房与藏品室

- 书房：先跑 `paint.py`，再 `shell.py 250`（墙、天花板、书架、花窗、吊灯、沙发），最后 `packroom.py` → `room3d.html`。
- 藏品室：`gallery.py 210`（全部模型与上色，原图镜头 f=1100、灭点 860,330），再 `packgal.py` → `gallery3d.html`。 再 `pubgal.py` 导出软件用的 `room/gallery3d*`（行走、展品站位在根目录 `gallery3d.js`）。
- 两间共用 `brush.py`（上色）、`geo.py`（形状）、`room.js` + `page_room.html`（查看器）。藏品室贴图按 0.55 次幂存，查看器里还原，避免暗部被压缩吃掉。
- `gallery_truth.npz` 是藏品室原图画面，用来取色和比对。
- 这些页面还没有接进正式主界面。

## 重描和补细节（藏品室）

1. `redraw.py` / `redraw_all.py`：原图放大四倍重描，放在 `hires/`。
2. `art_*.py`：在重描的画上补细节，放在 `rich/`（模型和运行环境不在仓库里）。`art_patch.py` 改正画错的小地方，`art_coin.py` 刻“開元通寶”。
3. `art_sam.py` + `art_figures.py`：勾出人物、动物的轮廓（`rich/fig.npz`），并把背景里同一块补上（`rich/*_bg.webp`）。两边必须一起重做，否则会缺人缺腿。
4. `gallery.py 210` → `packgal.py` → `gallery3d.html`。
