# 书桌一组的立体模型

四面完整的实物模型，表面直接用原图的画；原图没画到的面，先借对称面的画，再用同样的笔触补。

    python paint.py 430 && python pack.py    # 生成 desk3d.html，单个文件，浏览器直接打开

需要 numpy、scipy、opencv-python、trimesh、embreex。
`cam.py` 从原图反推镜头；`model.py` 各件东西的造型；`paint.py` 上色；`view.js`、`page.html` 查看页面。`cuts.npz` 是原图里各件东西的轮廓。

## 整间书房与藏品室

- 书房：先跑 `paint.py`，再 `shell.py 250`（墙、天花板、书架、花窗、吊灯、沙发），最后 `packroom.py` → `room3d.html`。
- 藏品室：`gallery.py 210`（全部模型与上色，原图镜头 f=1100、灭点 860,330），再 `packgal.py` → `gallery3d.html`。 再 `pubgal.py` 导出软件用的 `room/gallery3d*`（行走、展品站位在根目录 `walk3d.js`）。
- 两间共用 `brush.py`（上色）、`geo.py`（形状）、`room.js` + `page_room.html`（查看器）。藏品室贴图按 0.55 次幂存，查看器里还原，避免暗部被压缩吃掉。
- `gallery_truth.npz` 是藏品室原图画面，用来取色和比对。

## 重描和补细节（藏品室）

1. `redraw.py` / `redraw_all.py`：原图放大四倍重描，放在 `hires/`。
2. `art_*.py`：在重描的画上补细节，放在 `rich/`（模型和运行环境不在仓库里）。`art_patch.py` 改正画错的小地方，`art_coin.py` 刻“開元通寶”。
3. `art_sam.py` + `art_figures.py`：勾出人物、动物的轮廓（`rich/fig.npz`），并把背景里同一块补上（`rich/*_bg.webp`）。两边必须一起重做，否则会缺人缺腿。
4. `gallery.py 210` → `packgal.py` → `gallery3d.html`。

## 书房（主界面用的版本）

1. `posters.py`、`posters2.py`、`bookpages.py`、`covers.py`、`front.py`：墙上的图和便条、桌上的地图、地球仪、书页、三本书的封面、背后那面墙（书柜和橡木门），都是重新画的，放在 `study/`。纸的位置在 `wallitems.py`。
2. `art_civ.py` 改正文明图的两处错误；重描、补过细节的各层在 `rich/s_*.webp`（位置在 `rich/s_box.json`）。
3. `python study.py room`，再 `python study.py item`（分开跑，省内存）→ `study/room、paper、item`。新画的内容会套上原图同一处的明暗和颜色。
4. `python pubstudy.py` → 根目录 `room/study3d*`，连同每件东西的站位。
5. 走动、点选在根目录 `walk3d.js`，两间房共用，各自的家具、边界写在 `SPEC` 里；加载失败会退回 `room3d.js` 的旧版。

## 窗外的天气（根目录 `weather.js`）

- 天空、雨雪画在单独一层画布 `#sky3d` 上，从书房画布的玻璃处透出来；下雨时只重画窗户那一块。九种（白天、黄昏、晚上 × 晴、雨、雪）的颜色和屋里的光都在 `weather.js` 开头的 `P` 里。
- `glass.py`：从花窗的画里抠出玻璃 → `room/study3d_glass.png`。**书房贴图重新生成后要重跑**；花窗在贴图里换了位置，还要改它开头的坐标和 `walk3d.js` 的 `GLASS`。
- `sky.py`：远山、林子、近树和云 → `room/view_land.webp`、`room/view_cloud.webp`。
- 日光的影子在 `walk3d.js` 的 `sunlight()`：从太阳方向看一次屋子，算一次就存着。
- `room/` 里带 `?v=` 的文件手机存过就不再下载，换了要把 `room3d_config.js` 的 `ver` 加一。
