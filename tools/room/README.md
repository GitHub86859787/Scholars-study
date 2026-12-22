# 立体房间

- `relief.py`：从原图的各个图层（`L_*.png`、`G_*.png`）生成 `room/`。画面不重画，只推算每个像素离镜头多远，展开成立体模型。
- `room3d.js`：显示引擎；`room3d_config.js`：走近的取景、热区、灯火位置。
- 换了原图后重新运行 `python relief.py`（需要 numpy、opencv-python），再把 `sw.js` 里的 `CACHE_VERSION` 加一；`room/` 里文件名有增减时同步 `PRECACHE_URLS`。
- 原来的图片版完整保留：首页右上角可以切换；设备不支持立体或下载失败时自动使用图片版。
