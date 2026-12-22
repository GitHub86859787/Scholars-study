# 地图生成脚本（史前 / 约2万年前）

网页运行不需要这个文件夹，只有重画地图时才用。

1. `pip install numpy scipy pillow bpy opencv-python-headless`（bpy 5.2 需要 Python 3.13）
2. 高程数据：把 `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/4/{x}/{y}.png`（x、y 均为 0–15）存为 `tiles/{x}_{y}.png`
3. 字体：Google Fonts 的 Noto Serif SC、Cormorant Garamond（含 Italic），存为 `fonts/NotoSerifSC.ttf`、`Cormorant.ttf`、`CormorantI.ttf`
4. 在本文件夹依次运行：
   - `python prep.py`：海平面降 120 米、冰盖、配色
   - `python render.py 96 100 r.png`：Blender 立体光影
   - `python page.py && node shot.js`：路线、地名、图例，输出 `map.png`
   - `python hs.py`：输出网页点击区域 `hs.json`

海岸线由真实高程推算；冰盖边界与气候配色是手工近似，迁徙路线与年代为示意。

## 两个版本

- **立体版（备用）**：上面的步骤，成品是 `images/map_prehistoric_3d.png`，点击区域在 `history.html` 的 `prehistoric_3d`。
- **羊皮纸版（正在使用）**：成品是 `images/map_prehistoric.png`，点击区域在 `prehistoric`。
  1. 准备好 `tiles/`，字体另需 `KaiB.ttf`（LXGW WenKai TC Bold）和 `EBG.ttf`（EB Garamond）
  2. 取出最初的原图当纸张底：`git show cdbc807:images/map_prehistoric.png > orig.jpg`
  3. `python paint.py && python page2.py && node shot2.js`，输出 `map2.png`；`python hs2.py` 输出点击区域
