# 书桌一组的立体模型（样品，尚未接入首页）

四面完整的实物模型，表面直接用原图的画；原图没画到的面，先借对称面的画，再用同样的笔触补。

    python paint.py 430 && python pack.py    # 生成 desk3d.html，单个文件，浏览器直接打开

需要 numpy、scipy、opencv-python、trimesh、embreex。
`cam.py` 从原图反推镜头；`model.py` 各件东西的造型；`paint.py` 上色；`view.js`、`page.html` 查看页面。`cuts.npz` 是原图里各件东西的轮廓。

## 整间书房与藏品室

- 书房：先跑 `paint.py`，再 `shell.py 250`（墙、天花板、书架、花窗、吊灯、沙发），最后 `packroom.py` → `room3d.html`。
- 藏品室：`gallery.py 210`（全部模型与上色，原图镜头 f=1100、灭点 860,330），再 `packgal.py` → `gallery3d.html`。
- 两间共用 `brush.py`（上色）、`geo.py`（形状）、`room.js` + `page_room.html`（查看器）。藏品室贴图按 0.55 次幂存，查看器里还原，避免暗部被压缩吃掉。
- `gallery_truth.npz` 是藏品室原图画面，用来取色和比对。
- 这些页面还没有接进正式主界面。
