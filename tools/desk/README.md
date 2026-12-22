# 书桌一组的立体模型（样品，尚未接入首页）

四面完整的实物模型，表面直接用原图的画；原图没画到的面，先借对称面的画，再用同样的笔触补。

    python paint.py 430 && python pack.py    # 生成 desk3d.html，单个文件，浏览器直接打开

需要 numpy、scipy、opencv-python、trimesh、embreex。
`cam.py` 从原图反推镜头；`model.py` 各件东西的造型；`paint.py` 上色；`view.js`、`page.html` 查看页面。`cuts.npz` 是原图里各件东西的轮廓。
